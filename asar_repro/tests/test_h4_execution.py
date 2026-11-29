"""H4 budgets, frozen method dispatch, and nested decision-rule regressions."""
from collections import Counter
from copy import deepcopy
from types import SimpleNamespace

import pytest

import gated_solver as gated
import h4_ablation as ablation
import h4_protocol as h4
import report_eight_neighbor_h4 as report
import run_eight_neighbor_h4 as runner


@pytest.fixture
def registry():
    return h4.read(h4.REGISTRY)


def cases_for(blocks):
    cases = h4.instances_for(blocks)
    return {case["id"]: {"case": case, "input_sha256": "paired particle payload", "manifest_sha256": "paired manifest"}
            for case in cases}


def test_main_and_ablation_matrices_have_independent_scopes(registry):
    select = [block for block in registry["blocks"] if block["primary"]]
    cases = cases_for(select)
    tasks = h4.instance_tasks(cases, registry)
    assert tasks == h4.instance_tasks(dict(reversed(list(cases.items()))), registry)
    assert len(tasks["S30"]) == 12 and len(tasks["E30"]) == 108
    for index in range(0, 108, 3):
        pair = tasks["E30"][index:index + 3]
        for key in ("instance", "repetition", "particle_sha256", "manifest_sha256", "seconds"):
            assert len({row[key] for row in pair}) == 1
        assert {row["method"] for row in pair} == set(h4.ARMS)
    assert all(row["seconds"] == 30 and row["connectivity"] == 4 for row in tasks["S30"])
    assert all(row["connectivity"] == 8 and row["footprint"] == "heading_square" for row in tasks["E30"])
    development = h4.instances_for(select)[:5]
    for case, seed in zip(development, h4.ABLATION_SEEDS, strict=True):
        case["seed"] = seed
    ab_cases = {case["id"]: {"case": case, "input_sha256": "old", "manifest_sha256": "old"} for case in development}
    dev = h4.ablation_tasks(ab_cases, registry)
    assert len(dev) == 75 and {x["seed"] for x in dev} == set(h4.ABLATION_SEEDS)
    assert Counter(row["method"] for row in dev) == dict.fromkeys(h4.ABLATION_ARMS, 15)
    assert not ({h4.task_id(x) for x in dev} & {h4.task_id(x) for x in tasks["E30"]})


def test_implementation_has_same_gated_identity_and_time_envelope(registry):
    config = runner.configuration(registry)
    assert runner.SOLVERS["Gated"] is gated.solve_gated
    assert runner.SOLVERS["FullGated"] is gated.solve_gated
    assert runner.SOLVERS["Lazy"] is gated.solve_original_lazy
    assert config["solver"]["max_open"] == 100000
    assert config["solver"]["objective"] == "J"
    assert config["search"]["solver_reserve_s"] == 2
    assert config["lazy_cutoff_s"] == 5.95
    assert config["execution"]["rss_watchdog_bytes"] == 2**31


@pytest.mark.parametrize(("observations", "expected"), [
    ([1, .7, .6, .5, .5], "lazy"),
    ([1, .99, .8, .8, .5], "single_global"),
])
def test_gate_only_dispatches_without_instrumenting_global(observations, expected, monkeypatch):
    called = []
    def fake(name):
        def solver(problem, **options):
            called.append((name, options))
            return dict(diagnostics={})
        return solver

    monkeypatch.setattr(ablation, "solve_physical_refinement", fake("single_global"))
    monkeypatch.setattr(ablation.gated, "solve_original_lazy", fake("lazy"))
    model = SimpleNamespace(replay=lambda _path, **_: {"survival": observations})
    result = ablation.solve_gate_only(model, connectivity=8, initial_waypoints=(0, 1), max_seconds=28, objective="J")
    assert len(called) == 1 and called[0][0] == expected
    assert called[0][1]["initial_waypoints"] == (0, 1)
    assert 0 < called[0][1]["max_seconds"] <= 28
    assert result["diagnostics"]["h4_ablation"]["rescue"] is False
    assert "gated" not in result["diagnostics"]


