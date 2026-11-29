"""Local acceptance tests for the overall-table additions, no historical reruns."""
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import run_overall_comparison as run
from asar_repro.grid import GridGraph
from asar_repro.motion import MatrixMotion
from asar_repro.scenario_baselines import aco_inspired,parallel_track
from asar_repro.objective import score_path


def test_registered_matrix():
    c=run.read(run.CONFIG)
    cases={}
    for cohort,spec in c["cohorts"].items():
        for seed in spec["seeds"]:
            cases[f"{cohort}_{seed}"]={"cohort":cohort,"case":{"seed":seed}}
    tasks=run.make_tasks(c,cases)
    assert {k:len(v) for k,v in tasks.items()}=={"pilot":22,"h4-main":216,"h2-main":216,"h4-warm":180}
    ids=[t["run_id"] for ts in tasks.values() for t in ts]
    assert len(ids)==len(set(ids))
    assert tasks==run.make_tasks(c,cases)
    for stage,ts in tasks.items():
        for t in ts:
            assert t["connectivity"]==(8 if t["arm"] in ("C0_8","FullGated_8") else 4)
            if t["arm"]=="ACO_inspired_4":
                assert t["aco_seed"]==7000+t["rep"]
            if t["panel"]=="warm":
                assert t["arm"]!="PT"


def toy():
    grid=GridGraph(3,3)
    args=dict(start=4,budget=4,p=np.array([.02,.03,.05,.1,.35,.1,.1,.2,.05]),
              q=.78,motion=MatrixMotion.identity(grid.size))
    return grid,args


def test_aco_fixed_generation_equivalence():
    grid,args=toy()
    settings=dict(ants=4,generations=3,evaporation=.3,exploration_mass=.01)
    for seed in (7000,7001,7002):
        old=aco_inspired(grid,args,settings,seed)
        new=run.aco_budgeted(grid,args,None,seed=seed,settings=settings,deadline=float("inf"),max_generations=3)
        assert tuple(new["path"])==old
        assert new["J"]==pytest.approx(score_path(grid,old,**args).J)
        assert new["ants_completed"]==12
        assert new["generations"]==3


def test_aco_deadline_keeps_reference():
    grid,args=toy()
    path=parallel_track(grid,**args)
    settings=dict(ants=4,evaporation=.3,exploration_mass=.01)
    new=run.aco_budgeted(grid,args,path,seed=7000,settings=settings,deadline=perf_counter()-1)
    assert tuple(new["path"])==path
    assert new["J"]==pytest.approx(score_path(grid,path,**args).J)
    assert new["ants_completed"]==0


def test_fullgated_frozen_settings():
    run.validate_config(run.read(run.CONFIG))


def test_file_hash_and_no_overwrite(tmp_path):
    p=tmp_path/"check.json"
    run.write_new(p,{"x":1})
    h=run.sha(p)
    run.check_file(p,h)
    with pytest.raises(FileExistsError):
        run.write_new(p,{"x":2})
    with pytest.raises(ValueError):
        run.check_file(p,"bad")
