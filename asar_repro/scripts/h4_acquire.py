#!/usr/bin/env python3
"""Acquire registered H4 source bytes and receipts in a separate raw directory."""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import traceback

from h2_acquire import AcquisitionError, _loofs_sources, _wind_source
from h3_acquire import wind_requests
from h4_hycom import acquire_current
from h4_protocol import ATTEMPTS, DEFAULT_OUT, RAW, ROOT, acquisition_identity, choose_dates
from h4_protocol import digest, inventory, read, resolve_out, save, stamp
from asar_repro.h2_forcing import DataIneligible


def attempt_files(out, block, provider):
    return sorted((out / "sources" / block["id"] / provider).glob("*.json"))


def acquire_noaa(raw, block):
    raw.mkdir(parents=True, exist_ok=False)
    receipts = raw / "noaa_request_receipts.jsonl"
    wind = [_wind_source(ROOT, raw / "wind", receipts, *request, ATTEMPTS)
            for request in wind_requests(block)]
    current = (_loofs_sources(ROOT, raw / "loofs", receipts, date.fromisoformat(block["date"]), ATTEMPTS)
               if block["scene"] == "lake_ontario" else [])
    return dict(wind=wind, current=current)


def selected_attempt(out, block, provider, transport):
    parent = out / "sources" / block["id"] / provider
    return parent / f"{transport}.json", parent / "claims" / f"{transport}.json"


def acquire_block(out, block, provider, transport, *, audit_blocked=False):
    existing = [read(path) for path in attempt_files(out, block, provider)]
    if any(row["status"] == "ineligible" or
           (row["status"] == "retrieved" and not audit_blocked) or row["transport"] == transport
           for row in existing):
        print(f"{block['id']} {provider}/{transport}: prior receipt retained", flush=True)
        return
    capture, claim = selected_attempt(out, block, provider, transport)
    raw = RAW / block["id"] / out.name / provider / transport
    if raw.exists() or not raw.resolve().is_relative_to(RAW.resolve()):
        raise ValueError(f"H4 new raw capture directory is occupied or escaped: {raw}")
    started = dict(
        block_id=block["id"], scene=block["scene"], date=block["date"],
        provider=provider, transport=transport, started=stamp(),
        acquisition_lock_sha256=digest(out / "acquisition_lock.json"),
        raw_directory=raw.relative_to(ROOT).as_posix(),
    )
    save(claim, started)
    try:
        fields = (acquire_noaa(raw, block) if provider == "noaa"
                  else dict(wind=[], current=acquire_current(ROOT, raw, block, ATTEMPTS, transport)))
        payload = dict(status="retrieved", **fields)
    except Exception as error:
        confirmed_noaa = (provider == "noaa" and isinstance(error, AcquisitionError)
                          and error.reason == "source_missing")
        ineligible = confirmed_noaa or isinstance(error, DataIneligible)
        payload = dict(status="ineligible" if ineligible else "blocked",
                       reason=getattr(error, "reason", "native_time_missing" if ineligible else "unverified_acquisition"),
                       error=str(error), error_type=type(error).__name__, traceback=traceback.format_exc())
    files = inventory((path for path in raw.rglob("*") if path.is_file()))
    save(capture, dict(started, **payload, completed=stamp(), raw_files=files))
    print(f"{block['id']} {provider}/{transport}: {payload['status']} {payload.get('error', '')}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("lock", "acquire"))
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--provider", choices=("noaa", "hycom", "both"), default="both")
    parser.add_argument("--hycom-access", choices=("dap", "ncss"), default="dap")
    parser.add_argument("--block", action="append")
    args = parser.parse_args()
    out = resolve_out(args.out)
    registry = acquisition_identity(out, write=args.command == "lock")
    if args.command == "lock":
        print("Frozen H4 source capture and audit code", flush=True)
        return
    if (out / "date_lock.json").exists():
        raise ValueError("Date selection is already frozen")
    blocks = {row["id"]: row for row in registry["blocks"]}
    identities = args.block or [key for key, block in blocks.items() if block["primary"]]
    latest = sorted((out / "qualification").glob("*.json"))
    qualification = read(latest[-1]) if latest else {}
    if qualification and qualification["acquisition_lock_sha256"] != digest(out / "acquisition_lock.json"):
        raise ValueError("Date snapshot does not belong to this H4 acquisition lock")
    audited = {row["block_id"]: row for row in qualification.get("dates", [])}
    _, _, waiting, _ = choose_dates(registry["blocks"], list(audited.values()))
    for identity in identities:
        if identity not in blocks or (not blocks[identity]["primary"] and identity not in waiting):
            raise ValueError(f"H4 unregistered date or unopened fallback: {identity}")
    for identity in identities:
        block = blocks[identity]
        row = audited.get(identity, {})
        if row.get("status") in {"eligible", "ineligible"}:
            continue
        if args.provider in ("noaa", "both"):
            acquire_block(out, block, "noaa", "https")
        if args.provider in ("hycom", "both") and block["scene"] == "arctic_ocean":
            acquire_block(out, block, "hycom", args.hycom_access, audit_blocked=row.get("status") == "blocked")


if __name__ == "__main__":
    main()
