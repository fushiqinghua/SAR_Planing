"""Overall table: frozen H2/H4 archives, common PT end-to-end or historical S30.
Run from asar_repro. No forcing download, drift regeneration, or old-run writes.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import random
import statistics
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
CONFIG = ROOT / "configs/overall_comparison_20261129.json"
OUT_ROOT = ROOT / "outputs/overall_comparison_20261129"
GATED = ROOT / "outputs/p2_h3_gated_30s"
STAGES = ("pilot", "h4-main", "h2-main", "h4-warm")
VALIDATION_TESTS = ("tests/test_overall_comparison.py", "tests/test_physical_model.py",
                    "tests/test_physical_search.py", "tests/test_physical_refinement.py",
                    "tests/test_physical_lazy_prefix.py")
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
for name in THREADS:
    os.environ[name] = "1"
os.environ["ASAR_OFFLINE"] = "1"
os.environ["PROJ_NETWORK"] = "OFF"
sys.path[:0] = [str(ROOT / "src"), str(GATED)]


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def clean(value):
    """Diagnostic NaN/inf are represented as null, never as accepted scores."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [clean(v) for v in value]
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if hasattr(value, "tolist"):
        return clean(value.tolist())
    return value


def write_new(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(clean(value), ensure_ascii=False, indent=2,
                              sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    if path.exists():
        raise FileExistsError(path)
    os.replace(tmp, path)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_file(path, expected):
    check(Path(path).is_file() and sha(path) == expected, f"Frozen bytes differ or missing: {path}")


def stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def environment():
    import psutil
    return dict(python=sys.version, platform=platform.platform(), machine=platform.machine(),
                processor=platform.processor(), cpu_count=os.cpu_count(),
                memory_bytes=psutil.virtual_memory().total,
                packages={n: importlib.metadata.version(n) for n in
                          ("numpy", "scipy", "pyproj", "psutil", "opendrift")},
                threads={k: os.environ[k] for k in THREADS})


def sources(cfg, *, compare_git=False):
    paths = sorted((ROOT / "src/asar_repro").glob("*.py"))
    paths += [GATED / "gated_solver.py", Path(__file__).resolve(), CONFIG,
              *[ROOT / name for name in VALIDATION_TESTS]]
    for cohort in cfg["cohorts"].values():
        folder = ROOT / cohort["path"]
        paths += [folder / n for n in ("inputs_lock.json", "s30_lock.json", "protocol.json")]
    if compare_git:
        protected = [str((ROOT / "src/asar_repro").relative_to(REPO)),
                     str((GATED / "gated_solver.py").relative_to(REPO))]
        for cohort in cfg["cohorts"].values():
            protected.append(str((ROOT / cohort["path"]).relative_to(REPO)))
        subprocess.run(["git", "cat-file", "-e", cfg["frozen_source_commit"] + "^{commit}"],
                       cwd=REPO, check=True)
        subprocess.run(["git", "diff", "--exit-code", cfg["frozen_source_commit"],
                        "--", *protected], cwd=REPO, check=True)
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}


def validate_config(cfg):
    check(cfg["schema"] == 1 and cfg["footprint"] == "heading_square"
          and cfg["bridge_footprint"] == "axis_square"
          and cfg["role"] == "seen_archive_supplementary_overall_comparison", "Wrong study config")
    check(cfg["outer_seconds"] == 30 and cfg["delivery_reserve_s"] == 2
          and cfg["max_open"] == 100000 and cfg["repetitions"] == 3, "Budget or repetitions changed")
    import gated_solver
    check(gated_solver.settings() == cfg["gated"], "Frozen Gated settings mismatch")


def compare_scores(a, b, tol=1e-8):
    for key in ("waypoints", "connectivity", "footprint", "observation_times_s", "last_edge_partial"):
        check(a[key] == b[key], f"Replay mismatch {key}")
    for key in ("J", "pd_final", "physical_duration_s", "distance_m"):
        check(math.isfinite(float(a[key])) and math.isfinite(float(b[key]))
              and abs(a[key] - b[key]) <= tol, f"Replay mismatch {key}")
    for key in ("survival", "final_weights"):
        check(len(a[key]) == len(b[key]) and all(math.isfinite(float(x)) and math.isfinite(float(y))
              and abs(x-y) <= tol for x, y in zip(a[key], b[key], strict=True)), f"Replay mismatch {key}")


def audit(problem, path, connectivity, expected=None, tol=1e-8):
    from asar_repro.physical_search import independent_replay
    a = problem.replay(path, connectivity=connectivity)
    b = independent_replay(problem, path, connectivity=connectivity)
    compare_scores(a, b, tol)
    check(len(a["survival"]) == problem.tick_count + 1
          and abs(a["physical_duration_s"] - problem.horizon_s) <= tol
          and abs(a["distance_m"] - problem.speed_m_s * problem.horizon_s) <= tol
          and abs(sum(a["survival"][1:]) - a["J"]) <= tol
          and abs(1 - a["survival"][-1] - a["pd_final"]) <= tol
          and all(-tol <= x <= 1+tol for x in a["survival"])
          and all(x+tol >= y for x,y in zip(a["survival"],a["survival"][1:])),
          "Complete physical horizon / survival audit failed")
    if expected is not None:
        compare_scores(a, expected, tol)
    return a, b


def bridge(axis, heading, grid, discrete, path, tol=1e-8):
    """The original discrete objective must match the common physical scorer.
    Fail closed if rotated half-open boundaries differ; never switch proxy
    per method or silently drop a case.
    """
    from asar_repro.objective import score_path
    d = score_path(grid, path, **discrete)
    a = axis.replay(path, connectivity=4)
    h = heading.replay(path, connectivity=4)
    for score in (a, h):
        check(abs(score["J"]-d.J) <= tol and abs(score["pd_final"]-d.pd_final) <= tol
              and len(score["survival"]) == len(d.survival)
              and max(abs(x-y) for x,y in zip(score["survival"],d.survival,strict=True)) <= tol
              and max(abs(x-y) for x,y in zip(score["final_weights"],d.final_belief,strict=True)) <= tol,
              "Discrete/axis/heading four-neighbour bridge failed")
    return h, dict(discrete_J=d.J, discrete_Pd=d.pd_final, axis_J=a["J"],
                   axis_Pd=a["pd_final"], heading_J=h["J"], heading_Pd=h["pd_final"])


def load_case(row, cfg):
    from asar_repro.h2_inputs import load_h2_input
    folder = ROOT / cfg["cohorts"][row["cohort"]]["path"] / "inputs" / row["case"]["id"]
    check_file(folder / "manifest.json", row["manifest_sha256"])
    check_file(folder / "particles.npz", row["particle_sha256"])
    if row["cohort"] == "H4":
        check(read(folder / "manifest.json")["evidence"] == row["h4_evidence"], "H4 evidence changed")
    heading, grid, discrete, info = load_h2_input(ROOT, row["case"], folder, cfg["footprint"])
    axis, _, _, _ = load_h2_input(ROOT, row["case"], folder, cfg["bridge_footprint"])
    check(info["particle_sha256"] == row["particle_sha256"]
          and info["manifest_sha256"] == row["manifest_sha256"]
          and heading.q == cfg["q"] and heading.speed_m_s == cfg["speed_m_s"]
          and info["opendrift_runs_in_search"] == 0, "Frozen task mismatch")
    return axis, heading, grid, discrete


def gather_cases(cfg):
    from asar_repro.scenario_baselines import parallel_track
    cases = {}
    for cohort, spec in cfg["cohorts"].items():
        folder = ROOT / spec["path"]
        lock, sl, prior = (read(folder / name) for name in
                           ("inputs_lock.json", "s30_lock.json", "protocol.json"))
        check(sl["status"] == "shared_S30_locked"
              and sl["protocol_sha256"] == sha(folder / "protocol.json"), "Historical S30 lock changed")
        files = lock["archive_files"] if cohort == "H2" else lock["files"]
        for name, fingerprint in files.items():
            check_file(folder / name, fingerprint)
        if cohort == "H2":
            check(lock["status"] == "twelve_archives_verified", "H2 archive status")
            check(set(prior["instances"]) == set(sl["references"]), "H2 S30 instances")
            for name, fingerprint in sl["files"].items():
                check_file(folder / name, fingerprint)
            entries = [(case, prior["archive_hashes"][case["id"]], None) for case in lock["instances"]]
        else:
            check(lock["status"] == "twelve_historical_archives_verified", "H4 archive status")
            check(set(lock["cases"]) == set(sl["references"]), "H4 S30 instances")
            entries = [(record["case"], dict(manifest_sha256=record["manifest_sha256"],
                         particle_sha256=record["input_sha256"]), record["h4_evidence"])
                       for record in lock["cases"].values()]
        check(sorted(x[0]["seed"] for x in entries) == sorted(spec["seeds"]), "Case registry mismatch")
        check(len({x[0]["block_id"] for x in entries}) == 6, "Expected six historical dates")
        for case, hashes, evidence in entries:
            identity = case["id"]
            row = dict(cohort=cohort, case=case, **hashes)
            if evidence is not None:
                row["h4_evidence"] = evidence
            s30 = sl["references"][identity]
            if cohort == "H2":
                s30 = s30["heading_square"]
                s30_pd = s30["pd_final"]
            else:
                check(s30["particle_sha256"] == hashes["particle_sha256"], "H4 S30 fingerprint")
                historic = folder / "runs" / ("S30_" + identity + "_r0_PT_then_original_paper_greedy") / "record.json"
                check_file(historic, s30["record_sha256"])
                s30_pd = s30["Pd"]
            axis, heading, grid, discrete = load_case(row, cfg)
            pt = tuple(parallel_track(grid, **discrete))
            pt_score, _ = bridge(axis, heading, grid, discrete, pt)
            audit(heading, pt, 4, pt_score)
            s_score, _ = bridge(axis, heading, grid, discrete, s30["waypoints"])
            audit(heading, s30["waypoints"], 4, s_score)
            check(abs(s_score["J"]-s30["J"]) <= 1e-8 and abs(s_score["pd_final"]-s30_pd) <= 1e-8
                  and s_score["observation_times_s"] == s30["observation_times_s"], "S30 replay differs")
            row["PT"] = dict(waypoints=list(pt), J=pt_score["J"], Pd=pt_score["pd_final"])
            row["S30"] = dict(waypoints=s30["waypoints"], J=s_score["J"], Pd=s_score["pd_final"])
            row["K"] = heading.tick_count
            row["H"] = heading.horizon_s
            row["date"] = case["lkp_utc"][:10]
            cases[identity] = row
            print("verified", identity, flush=True)
    check(len(cases) == 24, "Expected all 24 frozen cases")
    return cases


def make_tasks(cfg, cases):
    rng = random.Random(cfg["shuffle_seed"])
    tasks = {s: [] for s in STAGES}
    for stage in STAGES:
        for instance, row in sorted(cases.items()):
            if stage == "pilot":
                if row["case"]["seed"] not in cfg["pilot_seeds"]:
                    continue
                panels, reps = ("main", "warm"), 1
            else:
                cohort, panel = stage.split("-")
                if row["cohort"].lower() != cohort:
                    continue
                panels, reps = (panel,), cfg["repetitions"]
            for panel in panels:
                arms = cfg["main_arms"] if panel == "main" else cfg["warm_arms"]
                for rep in range(reps):
                    order = list(arms)
                    rng.shuffle(order)
                    for arm in order:
                        tasks[stage].append(dict(stage=stage, panel=panel, instance=instance,
                            arm=arm, rep=rep, run_id=f"{stage}_{panel}_{instance}_r{rep}_{arm}",
                            connectivity=8 if arm in ("C0_8","FullGated_8") else 4,
                            aco_seed=cfg["aco"]["first_seed"]+rep if arm=="ACO_inspired_4" else None))
    check({s:len(t) for s,t in tasks.items()} == {
        "pilot":22, "h4-main":216, "h2-main":216, "h4-warm":180}, "Unexpected matrix")
    return tasks


def child_env():
    env = os.environ.copy()
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONPATH"] = os.pathsep.join([str(ROOT/"scripts/offline_guard"),
        str(ROOT/"scripts"),str(ROOT/"src"),str(GATED)])
    return env


