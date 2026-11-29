"""H4 preregistration toy tests; no acquisition or route search."""
from datetime import datetime, timezone
import json
from pathlib import Path

import pytest
import h4_registration as h4


def test_h4_registered_matrix_and_independence():
    r=h4.read(h4.REGISTRY)
    primary=[b for b in r["blocks"] if b["primary"]]
    fallback=[b for b in r["blocks"] if not b["primary"]]
    assert len(primary)==6 and len(fallback)==4
    assert len({b["date"] for b in primary})==6
    assert all(b["date"] not in set(r["history"]["h2_selected"]+r["history"]["h3_selected"])
               for b in r["blocks"])
    assert len({seed for b in r["blocks"] for seed in b["seeds"]})==20
    assert r["stages"]["S30"]["tasks"]==12
    assert r["stages"]["E30"]["tasks"]==108
    assert r["budget"]["total_solver_seconds"]==3600


def test_utc_clock_conditions_from_new_registered_dates():
    r=h4.read(h4.REGISTRY)
    for b in r["blocks"]:
        assert tuple(b[k] for k in ("lkp_utc","cst_utc","end_utc"))==h4.expected_clock(b)
        assert b["end_utc"]>b["cst_utc"]>b["lkp_utc"]


def test_gated_settings_are_bound_to_original_source():
    r=h4.read(h4.REGISTRY)
    m=r["gated_policy"]
    constants=h4.read_gated_constants(h4.ROOT/"outputs/p2_h3_gated_30s/gated_solver.py")
    assert constants["EARLY_RATIO"]==m["early_ratio"]==.5
    assert tuple(m["checkpoints_s"])==constants["CHECKPOINTS"]==(5.0,18.0)
    assert constants["BEAM_WIDTH"]==m["beam_width"]==32
    assert len(r["protected_git_blobs"])>=6


def test_h4_output_rejects_wrong_directory(tmp_path):
    with pytest.raises(ValueError):
        h4.resolve_out(tmp_path/"local_r1")
    with pytest.raises(ValueError):
        h4.resolve_out(h4.OUT_ROOT/"local_r0")
    with pytest.raises(ValueError):
        h4.resolve_out(h4.OUT_ROOT/"local_rabc")


def test_h4_plan_does_not_present_results_as_completed():
    p=h4.show_plan()
    assert p["status"]=="prepared_not_run"
    assert p["budget"]["E30"]==108
    assert "blocked_until" in p
