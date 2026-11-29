"""Read-only H4 input binding, registered cases, clocks and trial order."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import random
import subprocess
from xml.etree import ElementTree

import h4_protocol as frozen
import run_eight_neighbor_h4 as h4
import stall_solver
from h4_protocol import checked_file, digest, read, save
from run_eight_neighbor_rolling import object_digest


HERE = Path(__file__).resolve().parent
ROOT = frozen.ROOT
SOURCE = frozen.DEFAULT_OUT
DEFAULT_OUT = HERE / "results/local_r1"
H4_COMMIT = "49336df9e04068591a64145df33af9ee0096927b"
ARMS = ("C0", "Gated", "RescueOnly", "Stall")
SEEDS = (5101,5102,5201,5202,5301,5302,5401,5402,5501,5502,5601,5602)
DIAGNOSTIC_SEEDS = (5401,5502,5402,5601,5201,5202)
ORDER_SEED = 2026112918
SIDE_EXPANSIONS = 1536
BASELINE_FILES = ("registration_lock.json","acquisition_lock.json","date_lock.json","inputs_lock.json",
                  "protocol.json","s30_lock.json","tasks.json","forcing_inventory.json")
ACCEPTANCE = dict(
    J_5401=56.273365920, Pd_5401=.175151808, lake_date="2025-08-19",
    Pd_guard_pp=.5, date_min_J_gain=.001, J_tolerance=1e-8, strict_J_improvement=1e-10,
)


def sources():
    expected = ("stall_solver.py","study_protocol.py","check_fixed.py","run_study.py",
                "test_stall.py","report_study.py")
    return {file: digest(HERE/file) for file in expected}


def verify_base(*, full=False):
    for name in BASELINE_FILES:
        if not (SOURCE / name).is_file():
            raise ValueError(f"Frozen H4 evidence is missing: {name}")
    hashes = {name:digest(SOURCE / name) for name in BASELINE_FILES}
    if full:
        for name, expected in hashes.items():
            historical = subprocess.check_output(
                ["git","show",f"{H4_COMMIT}:asar_repro/{(SOURCE / name).relative_to(ROOT).as_posix()}"], cwd=ROOT)
            if sha256(historical).hexdigest() != expected:
                raise ValueError(f"H4 artifact differs from the published baseline: {name}")
        original, old = h4.verify_protocol(SOURCE, full=True)
        h4.freeze_s30(SOURCE, original, old["S30"])
        if hashes != verify_base():
            raise ValueError("H4 sources changed during validation")
    return hashes


def validation_evidence(out):
    path = out / "validation/validation.json"
    doc = read(path)
    if doc["status"] != "passed" or doc["sources"] != sources() or doc["environment"] != h4.legacy.environment():
        raise ValueError("Toy and Oracle evidence must pass on the same implementation and environment")
    for name, sha in doc["files"].items():
        checked_file(path.parent, name, sha)
    cases = ElementTree.parse(path.parent/"pytest.xml").findall(".//testcase")
    if (len(cases) != doc["test_count"] or not cases
            or any(c.find(tag) is not None for c in cases for tag in ("failure","skipped","error"))):
        raise ValueError("Toy validation is incomplete")
    return digest(path)


def tasks_for(cases):
    base = {item["case"]["seed"]: item for item in cases.values()}
    if tuple(sorted(base)) != SEEDS:
        raise ValueError("The twelve frozen H4 seeds are required")
    groups = [(seed, rep) for seed in SEEDS for rep in range(3)]
    rng = random.Random(ORDER_SEED)
    rng.shuffle(groups)
    tasks = []
    for seed, rep in groups:
        item = base[seed]
        case = item["case"]
        arms = list(ARMS)
        rng.shuffle(arms)
        tasks.extend(dict(stage="E30", method=arm, repetition=rep, seed=seed, instance=case["id"],
                          site=case["base_scene"], block_id=case["block_id"], date=case["lkp_utc"][:10],
                          particle_sha256=item["input_sha256"], manifest_sha256=item["manifest_sha256"],
                          seconds=30, connectivity=8, footprint="heading_square") for arm in arms)
    return tasks


def plan_diagnostics(original, old_tasks):
    """Map 3/5 and 16/18 s to native work counts using archived C0 r0 progress."""
    plan = {}
    for seed in DIAGNOSTIC_SEEDS:
        task, = [t for t in old_tasks["E30"] if t["seed"]==seed and t["method"]=="C0" and t["repetition"]==0]
        record, result = h4.saved_run(SOURCE, task, original)
        if record["status"] != "valid":
            raise ValueError(f"Missing historical timing anchor for {seed}")
        snap = result["raw"]["phases"][0]["inner"]["diagnostics"]["frontier_snapshots"]
        points = sorted((row["elapsed_s"],row["expanded"]) for row in snap)
        counts = {}
        for sec in (3,5,16,18):
            lo = max((v for v in points if v[0] <= sec), default=None)
            hi = min((v for v in points if v[0] >= sec), default=None)
            if lo is None or hi is None:
                raise ValueError("Historical timing anchors do not cover both checkpoints")
            count = lo[1] if lo[0] == hi[0] else round(lo[1]+(hi[1]-lo[1])*(sec-lo[0])/(hi[0]-lo[0]))
            counts[str(sec)] = count
        if not 0 < counts["3"] < counts["5"] < counts["16"] < counts["18"]:
            raise ValueError(f"Invalid fixed primary expansion sequence: {seed}")
        plan[str(seed)] = dict(counts=counts, archived_snapshots=[list(row) for row in points],
                               anchor_task=task, anchor_result_sha256=record["files"]["result.json"])
    return plan


def historical_quality():
    import csv

    report = SOURCE / "reports/20261129T040008278524Z"
    audit = read(report/"summary.json")
    checked_file(report,"seed_pairs.csv",audit["report_files"]["seed_pairs.csv"])
    with (report/"seed_pairs.csv").open(encoding="utf-8",newline="") as stream:
        rows = [row for row in csv.DictReader(stream)
                if row["pair"]=="Gated_vs_C0" and row["seed"] in ("5201","5202")]
    if len(rows) != 2:
        raise ValueError("Historical Lake protection references changed")
    return {row["seed"]:dict(J=float(row["arm_J"]),Pd=float(row["arm_Pd"]),C0_J=float(row["baseline_J"]))
            for row in rows}


def freeze(out):
    if (out/"protocol.json").exists():
        return lock(out, full=True)
    if any((out/name).exists() for name in ("fixed_work.json","runs","tasks.json")):
        raise ValueError("Freeze the plan before touching real search states")
    baseline = verify_base(full=True)
    validation_sha = validation_evidence(out)
    original, old_tasks = h4.verify_protocol(SOURCE)
    if (original["config"]["search"]["solver_reserve_s"] != 2
            or original["config"]["execution"]["outer_deadline_s"] != 30
            or original["config"]["solver"]["max_open"] != 100000):
        raise ValueError("Original timed H4 configuration changed")
    tasks = tasks_for(original["cases"])
    assert len(tasks) == 144 and len({frozen.task_id(task) for task in tasks}) == 144
    save(out/"tasks.json", tasks)
    protocol = dict(status="frozen_before_fixed_or_formal", scope="seen_H4_mechanism_validation",
                    baseline_commit=H4_COMMIT, baseline_sha256=baseline,
                    original_environment=original["environment"], config=original["config"],
                    sources=sources(), validation_sha256=validation_sha,
                    stall=stall_solver.settings(), order_seed=ORDER_SEED, tasks_sha256=digest(out/"tasks.json"),
                    diagnostics=plan_diagnostics(original,old_tasks), diagnostic_seeds=list(DIAGNOSTIC_SEEDS),
                    matched_side_cap=SIDE_EXPANSIONS, acceptance=ACCEPTANCE,
                    lake_historical=historical_quality(), budget_seconds=4320,
                    witness_routes_injected=False, formal_optimality_certificate=False)
    save(out/"protocol.json", protocol)
    print("Frozen six fixed-work cases and 144 serial 30 s comparisons.", flush=True)
    return protocol,tasks,original


def lock(out, *, full=False):
    p = read(out/"protocol.json")
    live_sources = sources()
    if (p["baseline_commit"] != H4_COMMIT or p["status"] != "frozen_before_fixed_or_formal"
            or p["sources"] != live_sources or p["baseline_sha256"] != verify_base(full=full)
            or p["stall"] != stall_solver.settings() or p["acceptance"] != ACCEPTANCE
            or p["order_seed"] != ORDER_SEED or p["matched_side_cap"] != SIDE_EXPANSIONS
            or p["witness_routes_injected"] is not False or p["formal_optimality_certificate"] is not False):
        raise ValueError("The frozen intervention or H4 inputs changed")
    original, old = h4.verify_protocol(SOURCE)
    tasks = read(checked_file(out,"tasks.json",p["tasks_sha256"]))
    if (p["config"] != original["config"] or p["original_environment"] != h4.legacy.environment()
            or p["budget_seconds"] != 4320 or tasks != tasks_for(original["cases"])):
        raise ValueError("Unregistered environment, task order or search configuration")
    if full and (p["validation_sha256"] != validation_evidence(out)
                 or p["diagnostics"] != plan_diagnostics(original,old)
                 or p["lake_historical"] != historical_quality()):
        raise ValueError("Unregistered H4 fixed-work or target evidence")
    return p,tasks,original


def fixed_gate(out):
    doc = read(out/"fixed_work.json")
    if (doc["status"] != "passed" or doc["protocol_sha256"] != digest(out/"protocol.json")
            or doc["seeds"] != list(DIAGNOSTIC_SEEDS)):
        raise ValueError("All six common-frontier checks must pass")
    for name, sha in doc["files"].items():
        checked_file(out,name,sha)
    return digest(out/"fixed_work.json")