def validate_local(out, fingerprints):
    folder = out/"validation"
    folder.mkdir(parents=True)
    command = [sys.executable,"-X","utf8","-m","pytest","-q",*VALIDATION_TESTS,
               "--junitxml",str(folder/"pytest.xml")]
    started = time.perf_counter()
    with (folder/"stdout.log").open("wb") as stdout,(folder/"stderr.log").open("wb") as stderr:
        code = subprocess.run(command,cwd=ROOT,env=child_env(),stdout=stdout,stderr=stderr).returncode
    record = dict(status="passed" if code==0 else "failed",returncode=code,command=command,
                  elapsed_s=time.perf_counter()-started,source_sha256=fingerprints,
                  environment=environment(),files={x.name:sha(x) for x in folder.iterdir() if x.is_file()})
    write_new(folder/"validation.json",record)
    check(code==0,"Local acceptance tests failed. Preserve validation logs; use a new local_rN after a fix.")
    return sha(folder/"validation.json")


def freeze(out):
    cfg = read(CONFIG)
    validate_config(cfg)
    if (out / "protocol.json").exists():
        protocol(out)
        print("Existing protocol verified; no overwrite")
        return
    check(not out.exists() or not any(out.iterdir()), "Output directory not empty")
    fingerprints = sources(cfg, compare_git=True)
    validation_sha = validate_local(out, fingerprints)
    cases = gather_cases(cfg)
    p = dict(config=cfg, source_sha256=fingerprints, environment=environment(),
             validation_sha256=validation_sha,
             role=cfg["role"], cases=cases, tasks=make_tasks(cfg,cases), created_utc=stamp(),
             formal_optimality_certificate=False, pilot_excluded_from_tables=True)
    check(fingerprints == sources(cfg), "Inputs/code changed during freeze")
    write_new(out/"protocol.json",p)
    print("Frozen 24 archives; 22 pilot + 612 formal tasks", flush=True)


