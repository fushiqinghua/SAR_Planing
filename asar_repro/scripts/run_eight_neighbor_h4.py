#!/usr/bin/env python3
"""Freeze and run H4 and its separate seen-data controls with serial child processes."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import csv
from hashlib import sha256
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter, process_time, sleep
import traceback
from unittest.mock import patch
from xml.etree import ElementTree as ET

import psutil

import h4_protocol as h4
import run_eight_neighbor_h2 as h2
import run_eight_neighbor_h3 as h3
import run_eight_neighbor_rolling as legacy
from h4_protocol import ROOT, checked_file, digest, read, save, stamp, task_id
from prepare_eight_neighbor_h4 import load_h4_input, verify_inputs

GATED_PATH = h4.H3_GATED / "gated_solver.py"
sys.path.insert(0, str(h4.H3_GATED))
import gated_solver as gated
from h4_ablation import solve_gate_only, solve_rescue_only

from asar_repro import physical_rolling as rolling

H2_CONFIG = ROOT / "configs/eight_neighbor_h2.json"
TOL = 1e-8
LAZY_CUTOFF_S = 5.95
TARGETED = (
    "tests/test_h4_registration.py", "tests/test_h4_forcing.py", "tests/test_h4_execution.py",
    "outputs/p2_h3_gated_30s/test_gated_solver.py", *h3.TARGETED,
    "tests/test_physical_model.py",
)
SOLVERS = dict(Lazy=gated.solve_original_lazy, Gated=gated.solve_gated, FullGated=gated.solve_gated,
               GateOnly=solve_gate_only, RescueOnly=solve_rescue_only)
STOP_REASONS = {"max_seconds", "frontier_exhausted", "max_open", "max_archive", "max_archive_history"}


def configuration(registry):
    method = registry["method"]
    original = read(h4.H3_GATED / "results/local_r1/protocol.json")
    keys = ("guide_weight", "max_open", "completion_every", "completion_max_calls",
            "archive", "archive_limit", "archive_history_limit", "pd_tolerance")
    solver = dict(completion="greedy", objective="J", **{key: method[key] for key in keys})
    if (Path(gated.__file__).resolve() != GATED_PATH.resolve() or solver != original["solver"]
            or gated.settings() != registry["gated_policy"] or gated.settings() != original["gated_settings"]
            or original["lazy_cutoff_s"] != LAZY_CUTOFF_S or method["max_seconds"] != 30
            or method["solver_reserve_s"] != original["solver_reserve_s"]):
        raise ValueError("The original C0/Lazy/Gated parameters changed")
    config_h2 = read(H2_CONFIG)
    requested = registry["execution"]
    if (config_h2["objective"]["initial_particles"] != 500
            or config_h2["objective"]["q"] != method["q"]
            or config_h2["objective"]["speed_m_s"] != method["speed_m_s"]
            or str(requested["env_numeric_threads"]) != "1"):
        raise ValueError("The original physical and particle options changed")
    search = original["search"]
    if search["solver_reserve_s"] != 2 or method["solver_reserve_s"] != 2:
        raise ValueError("H4 E30 requires a common two-second delivery reserve")
    return dict(method=method, solver=solver, search=search, gated_settings=gated.settings(),
                lazy_cutoff_s=LAZY_CUTOFF_S, initialization=h2.initialization_options(config_h2),
                threads=config_h2["thread_environment"], execution=requested,
                sample_interval_s=original["sample_interval_s"], thresholds=registry["evaluation"])


def sources():
    files = legacy.source_inventory(H2_CONFIG)
    added = [*h4.DOCS.glob("*"), *h4.H3_GATED.glob("*.py"), H2_CONFIG,
             ROOT / "configs/stage7_scenarios.yaml"]
    return files | h4.inventory(path for path in added if path.is_file())


def worker_env():
    env = h3.worker_env()
    entries = (ROOT / "scripts", h4.H3_GATED, ROOT / "outputs/p2_h3_frontier_diagnostic")
    env["PYTHONPATH"] = os.pathsep.join([*(str(entry) for entry in entries), env["PYTHONPATH"]])
    return env


def validate(out):
    h4.registration(out)
    env, code = legacy.environment(), sources()
    directory = out / "validation" / stamp()
    directory.mkdir(parents=True, exist_ok=False)
    records = []
    for name, tests in (("targeted", TARGETED), ("full", ("tests",))):
        junit = directory / f"{name}.xml"
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={junit}"]
        scratch = os.environ.get("ASAR_H4_PYTEST_PARENT")
        if scratch:
            command.append(f"--basetemp={Path(scratch).resolve(strict=True) / (directory.name + '_' + name)}")
        command.extend(tests)
        save(directory / f"{name}.command.json", dict(argv=command, cwd=str(ROOT), hash_seed=0))
        with (directory / f"{name}.stdout.log").open("xb") as stdout, (directory / f"{name}.stderr.log").open("xb") as stderr:
            process = subprocess.run(command, cwd=ROOT, env=worker_env(), stdout=stdout, stderr=stderr)
        cases = ET.parse(junit).findall(".//testcase") if junit.is_file() else []
        bad = sum(any(case.find(tag) is not None for tag in ("failure", "error", "skipped")) for case in cases)
        records.append(dict(scope=name, count=len(cases), failures_errors_skips=bad, returncode=process.returncode,
                            files=h4.inventory(directory.glob(f"{name}.*"), directory)))
        print(f"{name}: {len(cases)} tests, {bad} failures/errors/skips, exit {process.returncode}", flush=True)
        if process.returncode or not cases or bad:
            break
    okay = len(records) == 2 and all(x["returncode"] == 0 and x["count"] and not x["failures_errors_skips"] for x in records)
    unchanged = env == legacy.environment() and code == sources()
    save(directory / "validation.json", dict(status="passed" if okay and unchanged else "blocked",
                                             sources=code, environment=env, records=records,
                                             registration_sha256=digest(out / "registration_lock.json")))
    if not (okay and unchanged):
        raise RuntimeError(f"H4 test gate blocked. Evidence at {directory}")
    return directory / "validation.json"


def check_validation(registered_out, path, code, env):
    evidence = read(path)
    if (evidence["status"] != "passed" or evidence["sources"] != code or evidence["environment"] != env
            or evidence["registration_sha256"] != digest(registered_out / "registration_lock.json")
            or [record["scope"] for record in evidence["records"]] != ["targeted", "full"]):
        raise ValueError("H4 requires passing tests on the exact frozen code and environment")
    for record in evidence["records"]:
        if record["returncode"] or not record["count"] or record["failures_errors_skips"]:
            raise ValueError("H4 test counts are incomplete")
        h4.verify_files(path.parent, record["files"])


def ablation_inputs():
    """Validate and reuse only the five registered H3 archives and routes, read-only."""
    h4.historical_source_inventory()
    source = h4.H3
    protocol = read(source / "protocol.json")
    tasks = read(checked_file(source, "tasks.json", protocol["tasks_sha256"]))
    inputs = h3.verify_inputs(source, full=True)["cases"]
    prior = read(source / "s30_lock.json")
    if (prior["status"] != "shared_S30_locked" or prior["protocol_sha256"] != digest(source / "protocol.json")
            or protocol["cases"] != inputs):
        raise ValueError("The frozen H3 archive/S30 evidence changed")
    cases, references = {}, {}
    for task in tasks["S30"]:
        if task["seed"] not in h4.ABLATION_SEEDS:
            continue
        identity = task["instance"]
        case = inputs[identity]
        run = h3.saved_task(source, task, protocol)
        ref = prior["references"][identity]
        score = run["result"]["physical_replay"]
        evidence = dict(run_id=run["run_id"], waypoints=score["waypoints"], J=score["J"], Pd=score["pd_final"],
                        observation_times_s=score["observation_times_s"], particle_sha256=task["particle_sha256"],
                        record_sha256=digest(source / "runs" / run["run_id"] / "record.json"))
        if evidence != ref:
            raise ValueError(f"Historical S30 input changed at {identity}")
        cases[identity], references[identity] = case, ref
    if {record["case"]["seed"] for record in cases.values()} != set(h4.ABLATION_SEEDS):
        raise ValueError("Ablation must use only its registered five seen H3 seeds")
    fingerprints = {name: digest(source / name) for name in
                    ("protocol.json", "s30_lock.json", "date_lock.json", "inputs_lock.json", "tasks.json")}
    return cases, references, fingerprints


def base_evidence(out):
    return {name: digest(out / name) for name in
            ("registration_lock.json", "acquisition_lock.json", "date_lock.json", "inputs_lock.json")}


def freeze(out, registered_out, *, ablation):
    if (out / "protocol.json").exists():
        return verify_protocol(out, full=True)
    if (out / "runs").exists():
        raise ValueError("Freeze H4 code, inputs and plan before any search")
    path_list = sorted((registered_out / "validation").glob("*/validation.json"))
    if not path_list:
        raise ValueError("H4 targeted and full validation must pass before freezing tasks")
    registry = h4.registration(registered_out)
    config, code, env = configuration(registry), sources(), legacy.environment()
    validation = path_list[-1]
    check_validation(registered_out, validation, code, env)
    if ablation:
        if (registered_out / "runs").exists():
            raise ValueError("Freeze the ablation protocol before scoring H4")
        cases, references, inputs = ablation_inputs()
        tasks = {"ABL": h4.ablation_tasks(cases, registry)}
        expected, role = {"ABL": 75}, "seen_h3_development_ablation"
    else:
        cases = verify_inputs(out, full=True)["cases"]
        references, inputs = None, base_evidence(out)
        tasks = h4.instance_tasks(cases, registry)
        expected, role = {"S30": 12, "E30": 108}, "independent_new_h4_dates"
    if ({stage: len(rows) for stage, rows in tasks.items()} != expected
            or len({task_id(task) for rows in tasks.values() for task in rows}) != sum(expected.values())):
        raise ValueError("The executable task matrix does not match H4 registration")
    save(out / "tasks.json", tasks)
    protocol = dict(status="frozen_before_search", role=role, config=config, cases=cases,
                    references=references, inputs=inputs, sources=code, environment=env,
                    registered_out=str(registered_out), registration_sha256=digest(registered_out / "registration_lock.json"),
                    validation_file=validation.relative_to(registered_out).as_posix(), validation_sha256=digest(validation),
                    tasks_sha256=digest(out / "tasks.json"),
                    algorithm_budget_seconds=sum(expected.values()) * config["method"]["max_seconds"],
                    formal_optimality_certificate=False)
    save(out / "protocol.json", protocol)
    print(f"Frozen {role}: {expected}, algorithm budget {protocol['algorithm_budget_seconds']} seconds", flush=True)
    return protocol, tasks


def verify_protocol(out, *, full=False):
    p = read(out / "protocol.json")
    tasks = read(checked_file(out, "tasks.json", p["tasks_sha256"]))
    registered_out = h4.resolve_out(Path(p["registered_out"]))
    registration_path = checked_file(registered_out, "registration_lock.json", p["registration_sha256"])
    validation = checked_file(registered_out, p["validation_file"], p["validation_sha256"])
    if p["status"] != "frozen_before_search" or p["formal_optimality_certificate"] is not False:
        raise ValueError("H4 executable protocol changed")
    if not full:
        return p, tasks
    registry = h4.registration(registration_path.parent)
    if p["role"] == "independent_new_h4_dates":
        if registered_out != out:
            raise ValueError("H4 registration and execution folders must coincide")
        cases, references, inputs = verify_inputs(out, full=True)["cases"], None, base_evidence(out)
        order = h4.instance_tasks(cases, registry)
        expected_budget = 3600
    elif p["role"] == "seen_h3_development_ablation":
        cases, references, inputs = ablation_inputs()
        order = {"ABL": h4.ablation_tasks(cases, registry)}
        expected_budget = 2250
    else:
        raise ValueError("Unrecognized H4 protocol scope")
    if (p["sources"] != sources() or p["environment"] != legacy.environment() or p["config"] != configuration(registry)
            or p["inputs"] != inputs or p["cases"] != cases or p["references"] != references
            or tasks != order or p["algorithm_budget_seconds"] != expected_budget):
        raise ValueError("Frozen H4 code, environment, inputs or task order changed")
    check_validation(registered_out, validation, p["sources"], p["environment"])
    return p, tasks


def compare_scores(original, scalar):
    for score in (original, scalar):
        legacy.validate_score(score, TOL)
    for key in ("waypoints", "connectivity", "footprint", "observation_times_s", "last_edge_partial"):
        if original[key] != scalar[key]:
            raise ValueError(f"Independent H4 route differs at {key}")
    for key in ("J", "pd_final", "physical_duration_s", "distance_m"):
        if abs(original[key] - scalar[key]) > TOL:
            raise ValueError(f"Independent H4 score differs at {key}")
    for key in ("survival", "final_weights"):
        if len(original[key]) != len(scalar[key]) or any(
                abs(a - b) > TOL for a, b in zip(original[key], scalar[key], strict=True)):
            raise ValueError(f"Independent H4 replay differs at {key}")


def reference_for(out, task, p):
    if task["stage"] == "ABL":
        ref = p["references"][task["instance"]]
    else:
        lock = read(out / "s30_lock.json")
        if (lock["status"] != "shared_S30_locked" or lock["protocol_sha256"] != digest(out / "protocol.json")
                or len(lock["references"]) != 12):
            raise ValueError("E30 must start only after the twelve common S30 routes are frozen")
        ref = lock["references"][task["instance"]]
    if ref["particle_sha256"] != task["particle_sha256"]:
        raise ValueError("H4 S30 particle fingerprint differs from the worker's input")
    return ref


def validate_arm(method, diagnostics, config, inner):
    gate = diagnostics.get("gated")
    ablation = diagnostics.get("h4_ablation")
    if method in {"Gated", "FullGated", "RescueOnly"}:
        if not gate or gate["configuration"] != config["gated_settings"]:
            raise ValueError("Unregistered Gated code path")
        lazy_path = gate["mode"] == "lazy"
        if method == "RescueOnly" and (lazy_path or ablation != dict(
                mode="single_global", probability_gate=False, rescue=True)):
            raise ValueError("RescueOnly must start at the unchanged global OPEN")
    elif method == "GateOnly":
        if gate or not ablation or ablation["probability_gate"] is not True or ablation["rescue"] is not False:
            raise ValueError("GateOnly must disable bounded continuation")
        lazy_path = ablation["mode"] == "lazy"
    else:
        if gate or ablation:
            raise ValueError("H4 C0/Lazy control was exposed to the intervention")
        lazy_path = method == "Lazy"
    expected = config["method"]["lazy" if lazy_path else "control"]
    if inner["algorithm"] != expected:
        raise ValueError("H4 routed to a changed core solver")
    schedule = diagnostics.get("progress_schedule")
    if lazy_path:
        if not schedule or abs(schedule["qualification_cutoff_s"] - config["lazy_cutoff_s"]) > TOL:
            raise ValueError("Original Lazy activation clock changed")
    elif diagnostics.get("lazy_frontier") is not None:
        raise ValueError("H4 global control used a Lazy frontier")
    return gate


def audit_continuation(problem, gate, inner):
    if not gate:
        return []
    paths = {(problem.start,): problem.initial_state()}
    audit = []
    for wave in gate["attempts"]:
        evidence = []
        for root in wave["shortlist"]:
            path = tuple(root["path"])
            for length in range(2, len(path) + 1):
                prefix = path[:length]
                if prefix not in paths:
                    paths[prefix] = problem.advance(paths[prefix[:-1]], prefix[-1], connectivity=8)
            state = paths[path]
            if (path[0] != problem.start or state.terminal or path[-1] != root["vertex"]
                    or state.tick != root["tick"] or len(path) - 1 != root["depth"]):
                raise ValueError("Logged continuation root cannot be reconstructed")
            evidence.append(dict(path=list(path), path_sha256=legacy.object_digest(list(path)),
                                 weights_sha256=sha256(state.weights.tobytes()).hexdigest(),
                                 tick=state.tick, vertex=state.vertex, J=state.J, time_s=state.time_s,
                                 insertion_serial=root["serial"]))
        winning = wave["winning_root"]
        if winning is not None and winning not in [root["path"] for root in evidence]:
            raise ValueError("A side-wave incumbent has no original OPEN ancestor")
        audit.append(dict(checkpoint_s=wave["checkpoint_s"], roots=evidence, winning_root=winning))
    for improvement in gate["side_improvements"]:
        original, _ = h3.dual_replay(problem, improvement["waypoints"], 8)
        if (abs(original["J"] - improvement["J"]) > TOL
                or abs(original["pd_final"] - improvement["pd_final"]) > TOL):
            raise ValueError("Bounded continuation event failed independent H4 replay")
    if gate["selected_source"] == "bounded_completion":
        if not any(row["winning_root"] and inner["waypoints"][:len(row["winning_root"])] == row["winning_root"]
                   for row in audit):
            raise ValueError("Selected side solution does not extend a live root")
    return audit


def solve_e30(problem, task, ref, config):
    method = task["method"]
    alternate = SOLVERS.get(method)
    if alternate is None and method != "C0":
        raise ValueError(f"Unregistered H4 arm: {method}")
    with nullcontext() if alternate is None else patch.object(rolling, "solve_physical_refinement", alternate):
        start, cpu = perf_counter(), process_time()
        outer = rolling.run_physical_rolling(
            problem, method="C0", initial_waypoints=ref["waypoints"], total_seconds=task["seconds"],
            solver_options=config["solver"], **config["search"],
        )
        elapsed, spent = perf_counter() - start, process_time() - cpu
    return outer, elapsed, spent


def verify_delivery(result, task, p, out):
    original, scalar = result["physical_replay"], result["independent_replay"]
    compare_scores(original, scalar)
    inputs = result["inputs"]
    case = p["cases"][task["instance"]]["case"]
    wall, cpu = result["algorithm_wall_s"], result["algorithm_cpu_s"]
    if (result["task"] != task or result["formal_optimality_certificate"] is not False
            or original["footprint"] != "heading_square" or original["connectivity"] != task["connectivity"]
            or inputs["case"] != case or inputs["particle_sha256"] != task["particle_sha256"]
            or inputs["manifest_sha256"] != task["manifest_sha256"] or inputs["forcing_kind"] != "historical_real"
            or inputs["opendrift_runs_in_search"] != 0 or not math.isfinite(wall) or not math.isfinite(cpu)
            or wall <= 0 or cpu < 0):
        raise ValueError("H4 worker identity, original score, or offline archive differs")
    budget_ok = wall <= task["seconds"]
    if task["stage"] == "S30":
        seed, axis = result["initialization"], result["axis_independent_replay"]
        legacy.validate_score(axis, TOL)
        if (seed["status"] != "valid" or seed["waypoints"] != original["waypoints"]
                or axis["waypoints"] != original["waypoints"] or axis["footprint"] != "axis_square"
                or axis["observation_times_s"] != original["observation_times_s"]
                or axis["connectivity"] != 4 or abs(axis["J"] - seed["J"]) > TOL
                or abs(axis["pd_final"] - seed["pd_final"]) > TOL
                or any(not 0 <= row["elapsed_s"] <= task["seconds"] for row in seed["history"])):
            raise ValueError("H4 S30 failed its PT/paper_greedy bridge and delivery checks")
    else:
        ref = reference_for(out, task, p)
        config = p["config"]
        raw = result["raw"]
        phase, = raw["phases"]
        inner = phase["inner"]
        legacy.validate_phase_ledger(raw, task["seconds"], TOL)
        if (raw["status"] != "completed" or raw["error"] is not None
                or raw["method"] != "C0" or raw["total_seconds"] != task["seconds"]
                or raw["source_base"] != legacy.BASE_COMMIT or raw["solver_options"] != config["solver"]
                or raw["global_optimality_certified"] is not False or raw["epsilon_certificate"] is not None
                or any(raw[key] != value for key, value in config["search"].items())
                or raw["initial_score"]["waypoints"] != ref["waypoints"]
                or inner["initial_score"]["waypoints"] != ref["waypoints"]
                or abs(raw["initial_score"]["J"] - ref["J"]) > TOL
                or abs(raw["initial_score"]["pd_final"] - ref["Pd"]) > TOL
                or result["reference_sha256"] != legacy.object_digest(ref)
                or inner["error"] is not None or inner["objective"] != "J"
                or inner["stop_reason"] not in STOP_REASONS
                or inner.get("max_expansions") is not None or inner.get("state_merge") is not None
                or original["observation_times_s"] != ref["observation_times_s"]
                or raw["waypoints"] != original["waypoints"] or abs(raw["J"] - original["J"]) > TOL
                or abs(raw["pd_final"] - original["pd_final"]) > TOL
                or result["execution_audit"]["status"] != "passed"):
            raise ValueError("H4 route, frozen method, deadline or S30 reference differs")
        validate_arm(task["method"], inner["diagnostics"], config, inner)
        budget_ok &= raw["wall_s"] <= task["seconds"]
    if result["status"] != ("valid" if budget_ok else "overbudget"):
        raise ValueError("H4 over-budget classification differs from the outer clock")
    return budget_ok


def run_worker(out, identity):
    p, tasks = verify_protocol(out)
    folder = out / "runs" / identity
    task, = (row for stage in tasks.values() for row in stage if task_id(row) == identity)
    if (read(folder / "task.json") != task or os.environ.get("ASAR_OFFLINE") != "1"
            or os.environ.get("PYTHONHASHSEED") != "0" or legacy.environment() != p["environment"]
            or any(os.environ.get(key) != value for key, value in p["config"]["threads"].items())):
        raise ValueError("H4 must use the single-thread offline worker and frozen task")
    result = dict(task=task, formal_optimality_certificate=False)
    try:
        case = p["cases"][task["instance"]]
        t0 = perf_counter()
        if task["stage"] == "ABL":
            heading, _, _, info = h3.load_h3_input(h4.H3, case["case"], case["h3_evidence"], "heading_square")
        else:
            heading, _, _, info = load_h4_input(out, case, "heading_square")
        if task["stage"] == "S30":
            axis, grid, discrete, _ = load_h4_input(out, case, "axis_square")
        result.update(inputs=info, input_load_s=perf_counter() - t0)
        if heading.q != .78 or heading.speed_m_s != 20:
            raise ValueError("H4 input has different frozen q or ground speed")
        legacy.assert_local_project_modules()
        if task["stage"] == "S30":
            initial = h2.followup.initialize_case(p["config"]["initialization"], task, axis, grid, discrete, heading)
            wall, cpu = initial["algorithm_wall_s"], initial["algorithm_cpu_s"]
            paths = initial["waypoints"]
            result.update(initialization=initial, algorithm_wall_s=wall, algorithm_cpu_s=cpu)
            audit_started = perf_counter()
            _, axis_scalar = h3.dual_replay(axis, paths, 4)
            result["axis_independent_replay"] = axis_scalar
        else:
            ref = reference_for(out, task, p)
            raw, wall, cpu = solve_e30(heading, task, ref, p["config"])
            result.update(raw=raw, algorithm_wall_s=wall, algorithm_cpu_s=cpu, reference_sha256=legacy.object_digest(ref))
            audit_started = perf_counter()
            paths = raw["waypoints"]
            phase, = raw["phases"]
            inner = phase["inner"]
            if raw["status"] != "completed" or raw["error"] is not None or inner is None or inner["error"] is not None:
                raise ValueError(f"H4 solver failed: {raw['error']}")
            gate = validate_arm(task["method"], inner["diagnostics"], p["config"], inner)
            result["continuation_ancestors"] = audit_continuation(heading, gate, inner)
            result["execution_audit"] = legacy.audit_execution(heading, raw, ref, TOL)
            result["delivery"] = dict(
                accepted=phase["accepted"], disposition=phase["reason"], acceptance_s=phase["acceptance_compute_s"],
                inner_return_s=phase["inner_return_compute_s"], fallback_s30=paths == ref["waypoints"],
                inner_source=gate["selected_source"] if gate else "core_solver",
                delivered_source=(gate["selected_source"] if gate else "core_solver") if phase["accepted"] else "S30",
            )
        original, scalar = h3.dual_replay(heading, paths, task["connectivity"])
        outer_t = max(wall, result.get("raw", {}).get("wall_s", wall))
        result.update(physical_replay=original, independent_replay=scalar,
                      status="valid" if outer_t <= task["seconds"] else "overbudget",
                      deadline_overshoot_s=max(0.0, outer_t - task["seconds"]), audit_wall_s=perf_counter() - audit_started)
        verify_delivery(result, task, p, out)
        save(folder / "result.json", legacy.failure_safe(result))
    except BaseException as error:
        save(folder / "rejected_result.json", legacy.failure_safe(dict(
            result=result, error=str(error), error_type=type(error).__name__, traceback=traceback.format_exc(),
        )))
        raise


def stage_fingerprints(out, stage):
    names = ["protocol.json", "tasks.json"]
    if stage == "E30":
        names.append("s30_lock.json")
    return {name: digest(out / name) for name in names}


def saved_run(out, task, p):
    folder = out / "runs" / task_id(task)
    record = read(folder / "record.json")
    if (record["task"] != task or read(checked_file(folder, "task.json", record["files"]["task.json"])) != task
            or record["frozen_evidence"] != stage_fingerprints(out, task["stage"])):
        raise ValueError(f"H4 record identity changed: {folder}")
    h4.verify_files(folder, record["files"])
    if record["status"] in {"valid", "overbudget"}:
        result = read(checked_file(folder, "result.json", record["files"]["result.json"]))
        if record["returncode"] != 0 or record["watchdog"] or record["peak_rss_bytes"] <= 0:
            raise ValueError(f"H4 worker failure was labelled valid: {folder}")
        if verify_delivery(result, task, p, out) != (record["status"] == "valid"):
            raise ValueError(f"H4 saved result validity label changed: {folder}")
        return record, result
    if record["status"] != "failed":
        raise ValueError(f"Unknown H4 record status: {record['status']}")
    return record, None


def launch(out, task, p):
    identity = task_id(task)
    folder = out / "runs" / identity
    if (folder / "record.json").exists():
        return saved_run(out, task, p)[0]
    if folder.exists():
        raise ValueError(f"Interrupted H4 run preserved without retry: {folder}")
    folder.mkdir(parents=True, exist_ok=False)
    save(folder / "task.json", task)
    args = [sys.executable, str(Path(__file__).resolve()), "_worker", "--out", str(out), "--run-id", identity]
    evidence = stage_fingerprints(out, task["stage"])
    execution = p["config"]["execution"]
    started, peak, reason, rc, error, status = perf_counter(), 0, None, None, None, "failed"
    interrupted = False
    try:
        with ((folder / "stdout.log").open("xb") as stdout, (folder / "stderr.log").open("xb") as stderr,
              (folder / "rss.csv").open("x", newline="", encoding="ascii") as rss):
            samples = csv.writer(rss)
            samples.writerow(["elapsed_s", "rss_bytes"])
            flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            with subprocess.Popen(args, cwd=ROOT, env=worker_env(), stdout=stdout, stderr=stderr, creationflags=flags) as child:
                process = psutil.Process(child.pid)
                try:
                    while child.poll() is None:
                        delta = perf_counter() - started
                        try:
                            value = process.memory_info().rss
                        except psutil.NoSuchProcess:
                            break
                        peak = max(peak, value)
                        samples.writerow((delta, value))
                        if peak > execution["rss_watchdog_bytes"]:
                            reason = "rss_limit"
                        elif delta > task["seconds"] + execution["process_grace_seconds"]:
                            reason = "process_watchdog"
                        if reason:
                            break
                        sleep(p["config"]["sample_interval_s"])
                finally:
                    if child.poll() is None:
                        child.kill()
                    rc = child.wait()
        if rc or reason or not peak or evidence != stage_fingerprints(out, task["stage"]):
            rejected = folder / "rejected_result.json"
            raise ValueError(read(rejected)["error"] if rejected.exists() else "H4 worker failed or evidence changed")
        result = read(folder / "result.json")
        status = "valid" if verify_delivery(result, task, p, out) else "overbudget"
    except BaseException as exc:
        interrupted = isinstance(exc, KeyboardInterrupt)
        error = dict(type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
    record = dict(task=task, command=args, status=status, watchdog=reason, returncode=rc, error=error,
                  process_wall_s=perf_counter() - started, peak_rss_bytes=peak, frozen_evidence=evidence,
                  files=h4.inventory((path for path in folder.iterdir() if path.is_file()), folder))
    save(folder / "record.json", record)
    if interrupted:
        raise KeyboardInterrupt
    return record


def freeze_s30(out, p, tasks):
    path = out / "s30_lock.json"
    if not path.exists() and any((out / "runs").glob("E30_*")):
        raise ValueError("S30 may only be frozen before E30")
    refs = {}
    for task in tasks:
        record, result = saved_run(out, task, p)
        if record["status"] != "valid":
            raise ValueError(f"Invalid common S30 route blocks E30: {task_id(task)}")
        score = result["physical_replay"]
        refs[task["instance"]] = dict(
            waypoints=score["waypoints"], J=score["J"], Pd=score["pd_final"],
            observation_times_s=score["observation_times_s"], particle_sha256=task["particle_sha256"],
            record_sha256=digest(out / "runs" / task_id(task) / "record.json"))
    if len(refs) != 12:
        raise ValueError("H4 requires twelve shared S30 routes")
    lock = dict(status="shared_S30_locked", protocol_sha256=digest(out / "protocol.json"), references=refs)
    if path.exists():
        if read(path) != lock:
            raise ValueError("H4 shared S30 route lock changed")
    else:
        save(path, lock)
        print("Frozen 12 shared S30 routes with dual score replay", flush=True)


def run_stage(out, stage):
    with legacy.exclusive_run(out):
        p, tasks = verify_protocol(out, full=True)
        if stage == "E30":
            freeze_s30(out, p, tasks["S30"])
        bad = 0
        for index, task in enumerate(tasks[stage], start=1):
            record = launch(out, task, p)
            bad += record["status"] != "valid"
            print(f"{stage} {index}/{len(tasks[stage])} {task_id(task)} {record['status']}", flush=True)
        if stage == "S30" and not bad:
            freeze_s30(out, p, tasks["S30"])
        verify_protocol(out, full=True)
        if bad:
            raise RuntimeError(f"Preserved {bad} invalid {stage} runs; do not use them as valid scores")


def resolve_ablation(path):
    out = path.resolve()
    if out.parent != h4.ABLATION_OUT.parent or not re.fullmatch(r"local_r[1-9]\d*", out.name):
        raise ValueError("Use a separate H4 ablation output directory")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "freeze", "s30", "e30", "ablation-freeze", "abl", "_worker"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--registration-out", type=Path, default=h4.DEFAULT_OUT)
    parser.add_argument("--run-id")
    args = parser.parse_args()
    registered_out = h4.resolve_out(args.registration_out)
    is_ablation = args.command.startswith("ablation") or args.command == "abl"
    out = args.out or (h4.ABLATION_OUT if is_ablation else registered_out)
    if args.command == "_worker":
        run_worker(out.resolve(), args.run_id)
        return
    out = resolve_ablation(out) if is_ablation else h4.resolve_out(out)
    if args.command == "validate":
        validate(out)
    elif args.command.endswith("freeze"):
        freeze(out, registered_out, ablation=is_ablation)
    else:
        run_stage(out, args.command.upper())


if __name__ == "__main__":
    main()
