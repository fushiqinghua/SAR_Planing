#!/usr/bin/env python3
"""Audit official H4 forcing, lock eligible dates, and prepare one archive per seed."""
from __future__ import annotations

import argparse
from pathlib import Path
import traceback

from asar_repro.h2_inputs import FILES, load_h2_input, prepare_h2_input
from asar_repro.h4_forcing import DataIneligible, load_h4_forcing, verify_file
from h4_acquire import attempt_files, selected_attempt
from h4_protocol import DEFAULT_OUT, RAW, ROOT, acquisition_identity, checked_file, choose_dates
from h4_protocol import digest, instances_for, read, resolve_out, save, stamp


def capture_for(out, block, provider):
    attempts, manifest_hashes = [], {}
    for path in attempt_files(out, block, provider):
        row = read(path)
        transport = path.stem
        if transport not in {"noaa": {"https"}, "hycom": {"dap", "ncss"}}[provider]:
            raise ValueError(f"Unregistered H4 transport: {path}")
        capture, claim = selected_attempt(out, block, provider, transport)
        raw = RAW / block["id"] / out.name / provider / transport
        expected = dict(block_id=block["id"], scene=block["scene"], date=block["date"],
                        provider=provider, transport=transport, started=row["started"],
                        raw_directory=raw.relative_to(ROOT).as_posix(),
                        acquisition_lock_sha256=digest(out / "acquisition_lock.json"))
        if path != capture or read(claim) != expected or any(row[key] != value for key, value in expected.items()):
            raise ValueError(f"H4 source capture does not match its acquisition claim: {path}")
        actual_files = {file.relative_to(ROOT).as_posix() for file in raw.rglob("*") if file.is_file()}
        if actual_files != set(row["raw_files"]):
            raise ValueError(f"H4 source capture raw inventory changed: {raw}")
        for name, sha in row["raw_files"].items():
            verified = verify_file(ROOT, block, name, sha)
            if not verified.is_relative_to(raw.resolve()):
                raise ValueError(f"H4 source bytes escaped their capture: {name}")
        supplied_files = {item["local_path"] for item in row.get("wind", []) + row.get("current", [])}
        if not supplied_files.issubset(actual_files):
            raise ValueError(f"H4 manifest references files outside this acquisition: {path}")
        manifest_hashes.update({file.relative_to(out).as_posix(): digest(file) for file in (path, claim)})
        attempts.append(row)
    for newer in sorted(attempts, key=lambda row: row["completed"], reverse=True):
        if newer["status"] in {"retrieved", "ineligible"}:
            return newer, manifest_hashes
    latest = max(attempts, key=lambda row: row["completed"], default=None)
    return latest, manifest_hashes


def audit_block(out, block, snapshot):
    providers = ("noaa", "hycom") if block["scene"] == "arctic_ocean" else ("noaa",)
    result = dict(block_id=block["id"], scene=block["scene"], date=block["date"],
                  primary=block["primary"], seeds=block["seeds"], captures={}, providers={})
    try:
        acquired = {}
        for provider in providers:
            capture, evidence = capture_for(out, block, provider)
            result["captures"].update(evidence)
            if capture is not None:
                acquired[provider] = capture
                result["providers"][provider] = capture["status"]
        for status in ("ineligible", "blocked"):
            for item in acquired.values():
                if item["status"] == status:
                    return dict(result, status=status, reason=item["reason"], details=item["error"])
        if len(acquired) < len(providers):
            return dict(result, status="pending", reason="acquisition_not_complete")
        if any(item["status"] != "retrieved" for item in acquired.values()):
            raise ValueError("Unknown acquisition result")
        noaa = acquired["noaa"]
        current = noaa["current"]
        if "hycom" in acquired:
            if current or acquired["hycom"]["wind"]:
                raise ValueError("Hudson forcing must pair GFS wind and HYCOM current")
            current = acquired["hycom"]["current"]
        manifest = dict(block_id=block["id"], scene=block["scene"], date=block["date"],
                        wind=noaa["wind"], current=current,
                        source_kind="historical_reconstruction_not_online_forecast")
        path = out / "source_manifests" / snapshot / (block["id"] + ".json")
        save(path, manifest)
        result.update(manifest=path.relative_to(out).as_posix(), manifest_sha256=digest(path))
        _, checks = load_h4_forcing(ROOT, block, manifest)
        return dict(result, status="eligible", checks=checks)
    except DataIneligible as error:
        return dict(result, status="ineligible", reason=str(error), details=getattr(error, "evidence", None))
    except Exception as error:
        return dict(result, status="blocked", reason=str(error), traceback=traceback.format_exc())