def protocol(out, *, full=True):
    p = read(out/"protocol.json")
    cfg = read(CONFIG)
    validate_config(cfg)
    check(p["config"] == cfg and p["role"] == cfg["role"]
          and p["tasks"] == make_tasks(cfg,p["cases"])
          and p["formal_optimality_certificate"] is False, "Protocol changed")
    if full:
        check(sources(cfg) == p["source_sha256"], "Frozen sources or locks changed")
        check(environment() == p["environment"], "Execution environment changed; do not mix runs")
        check_file(out/"validation/validation.json",p["validation_sha256"])
        vr=read(out/"validation/validation.json")
        check(vr["status"]=="passed" and vr["returncode"]==0 and vr["source_sha256"]==p["source_sha256"]
              and vr["environment"]==p["environment"],"Local validation gate changed")
        for name,fingerprint in vr["files"].items():
            check_file(out/"validation"/name,fingerprint)
    return p


def aco_budgeted(grid, discrete, initial_path, *, seed, settings, deadline, max_generations=None):
    """Deadline-adapted local ACO-inspired (not the paper's original ACO).
    Preserve its four-ant directed-edge update rule. Complete ant scores only.
    max_generations is exclusively for legacy equivalence unit tests.
    """
    import numpy as np
    from itertools import pairwise
    from asar_repro.belief import sensor_probabilities
    from asar_repro.objective import score_path
    motion = discrete["motion"]
    sensor = sensor_probabilities(discrete["q"],grid.size)
    rng = np.random.default_rng(seed)
    trail = {}
    best = tuple(initial_path) if initial_path is not None else None
    cost = score_path(grid,best,**discrete).J if best is not None else math.inf
    generations = ants_completed = transitions = 0
    reason = "max_seconds"
    class Expired(Exception):
        pass
    def check_clock():
        if time.perf_counter() >= deadline:
            raise Expired
    try:
        while max_generations is None or generations < max_generations:
            leaders = []
            for _ in range(settings["ants"]):
                check_clock()
                weights = discrete["p"]
                path = [discrete["start"]]
                for step in range(1,discrete["budget"]+1):
                    check_clock()
                    prior = motion.propagate(weights,step=step)
                    mass = motion.cell_mass(prior,step)
                    u = path[-1]
                    neighbours = grid.neighbors(u)
                    odds = [(1+trail.get((u,v),0.0))*(settings["exploration_mass"]+sensor[v]*mass[v])
                            for v in neighbours]
                    cumulative = np.cumsum(odds)
                    v = neighbours[cumulative.searchsorted(rng.random()*cumulative[-1],side="right")]
                    weights = motion.sense(prior,v,sensor,step)
                    path.append(v)
                    transitions += 1
                j = score_path(grid,path,**discrete).J
                check_clock()
                path = tuple(path)
                leaders.append((j,path))
                ants_completed += 1
                if j < cost:
                    best,cost = path,j
            trail = {e:v*(1-settings["evaporation"]) for e,v in trail.items()}
            j,winner = min(leaders,key=lambda entry:entry[0])
            for edge in pairwise(winner):
                trail[edge] = trail.get(edge,0.)+discrete["budget"]/max(j,1.0)
            generations += 1
        reason = "generation_limit_test_only"
    except Expired:
        pass
    return dict(path=list(best) if best is not None else None,J=cost,
                stop_reason=reason,generations=generations,ants_completed=ants_completed,
                transitions=transitions,trail_edges=len(trail),algorithm_seed=seed,
                incumbent_source="initial_path" if best==tuple(initial_path or ()) else "search",
                formal_optimality_certificate=False)


