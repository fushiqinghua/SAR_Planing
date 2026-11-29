#!/usr/bin/env python3
"""H4 registration-only preflight. Does not acquire forcing, sample particles or search."""
from __future__ import annotations

import argparse
import ast
from datetime import datetime, timedelta, timezone
from hashlib import file_digest
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
REGISTRY = ROOT / "docs/second_innovation_h4/h4_date_registry.json"
OUT_ROOT = ROOT / "outputs/second_innovation_h4_20261129"
DEFAULT_OUT = OUT_ROOT / "local_r1"
H2_LOCK = ROOT / "outputs/eight_neighbor_h2_20261127/local_r2/date_lock.json"
H3_LOCK = ROOT / "outputs/second_innovation_h3_20261128/local_r1/date_lock.json"
H3_SCORE = ROOT / ("outputs/second_innovation_h3_20261128/local_r1/"
                    "reports/20261128T152733015237Z/summary.json")
DECISION = ROOT / "docs/second_innovation_h4/DECISION_RULES.md"
PLAN = ROOT / "docs/second_innovation_h4/PLAN.md"


def read(path):
    with Path(path).open(encoding="utf-8") as f:
        return json.load(f)


def digest(path):
    with Path(path).open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def git_blob(path):
    return subprocess.check_output(["git", "hash-object", "--no-filters", "--", path],
                                   cwd=ROOT, text=True).strip()


def utc(value):
    return value.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def expected_clock(block):
    day = datetime.fromisoformat(block["date"] + "T00:00:00+00:00")
    if block["scene"] == "lake_ontario":
        lkp = day + timedelta(hours=14, minutes=45)
        cst = day + timedelta(hours=15, minutes=45)
        end = cst + timedelta(seconds=453.74)
    elif block["scene"] == "arctic_ocean":
        lkp = day
        cst = day + timedelta(days=1)
        end = cst + timedelta(seconds=2778)
    else:
        raise ValueError("Unknown H4 scene")
    return (utc(lkp), utc(cst), utc(end))


