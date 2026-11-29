"""H4 registration, ordered tasks, and separately frozen code and evidence."""
from __future__ import annotations

import random
import subprocess
from pathlib import Path

from h3_protocol import choose_dates, digest, instances_for, read, save, stamp
from h4_registration import DEFAULT_OUT, H2_LOCK, H3_LOCK, REGISTRY, ROOT, resolve_out, verify

PRE_REGISTRATION_COMMIT = "42b8cd5945602d93397febdfdb5facd3b08c25f7"
RAW = ROOT / "data/raw/h4"
DOCS = REGISTRY.parent
H3 = ROOT / "outputs/second_innovation_h3_20261128/local_r1"
H3_GATED = ROOT / "outputs/p2_h3_gated_30s"
ABLATION_OUT = ROOT / "outputs/second_innovation_h4_ablation_20261129/local_r1"
ARMS = ("C0", "Lazy", "Gated")
ABLATION_ARMS = ("C0", "Lazy", "GateOnly", "RescueOnly", "FullGated")
ABLATION_SEEDS = (3401, 4401, 4402, 4501, 4601)
ATTEMPTS = 3
P1_FILES = (
    "scripts/h4_registration.py", "scripts/h4_protocol.py", "scripts/h4_acquire.py",
    "scripts/h4_hycom.py", "scripts/prepare_eight_neighbor_h4.py",
    "src/asar_repro/h4_forcing.py", "scripts/h2_acquire.py", "scripts/h2_hycom.py",
    "scripts/h3_acquire.py", "scripts/h3_hycom_dap.py", "scripts/h3_protocol.py",
    "configs/eight_neighbor_h2.json", "configs/stage7_scenarios.yaml",
    "src/asar_repro/forcing.py", "src/asar_repro/h2_forcing.py",
    "src/asar_repro/h2_inputs.py", "src/asar_repro/historical_drift.py",
)


def checked_file(root, name, expected):
    root = Path(root).resolve()
    relative = Path(name)
    path = (root / relative).resolve()
    if (relative.is_absolute() or ".." in relative.parts or not path.is_relative_to(root)
            or not path.is_file() or digest(path) != expected):
        raise ValueError(f"Missing, escaped or changed H4 evidence: {name}")
    return path


def verify_files(root, files):
    for name, sha in files.items():
        checked_file(root, name, sha)


def inventory(paths, root=ROOT):
    return {path.relative_to(root).as_posix(): digest(path) for path in sorted(paths)}


def historical_source_inventory():
    original = read(H3 / "protocol.json")["source_sha256"]
    verify_files(ROOT, original)
    return original


def registration(out):
    verify(out)
    reviewed = sorted(DOCS.glob("*.md")) + sorted(DOCS.glob("*.json"))
    for path in reviewed:
        relative = path.relative_to(ROOT).as_posix()
        blob = subprocess.check_output(
            ["git", "show", f"{PRE_REGISTRATION_COMMIT}:asar_repro/{relative}"], cwd=ROOT)
        live = path.read_bytes()
        # Git for Windows can materialize the registered text blobs as CRLF.
        # The registration lock also binds the exact working-tree bytes.
        if live != blob and live != blob.replace(b"\n", b"\r\n"):
            raise ValueError(f"Pre-registered H4 rules changed: {relative}")
    registry = read(REGISTRY)
    old_blocks = read(H2_LOCK)["blocks"] + read(H3_LOCK)["selected"]
    old_seeds = {seed for block in old_blocks for seed in block["seeds"]}
    old_h3_trials = read(H3_GATED / "results/local_r1/protocol.json")["tasks"]
    old_seeds.update(task["seed"] for task in old_h3_trials)
    if any(seed in old_seeds for block in registry["blocks"] for seed in block["seeds"]):
        raise ValueError("Registered H4 particle seed was already tested in H2/H3")
    return registry


def acquisition_identity(out, *, write=False):
    registry = registration(out)
    if registry["forcing"]["max_attempts_per_request"] != ATTEMPTS:
        raise ValueError("H4 source request limit changed")
    path = out / "acquisition_lock.json"
    expected = dict(
        status="acquisition_and_qualification_code_frozen", registration_sha256=digest(out / "registration_lock.json"),
        sources=inventory(ROOT / name for name in P1_FILES), historical_scope="H2/H3 frozen files read only",
    )
    if write and not path.exists():
        if any((out / name).exists() for name in ("sources", "qualification", "date_lock.json", "inputs", "runs")):
            raise ValueError("Acquisition code must be frozen before capturing H4 forcing")
        historical_source_inventory()
        save(path, expected)
    if read(path) != expected:
        raise ValueError("H4 source acquisition implementation or registration lock changed")
    return registry


def instance_tasks(cases, registry):
    repetitions = registry["method"]["repetitions"]
    total = registry["method"]["max_seconds"]
    rng = random.Random(registry["execution"]["task_shuffle_seed"])
    s30, groups = [], []
    for identity, evidence in sorted(cases.items(), key=lambda item: item[1]["case"]["seed"]):
        case = evidence["case"]
        base = dict(instance=identity, seed=case["seed"], site=case["base_scene"], date=case["lkp_utc"][:10],
                    block_id=case["block_id"], particle_sha256=evidence["input_sha256"],
                    manifest_sha256=evidence["manifest_sha256"], seconds=total)
        s30.append(dict(base, stage="S30", method="PT_then_original_paper_greedy",
                        repetition=0, connectivity=4, footprint="axis_square"))
        for rep in range(repetitions):
            pair = [dict(base, stage="E30", method=arm, repetition=rep, connectivity=8,
                         footprint="heading_square") for arm in ARMS]
            rng.shuffle(pair)
            groups.append(pair)
    rng.shuffle(groups)
    return {"S30": s30, "E30": [task for pair in groups for task in pair]}


def ablation_tasks(cases, registry):
    rng = random.Random(registry["execution"]["task_shuffle_seed"])
    groups = []
    for record in sorted(cases.values(), key=lambda item: item["case"]["seed"]):
        case = record["case"]
        for rep in range(registry["method"]["repetitions"]):
            group = [
                dict(instance=case["id"], seed=case["seed"], site=case["base_scene"],
                     date=case["lkp_utc"][:10], block_id=case["block_id"],
                     stage="ABL", method=method, repetition=rep,
                     seconds=registry["method"]["max_seconds"], connectivity=8,
                     footprint="heading_square", particle_sha256=record["input_sha256"],
                     manifest_sha256=record["manifest_sha256"])
                for method in ABLATION_ARMS
            ]
            rng.shuffle(group)
            groups.append(group)
    rng.shuffle(groups)
    return [task for group in groups for task in group]


def task_id(task):
    return f"{task['stage']}_{task['instance']}_r{task['repetition']}_{task['method']}"