def execute(task,row,cfg,axis,heading,grid,discrete):
    from asar_repro.scenario_baselines import parallel_track
    from asar_repro.search import search_asar
    from asar_repro.physical_refinement import solve_physical_refinement
    from gated_solver import solve_gated
    arm = task["arm"]
    connectivity = task["connectivity"]
    start,cpu_start = time.perf_counter(),time.process_time()
    deadline = start+cfg["outer_seconds"]
    # PT construction and bridge scoring are charged to every end-to-end arm.
    # The warm panel charges copying and replay of the archived S30, not its
    # historical generation; it is NOT a 30-second end-to-end result.
    reference = row["PT" if task["panel"]=="main" else "S30"]
    path = tuple(parallel_track(grid,**discrete)) if task["panel"]=="main" else tuple(reference["waypoints"])
    check(list(path)==reference["waypoints"],"Common initial route changed")
    initial,initial_bridge = bridge(axis,heading,grid,discrete,path)
    check(abs(initial["J"]-reference["J"])<=1e-8 and abs(initial["pd_final"]-reference["Pd"])<=1e-8,
          "Common reference score changed")
    initial_elapsed = time.perf_counter()-start
    check(initial_elapsed < cfg["outer_seconds"],"Initial feasible path late")
    best, raw, candidate, cand_bridge = initial,None,None,None
    source,disposition = ("PT" if task["panel"]=="main" else "S30"),"reference_only"
    returned = accepted_at = None
    remaining = deadline-time.perf_counter()-cfg["delivery_reserve_s"]
    if arm != "PT" and remaining > 0:
        if arm == "ASAR_paper":
            raw = asdict(search_asar(grid,**discrete,**cfg["asar"],initial_path=path,
                           max_open=cfg["max_open"],max_seconds=remaining))
            check(raw["path"] is not None and raw["status"] in ("completed","budget_exceeded")
                  and raw["theory_certified"] is False,"ASAR invalid return or certificate")
            candidate_path = raw["path"]
        elif arm == "ACO_inspired_4":
            raw = aco_budgeted(grid,discrete,path,seed=task["aco_seed"],settings=cfg["aco"],
                               deadline=deadline-cfg["delivery_reserve_s"])
            candidate_path = raw["path"]
        else:
            solver = solve_gated if arm=="FullGated_8" else solve_physical_refinement
            raw = solver(heading,connectivity=connectivity,initial_waypoints=path,
                         max_seconds=remaining,max_open=cfg["max_open"],**cfg["physical"])
            check(raw.get("error") is None and raw.get("status")!="failed"
                  and raw.get("global_optimality_certified") is False
                  and raw.get("epsilon_certificate") is None,"Physical solver failed or changed certificate")
            candidate_path = raw["waypoints"]
        returned = time.perf_counter()-start
        check(candidate_path is not None,"Solver returned no complete route")
        if time.perf_counter() <= deadline:
            if connectivity==4:
                candidate,cand_bridge = bridge(axis,heading,grid,discrete,candidate_path)
            else:
                candidate = heading.replay(candidate_path,connectivity=connectivity)
            check(abs(candidate["J"]-raw["J"])<=cfg["score_tolerance"],"Returned J disagrees with replay")
            if arm in ("C0_4","C0_8","FullGated_8"):
                check(abs(candidate["pd_final"]-raw["pd_final"])<=cfg["score_tolerance"]
                      and len(candidate["survival"])==len(raw["survival"])
                      and max(abs(a-b) for a,b in zip(candidate["survival"],raw["survival"],strict=True))<=1e-8,
                      "Returned physical survival disagrees")
            accepted_at = time.perf_counter()-start
            if accepted_at <= cfg["outer_seconds"]:
                if candidate["J"] < initial["J"]-cfg["objective_tolerance"]:
                    best,source,disposition = candidate,"solver","accepted_improvement"
                else:
                    disposition = "no_strict_J_improvement"
            else:
                disposition = "validation_after_deadline"
        else:
            disposition = "returned_after_deadline"
    elif arm!="PT":
        disposition = "insufficient_budget_after_initialization"
    wall, cpu = time.perf_counter()-start,time.process_time()-cpu_start
    # The initial four-neighbour reference is legal on the eight-neighbour
    # graph, but replay under that graph for consistent result identity.
    status = "valid" if wall<=cfg["outer_seconds"] else "overbudget"
    if status != "valid":
        best,source=initial,("PT" if task["panel"]=="main" else "S30")
        disposition = "outer_deadline_exceeded"
    checked,scalar = audit(heading,best["waypoints"],connectivity)
    check(abs(checked["J"]-best["J"])<=1e-8 and abs(checked["pd_final"]-best["pd_final"])<=1e-8,
          "Delivered score does not match audited score")
    check(checked["J"] <= initial["J"]+cfg["score_tolerance"],"Fallback guarantee violated")
    return dict(status=status,task=task,algorithm_wall_s=wall,algorithm_cpu_s=cpu,
                initial_elapsed_s=initial_elapsed,solver_return_elapsed_s=returned,
                candidate_validation_elapsed_s=accepted_at,
                initial_score=initial,initial_bridge=initial_bridge,candidate_bridge=cand_bridge,
                candidate_score=candidate,score=checked,independent_score=scalar,
                raw_solver=raw,delivered_source=source,disposition=disposition,
                formal_optimality_certificate=False)