def read_gated_constants(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in ("EARLY_RATIO", "LAZY_POLICY_SECONDS", "BAND_RADIUS",
                       "ROOTS_PER_TICK", "BEAM_WIDTH", "CHECKPOINTS",
                       "WAVE_SECONDS", "GROWTH_WINDOW", "FINISH_MARGIN"):
                values[key] = ast.literal_eval(node.value)
    return values


def verify_registry():
    r = read(REGISTRY)
    if r["schema_version"] != 1 or r["status"] != "preregistered_before_H4_acquisition_not_run":
        raise ValueError("Wrong H4 preregistration status")
    blocks = r["blocks"]
    expected_count = r["stages"]["E30"]["tasks"]
    primaries = [b for b in blocks if b["primary"]]
    fallback = [b for b in blocks if not b["primary"]]
    if (len(blocks) != 10 or len(primaries) != 6 or len(fallback) != 4
            or expected_count != 108 or r["stages"]["S30"]["tasks"] != 12
            or r["budget"]["total_solver_seconds"] != 3600):
        raise ValueError("Unexpected H4 date or task matrix")
    if ([b["scene"] for b in primaries] != ["lake_ontario"]*3+["arctic_ocean"]*3
            or [b["scene"] for b in fallback] != ["lake_ontario"]*2+["arctic_ocean"]*2):
        raise ValueError("Registered dates must keep region ordering")
    ids = [b["id"] for b in blocks]
    dates = [b["date"] for b in blocks]
    seeds = [s for b in blocks for s in b["seeds"]]
    if len(set(ids)) != 10 or len(set(dates)) != 10 or len(set(seeds)) != 20:
        raise ValueError("Duplicate H4 IDs, dates or seeds")
    for b in blocks:
        if (len(b["seeds"]) != 2
                or (b["lkp_utc"], b["cst_utc"], b["end_utc"]) != expected_clock(b)):
            raise ValueError("H4 task date/seed/clock differs from registration")
    if (r["method"]["connectivity"] != 8 or r["method"]["footprint"] != "heading_square"
            or r["method"]["max_seconds"] != 30 or r["method"]["solver_reserve_s"] != 2
            or r["method"]["max_open"] != 100000 or r["method"]["repetitions"] != 3):
        raise ValueError("H4 search method differs from original Gated timing configuration")
    g = read_gated_constants(ROOT / "outputs/p2_h3_gated_30s/gated_solver.py")
    m = r["gated_policy"]
    match = {"EARLY_RATIO":m["early_ratio"],"LAZY_POLICY_SECONDS":m["lazy_policy_seconds"],
             "BAND_RADIUS":m["band_radius"],"ROOTS_PER_TICK":m["roots_per_tick"],
             "BEAM_WIDTH":m["beam_width"],"CHECKPOINTS":tuple(m["checkpoints_s"]),
             "WAVE_SECONDS":m["wave_seconds"],"GROWTH_WINDOW":m["growth_window_s"],
             "FINISH_MARGIN":m["finish_margin_s"]}
    if g != match:
        raise ValueError(f"Original Gated code or registered gate settings differ: {g} vs {match}")
    for path, sha in r["protected_git_blobs"].items():
        if git_blob(path) != sha:
            raise ValueError(f"Frozen core C0/Lazy/Gated source differs: {path}")
    return r


def check_historical_dates(r):
    h2 = read(H2_LOCK)
    h3 = read(H3_LOCK)
    score = read(H3_SCORE)
    if h2["status"] != "six_dates_qualified" or h3["status"] != "six_dates_qualified":
        raise ValueError("H2/H3 provenance does not identify six qualified historical dates")
    if h2["replacements"] != {} or h3["replacements"] != {}:
        raise ValueError("H2/H3 date selections differ from the locked history")
    a = [b["date"] for b in h2["blocks"]]
    b = [x["date"] for x in h3["selected"]]
    if a != r["history"]["h2_selected"] or b != r["history"]["h3_selected"]:
        raise ValueError("H4 source calendar is not based on the real H2/H3 date locks")
    if score["status"] != "complete" or score["date_screen"]["status"] != "date_J_screen_failed":
        raise ValueError("H3 archived development/transfer result changed")
    old_dates = set(a+b)
    if any(block["date"] in old_dates for block in r["blocks"]):
        raise ValueError("New H4 primary or fallback dates overlap H2/H3 scored dates")
    return {"H2":a,"H3":b, "H2_lock_sha256":digest(H2_LOCK),
            "H3_lock_sha256":digest(H3_LOCK),"H3_summary_sha256":digest(H3_SCORE)}


def preflight():
    registry=verify_registry()
    historic=check_historical_dates(registry)
    return dict(status="registration_verified_not_data_ready",registry_sha256=digest(REGISTRY),
                method_blobs=registry["protected_git_blobs"],historical_evidence=historic,
                plan_sha256=digest(PLAN),decision_sha256=digest(DECISION),
                primary_dates=[b["date"] for b in registry["blocks"] if b["primary"]],
                fallback_dates=[b["date"] for b in registry["blocks"] if not b["primary"]],
                qualified_H4_source_count=0, particle_archives_ready=False,
                task_plan={"S30":12,"E30":108,"total_solver_seconds":3600})


def show_plan():
    return dict(status="prepared_not_run", goals=[
        "C0 vs Lazy vs frozen Gated, independent new forcing dates",
        "separate mechanism ablation on seen H3 seeds",
    ], dates=[dict(id=b["id"],scene=b["scene"],date=b["date"],seeds=b["seeds"],
                  primary=b["primary"]) for b in read(REGISTRY)["blocks"]],
      budget=dict(S30=12,E30=108,seconds_per_task=30),
      next_action="preflight then freeze method/date registration before forcing qualification",
      blocked_until="new H4 acquisition, source audit, particle generation, S30 and E30 runners")


def resolve_out(value):
    out=Path(value).resolve()
    if out.parent!=OUT_ROOT.resolve() or not (out.name.startswith("local_r") and
                                               out.name[7:].isdigit() and int(out.name[7:])>0):
        raise ValueError("Choose a fresh H4 local_rN under outputs/second_innovation_h4_20261129")
    return out


def freeze(out):
    out=resolve_out(out)
    if out.exists():
        raise FileExistsError("Already has H4 output. Preserve evidence and use a new local_rN")
    identity=preflight()
    out.mkdir(parents=True)
    result=dict(identity, status="H4_method_dates_frozen_before_forcing",
                phase="registration_only", no_forcing_download=True,
                no_new_particles=True, formal_runs=0,
                registered_parent_commit=read(REGISTRY)["parent_commit"])
    path=out/"registration_lock.json"
    with path.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write("\n")
    return path


def verify(out):
    out=resolve_out(out)
    lock=read(out/"registration_lock.json")
    live=preflight()
    expected=dict(live,status="H4_method_dates_frozen_before_forcing",
                  phase="registration_only",no_forcing_download=True,
                  no_new_particles=True,formal_runs=0,
                  registered_parent_commit=read(REGISTRY)["parent_commit"])
    if lock!=expected:
        raise ValueError("H4 preregistration or historical source changed")
    return dict(status="registration_frozen_and_verified",path=str(out/"registration_lock.json"),
                qualified_H4_source_count=0)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("plan","preflight","freeze","verify"))
    parser.add_argument("--out",type=Path,default=DEFAULT_OUT)
    args=parser.parse_args()
    if args.command=="plan":
        payload=show_plan()
    elif args.command=="preflight":
        payload=preflight()
    elif args.command=="freeze":
        payload=dict(status="registration_locked",path=str(freeze(args.out)))
    else:
        payload=verify(args.out)
    print(json.dumps(payload,ensure_ascii=False,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