def qualify(out):
    if (out / "date_lock.json").exists():
        return verify_dates(out, full=True)[1]
    registry = acquisition_identity(out)
    snapshot = stamp()
    records = []
    for block in registry["blocks"]:
        if block["primary"] or (out / "sources" / block["id"]).exists():
            row = audit_block(out, block, snapshot)
        else:
            row = dict(block_id=block["id"], scene=block["scene"], date=block["date"],
                       primary=False, seeds=block["seeds"], status="pending",
                       reason="fallback_not_requested", captures={}, providers={})
        records.append(row)
        print(f"{row['block_id']} {row['date']}: {row['status']} {row.get('reason', '')}", flush=True)
    chosen, replacements, waiting, exhausted = choose_dates(registry["blocks"], records)
    complete = len(chosen) == 6 and not waiting and not exhausted
    audit = dict(status="six_dates_qualified" if complete else "qualification_incomplete",
                 dates=records, selected=chosen, replacements=replacements, waiting=waiting, exhausted=exhausted,
                 route_scores_used=0, opendrift_runs=0, selection_inputs="official source qualification only",
                 acquisition_lock_sha256=digest(out / "acquisition_lock.json"))
    path = out / "qualification" / (snapshot + ".json")
    save(path, audit)
    if complete:
        save(out / "date_lock.json", dict(
            status=audit["status"], selected=chosen, replacements=replacements,
            audit=path.relative_to(out).as_posix(), audit_sha256=digest(path),
            acquisition_lock_sha256=audit["acquisition_lock_sha256"],
        ))
    print(f"{audit['status']}: {len(chosen)}/6; waiting={waiting}; exhausted={exhausted}", flush=True)
    return audit


def verify_dates(out, *, full=False):
    registry = acquisition_identity(out) if full else read(ROOT / "docs/second_innovation_h4/h4_date_registry.json")
    lock = read(out / "date_lock.json")
    audit = read(checked_file(out, lock["audit"], lock["audit_sha256"]))
    selected, replacements, waiting, exhausted = choose_dates(registry["blocks"], audit["dates"])
    if (lock["status"] != "six_dates_qualified" or audit["status"] != lock["status"]
            or lock["acquisition_lock_sha256"] != digest(out / "acquisition_lock.json")
            or audit["acquisition_lock_sha256"] != lock["acquisition_lock_sha256"]
            or len(selected) != 6 or waiting or exhausted or audit["route_scores_used"] != 0
            or audit["opendrift_runs"] != 0 or audit["selected"] != selected or lock["selected"] != selected
            or audit["replacements"] != replacements or lock["replacements"] != replacements
            or [row["block_id"] for row in audit["dates"]] != [block["id"] for block in registry["blocks"]]):
        raise ValueError("H4 six-date source qualification is missing or changed")
    if full:
        for block, row in zip(registry["blocks"], audit["dates"], strict=True):
            hashes = {}
            for provider in row["providers"]:
                _, from_provider = capture_for(out, block, provider)
                hashes.update(from_provider)
            if hashes != row["captures"]:
                raise ValueError(f"Frozen H4 source receipts changed: {block['id']}")
            if "manifest" in row:
                manifest = read(checked_file(out, row["manifest"], row["manifest_sha256"]))
                if row["status"] == "eligible":
                    _, checks = load_h4_forcing(ROOT, block, manifest)
                    if checks != row["checks"]:
                        raise ValueError(f"Frozen H4 data qualification changed: {block['id']}")
    return lock, audit


def case_evidence(out, row):
    return dict(study="h4_independent_new_date", scope="historical_reconstruction",
                block_id=row["block_id"], source_manifest_sha256=row["manifest_sha256"],
                registration_sha256=digest(out / "registration_lock.json"),
                date_lock_sha256=digest(out / "date_lock.json"))