def worker(out,run_id,attempt):
    p=protocol(out)
    task, = (t for ts in p["tasks"].values() for t in ts if t["run_id"]==run_id)
    row=p["cases"][task["instance"]]
    try:
        t0=time.perf_counter()
        inputs=load_case(row,p["config"])
        loaded=time.perf_counter()-t0
        t1=time.perf_counter()
        result=execute(task,row,p["config"],*inputs)
        audit_s=max(0.0,time.perf_counter()-t1-result["algorithm_wall_s"])
        result.update(input_load_s=loaded,audit_and_packaging_s=audit_s,protocol_sha256=sha(out/"protocol.json"),
                      particle_sha256=row["particle_sha256"],manifest_sha256=row["manifest_sha256"])
        write_new(attempt/"result.json",result)
    except BaseException as exc:
        write_new(attempt/"error.json",dict(error=str(exc),type=type(exc).__name__,traceback=traceback.format_exc()))
        raise


def task_record(out,task,p):
    folder=out/"runs"/task["run_id"]
    if not (folder/"record.json").exists():
        return None,None
    record=read(folder/"record.json")
    check(record["task"]==task and record["protocol_sha256"]==sha(out/"protocol.json"),"Record identity differs")
    result=None
    if record["result_file"] is not None:
        path=folder/record["result_file"]
        check_file(path,record["result_sha256"])
        result=read(path)
        row=p["cases"][task["instance"]]
        check(result["task"]==task and result["protocol_sha256"]==record["protocol_sha256"]
              and result["particle_sha256"]==row["particle_sha256"]
              and result["manifest_sha256"]==row["manifest_sha256"],"Result identity differs")
        if record["status"]=="valid":
            check(result["status"]=="valid" and result["algorithm_wall_s"]<=p["config"]["outer_seconds"]
                  and result["formal_optimality_certificate"] is False,"Invalid accepted result")
            compare_scores(result["score"],result["independent_score"])
    check(record["status"]!="valid" or result is not None,"Valid record missing result")
    return record,result


