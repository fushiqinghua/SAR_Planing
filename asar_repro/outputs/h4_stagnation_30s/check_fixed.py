"""Match native expansions and compare selectors on the identical live heap."""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import replace
from hashlib import sha256
import struct
import sys
from time import perf_counter
from unittest.mock import patch

import gated_solver as gate
from asar_repro import physical_refinement as c0
from asar_repro.physical_search import OBJECTIVE_ATOL
import stall_solver as stall
import study_protocol as study


def heap_sha(entries):
    digest = sha256()
    for f, serial, state, path in entries:
        digest.update(struct.pack("<dqqqddq", f, serial, state.vertex, state.tick, state.time_s, state.J, len(path)))
        digest.update(struct.pack(f"<{len(path)}q", *path))
        digest.update(state.weights.tobytes())
    return digest.hexdigest()


def time_mapper(plan):
    times = {n:t for t,n in plan["archived_snapshots"]}
    times.update({n:float(t) for t,n in plan["counts"].items()})
    counts = sorted(times)

    def at(work):
        i = bisect_right(counts, work)
        if i == 0:
            return times[counts[0]]
        if i == len(counts):
            return times[counts[-1]]
        start, end = counts[i-1], counts[i]
        return times[start] + (work-start)*(times[end]-times[start])/(end-start)

    return at


def capture(problem, reference, options, plan):
    markers = {work: int(seconds) for seconds, work in plan["counts"].items()}
    limit = max(markers) + 1
    at = time_mapper(plan)
    params = dict(connectivity=8, initial_waypoints=reference["waypoints"],
                  max_seconds=120, max_expansions=limit, **options)
    native = c0.solve_physical_refinement(problem, **params)
    frontier = {}
    heap_api = c0.heapq
    best = reference["J"]
    last_strict = 0.
    first_terminal = None
    max_tick = 0

    class Collector:
        heappush = staticmethod(heap_api.heappush)
        heapify = staticmethod(heap_api.heapify)

        @staticmethod
        def heappop(heap):
            nonlocal best, last_strict, first_terminal, max_tick
            frame = sys._getframe(2).f_locals
            work = frame["stats"]["expanded"]
            if frame["best"]["J"] < best - OBJECTIVE_ATOL:
                best = frame["best"]["J"]
                last_strict = at(work)
            if first_terminal is None and frame["first"]["first_search_terminal_generated_s"] is not None:
                first_terminal = at(work)
            time = markers.get(work)
            if time is not None and time not in frontier:
                record = dict(work=work, count=len(heap), last_strict=last_strict,
                              first_terminal=first_terminal, J=best, max_tick=max_tick)
                if time in (5,18):
                    record.update(entries=tuple(heap), sha=heap_sha(heap))
                frontier[time] = record
            item = heap_api.heappop(heap)
            max_tick = max(max_tick, item[2].tick)
            return item

    with patch.object(c0, "heapq", Collector):
        observed = c0.solve_physical_refinement(problem, **params)
    if set(frontier) != {3,5,16,18}:
        raise ValueError("Required native work checkpoint did not occur")
    for result in (native,observed):
        if result["error"] or result["stop_reason"] != "max_expansions" or result["expanded"] != limit:
            raise ValueError("Native prefix did not reach the exact work bound")
    for key in ("expanded", "generated", "open_count", "peak_open", "J", "pd_final", "waypoints"):
        if native[key] != observed[key]:
            raise ValueError(f"Fixed C0 observation changed {key}")
    native_trace = native["diagnostics"]["pop_trace"]
    if native_trace != observed["diagnostics"]["pop_trace"]:
        raise ValueError("Fixed C0 observation changed a native prefix priority, path or state")
    return frontier, dict(
        reference_expanded=limit, popped=len(native_trace), peak_open=native["peak_open"],
        pop_trace_sha256=study.object_digest(native_trace), matched_uninstrumented=True,
    )


def side_probe(problem, roots, incumbent, config, cap):
    if not roots or not cap:
        return dict(work=0, cap=cap, stop="no_work", result=None)
    cached = c0.CachedPhysicalProblem(problem)
    warm = [(f,n,replace(state,_owner=id(cached)),path) for f,n,state,path in roots]
    start = perf_counter()
    deadline = start + 120.
    guide = c0._CoarseCellGuide(cached, c0._Budget(start,120.))
    visits = 0
    capped = False
    neighbors = type(cached).neighbors

    def counted(self, vertex, connectivity=4):
        nonlocal visits, capped
        # Edge validation and independent route replay also call neighbors.
        if sys._getframe(1).f_code is gate.bounded_completion.__code__:
            if visits == cap:
                capped = True
                raise gate._SideExpired
            visits += 1
        return neighbors(self,vertex,connectivity=connectivity)

    with patch.object(type(cached), "neighbors", counted):
        candidate, ledger = gate.bounded_completion(
            cached,guide,warm,connectivity=8,guide_weight=config["guide_weight"],width=gate.BEAM_WIDTH,
            deadline=deadline,incumbent_j=incumbent,
        )
    if ((not capped and ledger["reason"]=="wave_deadline")
            or ledger["expanded"] != visits+int(capped)):
        raise ValueError("Same-snapshot probe reached the wall safety limit or changed side counting")
    elapsed = perf_counter()-start
    ancestry = study.h4.audit_continuation(problem,dict(
        attempts=[dict(checkpoint_s=0,winning_root=ledger["winning_root"],shortlist=stall.describe_roots(roots))],
        side_improvements=[],selected_source="main",
    ),{})
    replay = None
    if candidate is not None:
        original, scalar = study.h4.h3.dual_replay(problem,candidate["waypoints"],8)
        study.h4.compare_scores(original,candidate)
        if original["J"] >= incumbent-OBJECTIVE_ATOL:
            raise ValueError("Fixed side false improvement")
        replay = dict(waypoints=original["waypoints"],J=original["J"],Pd=original["pd_final"],
                      survival=original["survival"],independent_Pd=scalar["pd_final"])
    return dict(work=visits, cap=cap, stop="fixed_side_expansions" if capped else ledger["reason"],
                wall_s=elapsed, terminal_candidates=ledger["terminal_candidates"], replays=ledger["replays"],
                shortlist=stall.describe_roots(roots), ancestors=ancestry[0]["roots"],
                winning_root=ledger["winning_root"], result=replay)