def load_h4_input(out, record, footprint):
    case = record["case"]
    destination = out / "inputs" / case["id"]
    if read(destination / "manifest.json")["evidence"] != record["h4_evidence"]:
        raise ValueError("H4 particle capture does not belong to the frozen forcing and date lock")
    problem, grid, discrete, info = load_h2_input(ROOT, case, destination, footprint)
    if (info["particle_sha256"] != record["input_sha256"]
            or info["manifest_sha256"] != record["manifest_sha256"]):
        raise ValueError(f"H4 archive SHA changed at {case['id']}")
    return problem, grid, discrete, dict(info, h4_evidence=record["h4_evidence"],
                                       input_role="h4_independent_new_date")


def prepare_inputs(out):
    if (out / "inputs_lock.json").exists():
        return verify_inputs(out, full=True)
    dates, audit = verify_dates(out, full=True)
    by_block = {row["block_id"]: row for row in audit["dates"]}
    cases, files = {}, {}
    for block in dates["selected"]:
        row = by_block[block["id"]]
        manifest = read(checked_file(out, row["manifest"], row["manifest_sha256"]))
        bundle, checks = load_h4_forcing(ROOT, block, manifest)
        if checks != row["checks"]:
            raise ValueError(f"Frozen H4 data qualification changed: {block['id']}")
        for case in instances_for([block]):
            evidence = case_evidence(out, row)
            destination = out / "inputs" / case["id"]
            prepare_h2_input(case, destination, bundle, checks, evidence)
            record = dict(case=case, h4_evidence=evidence, input_sha256=digest(destination / "particles.npz"),
                          manifest_sha256=digest(destination / "manifest.json"))
            for footprint in ("heading_square", "axis_square"):
                load_h4_input(out, record, footprint)
            cases[case["id"]] = record
            for name in (*FILES, "manifest.json"):
                path = destination / name
                files[path.relative_to(out).as_posix()] = digest(path)
            print(f"{case['id']}: one real historical archive; UTC, stable IDs and mass verified", flush=True)
    lock = dict(status="twelve_historical_archives_verified", cases=cases, files=files,
                date_lock_sha256=digest(out / "date_lock.json"), opendrift_preprocessing_runs=len(cases))
    save(out / "inputs_lock.json", lock)
    return verify_inputs(out)


def verify_inputs(out, *, full=False):
    dates, audit = verify_dates(out, full=full)
    lock = read(out / "inputs_lock.json")
    cases = {case["id"]: case for case in instances_for(dates["selected"])}
    by_block = {row["block_id"]: row for row in audit["dates"]}
    expected_files = {f"inputs/{identity}/{name}" for identity in cases for name in (*FILES, "manifest.json")}
    if (lock["status"] != "twelve_historical_archives_verified" or len(cases) != 12
            or lock["opendrift_preprocessing_runs"] != 12 or set(lock["cases"]) != set(cases)
            or set(lock["files"]) != expected_files or lock["date_lock_sha256"] != digest(out / "date_lock.json")):
        raise ValueError("H4 particle lock is missing, incomplete or inconsistent")
    for name, sha in lock["files"].items():
        checked_file(out, name, sha)
    for identity, case in cases.items():
        record = lock["cases"][identity]
        evidence = case_evidence(out, by_block[case["block_id"]])
        if record != dict(case=case, h4_evidence=evidence,
                          input_sha256=lock["files"][f"inputs/{identity}/particles.npz"],
                          manifest_sha256=lock["files"][f"inputs/{identity}/manifest.json"]):
            raise ValueError(f"H4 source, date or particle fingerprint mismatch at {identity}")
        if full:
            load_h4_input(out, record, "heading_square")
    return lock


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("qualify", "prepare", "verify-inputs"))
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    out = resolve_out(args.out)
    if args.command == "qualify":
        qualify(out)
    else:
        lock = prepare_inputs(out) if args.command == "prepare" else verify_inputs(out, full=True)
        print(f"{lock['status']}: {digest(out / 'inputs_lock.json')}", flush=True)


if __name__ == "__main__":
    main()