def launch(out,task,p):
    import psutil
    folder=out/"runs"/task["run_id"]
    prior,result=task_record(out,task,p)
    if prior is not None:
        return prior
    folder.mkdir(parents=True,exist_ok=True)
    attempt=folder/("attempt_"+stamp())
    attempt.mkdir()
    write_new(attempt/"task.json",task)
    env=child_env()
    command=[sys.executable,str(Path(__file__).resolve()),"_worker","--out",str(out),
             "--run-id",task["run_id"],"--attempt",str(attempt)]
    peak,watchdog=0,None
    started=time.perf_counter()
    with (attempt/"stdout.log").open("wb") as stdout,(attempt/"stderr.log").open("wb") as stderr:
        proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=stdout,stderr=stderr)
        try:
            while proc.poll() is None:
                try:
                    peak=max(peak,psutil.Process(proc.pid).memory_info().rss)
                except psutil.NoSuchProcess:
                    pass
                if peak>p["config"]["rss_limit_bytes"]:
                    watchdog="rss_limit"; proc.kill(); break
                if time.perf_counter()-started>p["config"]["outer_seconds"]+p["config"]["process_grace_s"]:
                    watchdog="process_grace_exceeded"; proc.kill(); break
                time.sleep(p["config"]["sample_interval_s"])
            code=proc.wait()
        except KeyboardInterrupt:
            proc.kill()
            proc.wait()
            write_new(attempt/"interrupted.json",{"reason":"KeyboardInterrupt","peak_rss_bytes":peak})
            raise
    elapsed=time.perf_counter()-started
    path=attempt/"result.json"
    result=read(path) if path.exists() else None
    status="watchdog" if watchdog else "error" if code or result is None else result["status"]
    record=dict(task=task,status=status,protocol_sha256=sha(out/"protocol.json"),
                attempt=attempt.name,returncode=code,watchdog=watchdog,
                peak_rss_bytes=peak,process_wall_s=elapsed,
                result_file=path.relative_to(folder).as_posix() if path.exists() else None,
                result_sha256=sha(path) if path.exists() else None)
    write_new(folder/"record.json",record)
    task_record(out,task,p)
    return record


def stage_complete(out,stage,p):
    return all((task_record(out,t,p)[0] or {}).get("status")=="valid" for t in p["tasks"][stage])


def run_stage(out,stage):
    p=protocol(out)
    check(stage in STAGES,"Unknown stage")
    for earlier in STAGES[:STAGES.index(stage)]:
        check(stage_complete(out,earlier,p),f"Complete {earlier} first")
    lock=out/"RUNNING"
    with lock.open("x") as f:
        f.write(str(os.getpid())+"\n")
    try:
        for i,t in enumerate(p["tasks"][stage],1):
            record=launch(out,t,p)
            print(f"{stage} {i}/{len(p['tasks'][stage])} {t['run_id']} {record['status']}",flush=True)
            if record["status"]!="valid":
                raise RuntimeError("Invalid task preserved; inspect attempt logs. No silent retry/overwrite.")
    finally:
        lock.unlink()


def status(out):
    from collections import Counter
    p=protocol(out)
    for stage,ts in p["tasks"].items():
        counts=Counter((task_record(out,t,p)[0] or {}).get("status","pending") for t in ts)
        print(stage,dict(counts),"/",len(ts))


def median(values):
    return statistics.median(values)


