"""Toy and exhaustive-oracle checks for the isolated stagnation policy."""
from types import SimpleNamespace

import numpy as np
import pytest

import check_fixed
import gated_solver as gate
import stall_solver as stall
import study_protocol as study
from asar_repro import physical_accel as accel, physical_refinement as c0, physical_search as original


class Clock:
    value = 0.

    def __call__(self):
        return self.value


@pytest.fixture
def clock(monkeypatch):
    value=Clock()
    for mod in (accel,c0,original,gate,stall,check_fixed):
        monkeypatch.setattr(mod,"perf_counter",value,raising=False)
    return value


@pytest.mark.parametrize("case",original.diagnostic_cases(),ids=lambda c:c["id"])
@pytest.mark.parametrize("connectivity",(4,8))
def test_c0_unchanged_on_toys_and_matches_oracle(case,connectivity,clock):
    problem=original.problem_from_case(case)
    opts=dict(connectivity=connectivity,initial_waypoints=case["initial_waypoints"],
              max_seconds=30,completion="greedy",archive=True)
    ref=c0.solve_physical_refinement(problem,**opts)
    got=stall.solve_stall(problem,**opts)
    oracle=original.enumerate_physical(problem,connectivity=connectivity,max_seconds=30)
    assert oracle["enumeration_complete"] and got["error"] is None
    assert got["J"] == pytest.approx(oracle["J"],abs=1e-8)
    assert got["global_optimality_certified"] is False
    for key in ("J","pd_final","waypoints","survival","history","expanded","generated","peak_open","open_count"):
        assert got[key]==ref[key],key
    assert got["diagnostics"]["stagnation"]["attempts"]==[]
    replay=original.independent_replay(problem,got["waypoints"],connectivity=connectivity)
    assert got["J"]==pytest.approx(replay["J"],abs=1e-8)
    assert got["pd_final"]==pytest.approx(replay["pd_final"],abs=1e-8)
    assert np.allclose(got["survival"],replay["survival"],rtol=0,atol=1e-8)


@pytest.mark.parametrize(("terminal","old","new","elapsed","last","out"),[
    (None,3,4,5.,0.,"no_native_terminal_growing_open"),
    (None,4,4,5.,0.,None),
    (None,None,10,5.,0.,None),
    (0.,2,2,5.,3.,"stalled_after_native_terminal"),
    (3.,10,2,5.,2.,"stalled_after_native_terminal"),
    (3.,5,7,5.,3.01,None),
    (3.,5,0,5.,0.,None),
])
def test_progress_trigger_differs_only_after_native_terminal(terminal,old,new,elapsed,last,out):
    assert stall.trigger_reason(first_terminal=terminal,previous_open=old,current_open=new,
                                elapsed=elapsed,last_strict=last)==out


def test_stratified_early_middle_saves_unique_untried_live_entries():
    def entry(f,serial,vertex,tick,path):
        return (f,serial,SimpleNamespace(vertex=vertex,tick=tick),tuple(path))

    tail=entry(-100,0,4,15,[1,4])
    early=entry(2,4,6,2,[1,6])
    middle=entry(8,6,9,10,[1,9])
    duplicate=entry(10,5,6,2,[1,2,6])
    tried=entry(-5,2,5,1,[1,5])
    heap=[tail,duplicate,early,tried,middle]
    roots=stall.prefix_bins(heap,ticks=20,tried={tried[3]})
    assert roots==[early,middle]
    assert roots[0] is early and roots[1] is middle
    assert heap==[tail,duplicate,early,tried,middle]


def test_charged_side_wave_and_shadow_keep_exact_native_prefix(clock,monkeypatch):
    case=next(row for row in original.diagnostic_cases() if row["id"]=="late_drift")
    problem=original.problem_from_case(case)
    ordinary=c0.heapq

    class SlowPop:
        heappush=staticmethod(ordinary.heappush)
        heapify=staticmethod(ordinary.heapify)

        @staticmethod
        def heappop(heap):
            clock.value+=1.0
            return ordinary.heappop(heap)

    monkeypatch.setattr(c0,"heapq",SlowPop)
    monkeypatch.setattr(gate,"CHECKPOINTS",(2.,4.))
    monkeypatch.setattr(gate,"GROWTH_WINDOW",1.)
    args=dict(connectivity=8,initial_waypoints=case["initial_waypoints"],max_seconds=120,
              max_expansions=9,completion="greedy",archive=True)
    baseline=c0.solve_physical_refinement(problem,**args)
    clock.value=0.
    shadow=stall.solve_stall(problem,_allow_waves=False,**args)
    clock.value=0.
    live=stall.solve_stall(problem,**args)
    assert c0.heapq is SlowPop
    for out in (baseline,shadow,live):
        assert out["error"] is None and out["expanded"]==9
        assert out["diagnostics"]["pop_trace"]==baseline["diagnostics"]["pop_trace"]
    assert shadow["waypoints"]==baseline["waypoints"]
    assert shadow["diagnostics"]["stagnation"]["attempts"]==[]
    trace=live["diagnostics"]["stagnation"]
    assert [row["checkpoint_s"] for row in trace["checks"]]==[2.,4.]
    assert trace["attempts"] and trace["attempts"][0]["shortlist"]
    assert live["J"] <= baseline["J"]+1e-8
    score=original.independent_replay(problem,live["waypoints"],connectivity=8)
    assert live["J"]==pytest.approx(score["J"],abs=1e-8)
    assert live["pd_final"]==pytest.approx(score["pd_final"],abs=1e-8)


def test_fixed_probe_compares_completed_work_and_preserves_same_heap(clock):
    case=next(row for row in original.diagnostic_cases() if row["id"]=="late_drift")
    problem=original.problem_from_case(case)
    ref=problem.replay(case["initial_waypoints"],connectivity=8)
    plan=dict(counts={"3":1,"5":2,"16":3,"18":4},archived_snapshots=[(0.,0),(20.,10)])
    options=dict(completion="greedy",max_open=100000)
    snapshots,native=check_fixed.capture(problem,ref,options,plan)
    assert native["reference_expanded"]==5
    for seconds in (5,18):
        snap=snapshots[seconds]
        compared=check_fixed.compare_snapshot(problem,snap,snapshots[seconds-2],seconds,dict(guide_weight=1.04),5)
        assert compared["snapshot_immutable"]
        assert compared["matched_side_expansions"] <= 5
        for result in compared["equal_side_work"].values():
            assert result["work"]==compared["matched_side_expansions"]


def test_frozen_h4_order_has_144_unique_paired_tasks():
    original_plan=study.read(study.SOURCE/"protocol.json")
    tasks=study.tasks_for(original_plan["cases"])
    assert len(tasks)==144
    assert len({study.frozen.task_id(task) for task in tasks})==len(tasks)
    for j in range(0,len(tasks),4):
        pair=tasks[j:j+4]
        assert {row["method"] for row in pair}==set(study.ARMS)
        for field in ("seed","repetition","seconds","particle_sha256","manifest_sha256"):
            assert len({row[field] for row in pair})==1

def test_fixed_plan_metadata_survives_json_round_trip():
    import json

    baseline,tasks=study.h4.verify_protocol(study.SOURCE)
    registered=study.plan_diagnostics(baseline,tasks)
    assert json.loads(json.dumps(registered))==registered