def test_rescue_only_uses_original_side_lane_but_forces_global(monkeypatch):
    previous = gated.entry_mode
    def intercepted(problem, **options):
        del problem
        assert options["max_seconds"] == 28
        assert gated.entry_mode([1, .4, .4, .4, .4]) == "single_global"
        return dict(diagnostics={"gated": {"mode": "single_global"}})

    monkeypatch.setattr(gated, "solve_gated", intercepted)
    result = ablation.solve_rescue_only(None, max_seconds=28)
    assert gated.entry_mode is previous
    assert result["diagnostics"]["h4_ablation"] == dict(
        mode="single_global", probability_gate=False, rescue=True)


def test_strict_route_eligibility_has_no_missing_or_overbudget_substitution():
    group = [dict(instance="mock", method="C0", repetition=rep, eligible=True, J=value, Pd=.1 * rep)
             for rep, value in enumerate((10, 9, 11))]
    assert report.representatives(group)["mock", "C0"]["Pd"] == 0
    group[0]["eligible"] = False
    assert not report.representatives(group)
    assert not report.representatives(group[:2])


def metric_rows(registry):
    cases = cases_for(registry["blocks"][:6])
    rows = []
    for task in h4.instance_tasks(cases, registry)["E30"]:
        j = {"Gated": 9.97, "Lazy": 9.999, "C0": 10}[task["method"]]
        rows.append(dict(task, eligible=True, J=j, Pd=.6, run_id=h4.task_id(task),
                         peak_rss_bytes=100, peak_open=100, algorithm_wall_s=28, algorithm_cpu_s=27))
    return rows


def compute(rows, registry, s30_valid=12):
    thresholds = registry["evaluation"]
    pairs = report.all_seed_pairs(rows, report.FORMAL_PAIRS, thresholds)
    dates = report.date_pairs(pairs, thresholds)
    return report.decision(rows, pairs, dates, thresholds, s30_valid=s30_valid)


def test_h4_requires_regional_wins_and_same_route_pd_guardrail(registry):
    rows = metric_rows(registry)
    baseline = compute(rows, registry)
    assert baseline["status"] == "h4_J_and_increment_transfer" and baseline["dual_metric_label_allowed"]

    dirty = deepcopy(rows)
    for row in dirty:
        if row["method"] == "Gated" and row["seed"] == 5401:
            row["Pd"] = .59
    risk = compute(dirty, registry)
    assert risk["status"] == "h4_J_and_increment_transfer"
    assert risk["Pd_risk_seeds"] == ["hudson_h4_d1_s5401"] and not risk["dual_metric_label_allowed"]

    dirty = deepcopy(rows)
    for row in dirty:
        if row["method"] == "Gated" and row["block_id"] in {"hudson_h4_d1", "hudson_h4_d2"}:
            row["J"] = 10
    limited = compute(dirty, registry)
    assert limited["primary_date_wins"] == 4 and limited["region_wins"]["arctic_ocean"] == 1
    assert limited["status"] == "h4_no_transfer"

    dirty = deepcopy(rows)
    for row in dirty:
        if row["method"] == "Lazy" and row["site"] == "arctic_ocean":
            row["J"] = 9.97
    no_added = compute(dirty, registry)
    assert no_added["primary_pass"] and not no_added["incremental_pass"]
    assert no_added["status"] == "h4_J_transfer_no_increment"


def test_h4_zero_baseline_and_invalid_pairs_cannot_be_labelled_a_win(registry):
    rows = metric_rows(registry)
    for row in rows:
        if row["method"] == "C0" and row["seed"] == 5601:
            row["J"] = 0
    result = compute(rows, registry)
    assert not result["primary_pass"] and not result["seed_regression_floor_pass"]
    assert compute(rows, registry, s30_valid=11)["status"] == "evaluation_invalid"
    rows[0]["eligible"] = False
    assert compute(rows, registry)["status"] == "evaluation_invalid"