def rows_csv(path,rows,fields=None):
    fields=fields or sorted({k for r in rows for k in r})
    with path.open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def report(out):
    p=protocol(out)
    report_dir=out/"reports"/stamp()
    report_dir.mkdir(parents=True)
    all_rows=[]
    stage_counts={}
    references=[]
    for name,row in sorted(p["cases"].items()):
        references.append(dict(instance=name,cohort=row["cohort"],site=row["case"]["base_scene"],
            date=row["date"],seed=row["case"]["seed"],K=row["K"],H=row["H"],
            PT_J=row["PT"]["J"],PT_Pd=row["PT"]["Pd"],S30_J=row["S30"]["J"],S30_Pd=row["S30"]["Pd"]))
    for stage,ts in p["tasks"].items():
        valid=0
        for t in ts:
            rec,res=task_record(out,t,p)
            case=p["cases"][t["instance"]]
            row=dict(**t,cohort=case["cohort"],site=case["case"]["base_scene"],
                     date=case["date"],seed=case["case"]["seed"],K=case["K"],H=case["H"],
                     status=rec["status"] if rec else "pending")
            if rec:
                row.update(peak_RSS_MiB=rec["peak_rss_bytes"]/2**20,process_wall_s=rec["process_wall_s"],
                           watchdog=rec["watchdog"],result_file=rec["result_file"])
            if res:
                raw=res["raw_solver"] or {}
                score=res["score"]
                gate=raw.get("diagnostics",{}).get("gated",{})
                row.update(J=score["J"],Pd=score["pd_final"],normalized_J=score["J"]/case["K"],
                    algorithm_wall_s=res["algorithm_wall_s"],algorithm_cpu_s=res["algorithm_cpu_s"],
                    initial_J=res["initial_score"]["J"],initial_Pd=res["initial_score"]["pd_final"],
                    source=res["delivered_source"],disposition=res["disposition"],
                    physical_duration_s=score["physical_duration_s"],distance_m=score["distance_m"],
                    diagonal_distance_fraction=score["diagonal_distance_fraction"],
                    observation_count=score["observation_count"],
                    input_load_s=res["input_load_s"],audit_and_packaging_s=res["audit_and_packaging_s"],
                    initial_elapsed_s=res["initial_elapsed_s"],
                    candidate_validation_elapsed_s=res["candidate_validation_elapsed_s"],
                    first_search_terminal_inner_s=raw.get("diagnostics",{}).get("first_search_terminal_generated_s"),
                    best_candidate_inner_s=raw.get("best_elapsed_s"),
                    gate_selected_source=gate.get("selected_source"),
                    peak_open=raw.get("peak_open"),expanded=raw.get("expanded"),
                    generated=raw.get("generated"),stop_reason=raw.get("stop_reason"),
                    aco_ants=raw.get("ants_completed"),aco_generations=raw.get("generations"),
                    gate_mode=gate.get("mode"),gate_waves=len(gate.get("attempts",[])),
                    first_positive_tick=next((i for i,x in enumerate(score["survival"]) if 1-x>1e-8),None),
                    route_fallback=res["delivered_source"] in ("PT","S30"))
            valid+=row["status"]=="valid"
            all_rows.append(row)
        stage_counts[stage]=dict(valid=valid,planned=len(ts),complete=valid==len(ts))
    rows_csv(report_dir/"runs.csv",all_rows)
    rows_csv(report_dir/"references.csv",references)
    # No final comparison for incomplete/invalid cohort; pilot excluded.
    reps=[]
    for stage in STAGES[1:]:
        if not stage_counts[stage]["complete"]:
            continue
        grouped={}
        for r in all_rows:
            if r["stage"]==stage and r["status"]=="valid":
                grouped.setdefault((r["instance"],r["arm"]),[]).append(r)
        for rr in grouped.values():
            check(len(rr)==p["config"]["repetitions"],"Incomplete replicate set")
            q=sorted(rr,key=lambda r:(r["J"],r["rep"]))[len(rr)//2]
            reps.append(dict(**q,median_wall_s=median([r["algorithm_wall_s"] for r in rr]),
                median_RSS_MiB=median([r["peak_RSS_MiB"] for r in rr]),
                J_min=min(r["J"] for r in rr),J_max=max(r["J"] for r in rr),
                improvement_runs=sum(r["J"]<r["initial_J"]-1e-10 for r in rr)))
    pairs=[]
    index={(r["stage"],r["instance"],r["arm"]):r for r in reps}
    for r in reps:
        for ref in ("ASAR_paper","C0_4","C0_8"):
            if r["arm"]==ref:
                continue
            b=index[(r["stage"],r["instance"],ref)]
            pairs.append(dict(stage=r["stage"],panel=r["panel"],cohort=r["cohort"],site=r["site"],
                date=r["date"],seed=r["seed"],instance=r["instance"],arm=r["arm"],baseline=ref,
                arm_run=r["run_id"],baseline_run=b["run_id"],J=r["J"],baseline_J=b["J"],
                Pd=r["Pd"],baseline_Pd=b["Pd"],delta_J=b["J"]-r["J"],
                gamma=(b["J"]-r["J"])/b["J"] if b["J"]>0 else None,
                delta_Pd_pp=100*(r["Pd"]-b["Pd"])))
    date_rows=[]
    groups={}
    for r in pairs:
        groups.setdefault((r["stage"],r["site"],r["date"],r["arm"],r["baseline"]),[]).append(r)
    for key,rr in sorted(groups.items()):
        check(len(rr)==2,"Expected two seeds per date")
        vals=[r["gamma"] for r in rr]
        date_rows.append(dict(stage=key[0],site=key[1],date=key[2],arm=key[3],baseline=key[4],
            gamma=median(vals) if all(v is not None for v in vals) else None,
            min_seed_delta_Pd_pp=min(r["delta_Pd_pp"] for r in rr)))
    tables=[]
    scopes=[(s,[r for r in reps if r["stage"]==s]) for s in STAGES[1:] if stage_counts[s]["complete"]]
    if stage_counts["h4-main"]["complete"] and stage_counts["h2-main"]["complete"]:
        scopes.append(("combined-main",[r for r in reps if r["panel"]=="main"]))
    for scope,rr in scopes:
        for site in ["lake_ontario","arctic_ocean","all"]:
            for arm in sorted({r["arm"] for r in rr}):
                aa=[r for r in rr if r["arm"]==arm and (site=="all" or r["site"]==site)]
                dg={}
                for r in aa:
                    dg.setdefault((r["stage"],r["date"]),[]).append(r)
                by_date=list(dg.values())
                row=dict(scope=scope,site=site,arm=arm,dates=len(by_date),seeds=len(aa),
                    J_median=None if site=="all" else median([median([r["J"] for r in d]) for d in by_date]),
                    J_over_K_median=median([median([r["normalized_J"] for r in d]) for d in by_date]),
                    Pd_percent_median=100*median([median([r["Pd"] for r in d]) for d in by_date]),
                    seed_median_wall_s=median([r["median_wall_s"] for r in aa]),
                    seed_median_RSS_MiB=median([r["median_RSS_MiB"] for r in aa]),
                    improvement_runs=sum(r["improvement_runs"] for r in aa),
                    repetitions_total=len(aa)*p["config"]["repetitions"])
                for ref in ("ASAR_paper","C0_8"):
                    dd=[r for r in date_rows if r["arm"]==arm and r["baseline"]==ref
                        and (r["stage"]==scope or (scope=="combined-main" and r["stage"] in ("h2-main","h4-main")))
                        and (site=="all" or r["site"]==site)]
                    gg=[r["gamma"] for r in dd if r["gamma"] is not None]
                    row[f"median_gain_vs_{ref}_percent"]=100*median(gg) if gg else (0 if arm==ref else None)
                    row[f"dates_ge_0_1pct_vs_{ref}"]=sum(g>=p["config"]["report_gain_threshold"] for g in gg) if gg else (0 if arm==ref else None)
                    row[f"defined_dates_vs_{ref}"]=len(gg) if arm!=ref else len(by_date)
                tables.append(row)
    rows_csv(report_dir/"seed_representatives.csv",reps,fields=None if reps else ["stage","instance","arm","status"])
    rows_csv(report_dir/"paired_seed.csv",pairs,fields=None if pairs else ["stage","instance","arm","baseline"])
    rows_csv(report_dir/"date_pairs.csv",date_rows,fields=None if date_rows else ["stage","date","arm","baseline"])
    rows_csv(report_dir/"overall_table.csv",tables,fields=None if tables else ["scope","site","arm","status"])
    write_new(report_dir/"summary.json",dict(role=p["role"],protocol_sha256=sha(out/"protocol.json"),
        stage_counts=stage_counts,complete=all(stage_counts[s]["complete"] for s in STAGES),
        formal_scopes=[s for s,_ in scopes],table_rows=tables,
        note="Seen historical archives; date-level descriptive comparison, no new transfer claim. Pilot excluded."))
    # Human-readable table; raw CSV remains authoritative.
    lines=["# Overall-comparison report","",
           "Seen archive supplementary comparison. MAIN and WARM are separate; pilot excluded.","",
           "| Stage | Valid / planned | Complete |","|---|---:|---|"]
    for stage,counts in stage_counts.items():
        lines.append(f"| {stage} | {counts['valid']}/{counts['planned']} | {counts['complete']} |")
    def fmt(v,n=4):
        return "—" if v is None else f"{v:.{n}f}"
    for scope,_ in scopes:
        for site in ("lake_ontario","arctic_ocean","all"):
            lines.extend(["",f"## {scope} / {site}","",
                "| Method | Dates | J median | J/K median | Pd % median | Gain vs ASAR % | Gain vs C0-8 % | Wall s | RSS MiB |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
            for row in tables:
                if row["scope"]!=scope or row["site"]!=site:
                    continue
                cells=[row["arm"],str(row["dates"]),fmt(row["J_median"]),fmt(row["J_over_K_median"]),
                    fmt(row["Pd_percent_median"]),fmt(row["median_gain_vs_ASAR_paper_percent"]),
                    fmt(row["median_gain_vs_C0_8_percent"]),fmt(row["seed_median_wall_s"],3),
                    fmt(row["seed_median_RSS_MiB"],2)]
                lines.append("| "+" | ".join(cells)+" |")
    if not scopes:
        lines.extend(["","No complete formal cohort yet; no performance ranking generated."])
    (report_dir/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("Report:",report_dir,flush=True)


def audit_results(out):
    p=protocol(out)
    cached={}
    n=0
    for stage,ts in p["tasks"].items():
        for t in ts:
            rec,res=task_record(out,t,p)
            if not rec or rec["status"]!="valid":
                continue
            if t["instance"] not in cached:
                cached[t["instance"]]=load_case(p["cases"][t["instance"]],p["config"])
            axis,heading,grid,discrete=cached[t["instance"]]
            audit(heading,res["score"]["waypoints"],t["connectivity"],res["score"])
            if t["connectivity"]==4:
                bridge(axis,heading,grid,discrete,res["score"]["waypoints"])
            n+=1
    write_new(out/"audits"/(stamp()+".json"),dict(verified=n,protocol_sha256=sha(out/"protocol.json")))
    print("Fresh dual replays:",n)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command",choices=("plan","freeze","run","status","report","audit","_worker"))
    ap.add_argument("--out",type=Path,default=OUT_ROOT/"local_r1")
    ap.add_argument("--stage",choices=STAGES)
    ap.add_argument("--run-id")
    ap.add_argument("--attempt",type=Path)
    args=ap.parse_args()
    out=args.out.resolve()
    check(OUT_ROOT.resolve() in out.parents,"Output must be a new child under overall_comparison_20261129")
    if args.command=="plan":
        c=read(CONFIG)
        print(json.dumps(dict(role=c["role"],stages={"pilot":22,"h4-main":216,"h2-main":216,"h4-warm":180},
            main_search_runs=360,warm_search_runs=180,formal_PT_runs=72,outer_seconds=30,
            main_arms=c["main_arms"],warm_arms=c["warm_arms"]),indent=2))
    elif args.command=="freeze":
        freeze(out)
    elif args.command=="run":
        check(args.stage is not None,"Specify --stage")
        run_stage(out,args.stage)
    elif args.command=="status":
        status(out)
    elif args.command=="report":
        report(out)
    elif args.command=="audit":
        audit_results(out)
    else:
        check(args.attempt is not None and args.run_id,"Worker arguments required")
        worker(out,args.run_id,args.attempt.resolve())


if __name__ == "__main__":
    main()
