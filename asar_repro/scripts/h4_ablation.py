"""The two registered H4 development controls around the original search methods."""
from time import perf_counter
from unittest.mock import patch

import gated_solver as gated
from asar_repro.physical_refinement import solve_physical_refinement


def solve_gate_only(problem, *, connectivity, initial_waypoints, max_seconds, **options):
    started = perf_counter()
    route = tuple(initial_waypoints)
    survival = problem.replay(route, connectivity=connectivity)["survival"]
    mode = gated.entry_mode(survival)
    solver = gated.solve_original_lazy if mode == "lazy" else solve_physical_refinement
    result = solver(problem, connectivity=connectivity, initial_waypoints=route,
                    max_seconds=max(0.0, max_seconds - (perf_counter() - started)), **options)
    result["diagnostics"]["h4_ablation"] = dict(
        mode=mode, ratio=gated.coverage_ratio(survival), probability_gate=True, rescue=False)
    return result


def solve_rescue_only(problem, **options):
    with patch.object(gated, "entry_mode", return_value="single_global"):
        result = gated.solve_gated(problem, **options)
    result["diagnostics"]["h4_ablation"] = dict(mode="single_global", probability_gate=False, rescue=True)
    return result