def compare_snapshot(problem, snap, previous, seconds, original_solver, cap):
    entries = snap["entries"]
    reason = stall.trigger_reason(
        first_terminal=snap["first_terminal"], previous_open=previous["count"], current_open=snap["count"],
        elapsed=seconds,last_strict=snap["last_strict"])
    classic = gate.rescue_eligible(first_terminal=snap["first_terminal"],previous_open=previous["count"],
                                   current_open=snap["count"])
    roots = dict(native_max_tick=gate.select_prefixes(entries,max_tick=snap["max_tick"]),
                 early_middle=stall.prefix_bins(entries,ticks=problem.tick_count,tried=set()))
    # Probes are forced for causal comparison of selectors; eligibility is logged independently.
    # First determine the shorter finite work budget if one lane exhausts early.
    probes = {key:side_probe(problem,items,snap["J"],original_solver,cap) for key,items in roots.items()}
    common = min(row["work"] for row in probes.values())
    matched = {
        key: (row if row["work"] == common else side_probe(problem,roots[key],snap["J"],original_solver,common))
        for key,row in probes.items()
    }
    if any(row["work"] != common for row in matched.values()) or heap_sha(entries) != snap["sha"]:
        raise ValueError("The identical frozen frontier or side expansion count changed")
    return dict(
        checkpoint_s=seconds, previous_open=previous["count"], previous_expanded=previous["work"],
        native_snapshot={key:val for key,val in snap.items() if key!="entries"},
        eligibility=dict(C0=False,RescueOnly=classic,Stall=reason),
        configured_sampler=("native_max_tick" if classic else "early_middle" if reason else None),
        side_probe_comparator="forced independent selectors; no candidate flows into native OPEN",
        matched_side_expansions=common, equal_side_work=matched, capped_side_probes=probes,
        snapshot_immutable=True,
    )


def run(out):
    protocol, _, original = study.lock(out,full=True)
    if (out/"fixed_work.json").exists() or (out/"runs").exists():
        raise ValueError("Preserve already recorded fixed work")
    directory=out/"fixed"
    directory.mkdir(parents=True,exist_ok=False)
    baseline = study.read(study.SOURCE/"s30_lock.json")["references"]
    saved = {}
    for seed in study.DIAGNOSTIC_SEEDS:
        record, = [r for r in original["cases"].values() if r["case"]["seed"]==seed]
        case = record["case"]
        problem,_,_,info = study.h4.load_h4_input(study.SOURCE,record,"heading_square")
        reference=baseline[case["id"]]
        if reference["particle_sha256"] != info["particle_sha256"]:
            raise ValueError("Fixed work used another particle capture")
        snapshots,native = capture(problem,reference,protocol["config"]["solver"],protocol["diagnostics"][str(seed)])
        checks=[compare_snapshot(problem,snapshots[t],snapshots[t-2],t,protocol["config"]["solver"],
                                 protocol["matched_side_cap"]) for t in (5,18)]
        path=directory/f"s{seed}.json"
        study.save(path,dict(seed=seed, particle_sha256=info["particle_sha256"], s30_route_sha256=study.object_digest(reference["waypoints"]),
                             native=native, checkpoints=checks,
                             logical_time="linear interpolation of archived C0 r0 expanded work at 3/5/16/18 s"))
        saved[path.relative_to(out).as_posix()]=study.digest(path)
        for check in checks:
            wins={k:row["result"]["J"] if row["result"] else None for k,row in check["equal_side_work"].items()}
            print(f"{seed} logical {check['checkpoint_s']}s: OPEN {check['native_snapshot']['count']}, "
                  f"eligibility {check['eligibility']}, matched sides {check['matched_side_expansions']}, J {wins}",flush=True)
    study.save(out/"fixed_work.json",dict(status="passed",seeds=list(study.DIAGNOSTIC_SEEDS),files=saved,
                                          protocol_sha256=study.digest(out/"protocol.json")))
    print("Six common native snapshots / twelve checkpoints verified.",flush=True)
