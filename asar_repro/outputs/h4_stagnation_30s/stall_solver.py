"""Serial single-heap C0 with charged, progress-triggered bounded completion."""
from __future__ import annotations

from itertools import islice, zip_longest
import heapq
import sys
from time import perf_counter
from unittest.mock import patch

import gated_solver as original
from asar_repro import physical_refinement as c0
from asar_repro.physical_search import OBJECTIVE_ATOL, _history_entry

STALL_SECONDS = 2.0
ROOT_LIMIT = (2 * original.BAND_RADIUS + 1) * original.ROOTS_PER_TICK


def settings():
    return dict(
        checkpoints_s=list(original.CHECKPOINTS), growth_window_s=original.GROWTH_WINDOW,
        wave_seconds=original.WAVE_SECONDS, finish_margin_s=original.FINISH_MARGIN,
        band_radius=original.BAND_RADIUS, roots_per_tick=original.ROOTS_PER_TICK,
        root_limit=ROOT_LIMIT, beam_width=original.BEAM_WIDTH, stall_seconds=STALL_SECONDS,
        initial_solver="single_global_C0", stall_root_scope="live untried early and middle paths",
        strict_improvement="best timely full replay accepted by either lane according to J",
        root_order="alternate early and middle; descending ticks within a band per rank; (f, serial) within tick",
    )


def trigger_reason(*, first_terminal, previous_open, current_open, elapsed, last_strict):
    if original.rescue_eligible(first_terminal=first_terminal, previous_open=previous_open,
                                current_open=current_open):
        return "no_native_terminal_growing_open"
    if (first_terminal is not None and current_open > 0
            and elapsed - last_strict >= STALL_SECONDS):
        return "stalled_after_native_terminal"
    return None


def prefix_bins(entries, *, ticks, tried):
    """Take a transient bounded sample of distinct live prefixes before the tail."""
    buckets = {}
    for item in entries:
        state, path = item[2], item[3]
        if 4 * state.tick >= 3 * ticks or path in tried:
            continue
        group = buckets.setdefault(state.tick, {})
        previous = group.get(state.vertex)
        if previous is None or item[:2] < previous[:2]:
            group[state.vertex] = item
    ranks = {tick: heapq.nsmallest(original.ROOTS_PER_TICK, group.values(), key=lambda v: v[:2])
             for tick, group in buckets.items()}

    def wave_band(early):
        ascending_rank = (ranks[tick] for tick in sorted(ranks, reverse=True) if (4*tick < ticks) == early)
        yield from (item for layer in zip_longest(*ascending_rank) for item in layer if item is not None)

    roots = (item for pair in zip_longest(wave_band(True), wave_band(False))
             for item in pair if item is not None)
    return list(islice(roots, ROOT_LIMIT))


def describe_roots(roots):
    return [dict(f=f, serial=n, vertex=state.vertex, tick=state.tick,
                 depth=len(path)-1, path=list(path)) for f,n,state,path in roots]


def solve_stall(problem, *, connectivity, initial_waypoints, max_seconds, _allow_waves=True, **options):
    """Observe native progress without changing priority or pruning in the main heap."""
    if options.get("objective", "J") != "J" or options.get("pd_floor") is not None:
        raise ValueError("Stall continuation requires the frozen J objective")
    started = perf_counter()
    deadline = started + max_seconds
    initial_waypoints = tuple(initial_waypoints)
    initial = problem.replay(initial_waypoints, connectivity=connectivity)
    best_j = initial["J"]
    last_strict = 0.0
    first_terminal = None
    next_checkpoint = 0
    anchor = None
    max_tick = 0
    guide = None
    tried = set()
    contenders = []
    detail = dict(mode="single_global", configuration=settings(), checks=[], attempts=[],
                  side_improvements=[], selected_source="main", last_strict_updates=[],
                  scope="unchanged C0 frontier; bounded side awards audited separately")

    execute = c0.solve_physical_refinement
    guide_class = c0._CoarseCellGuide
    cached_type = c0.CachedPhysicalProblem
    advance = cached_type.advance
    ordinary_heap = c0.heapq
    ordinary_history = c0._history_entry

    class ObservedGuide(guide_class):
        def __init__(self, *args, **kwargs):
            nonlocal guide
            super().__init__(*args, **kwargs)
            guide = self

    def observe_advance(self, state, target, connectivity=4):
        nonlocal first_terminal
        child = advance(self, state, target, connectivity=connectivity)
        if child.terminal and sys._getframe(1).f_code is execute.__code__:
            first_terminal = perf_counter() - started
            cached_type.advance = advance
        return child

    def observe_history(score, elapsed, source):
        nonlocal best_j, last_strict
        if source != "initial_route" and score["J"] < best_j - OBJECTIVE_ATOL:
            best_j, last_strict = score["J"], perf_counter() - started
            detail["last_strict_updates"].append(dict(elapsed_s=last_strict, J=best_j, source=source))
        return ordinary_history(score, elapsed, source)

    def run_wave(heap, *, trigger, checkpoint, elapsed):
        nonlocal best_j, last_strict
        wave_started = perf_counter()
        wave_deadline = min(deadline-original.FINISH_MARGIN, wave_started+original.WAVE_SECONDS)
        if guide is None:
            raise AssertionError("Native guide is missing at continuation checkpoint")
        if trigger == "no_native_terminal_growing_open":
            roots = original.select_prefixes(heap, max_tick=max_tick)
        else:
            def remaining_entries():
                for i, item in enumerate(heap):
                    if i % 256 == 0 and perf_counter() >= wave_deadline:
                        raise original._SideExpired
                    yield item
            try:
                roots = prefix_bins(remaining_entries(), ticks=problem.tick_count, tried=tried)
            except original._SideExpired:
                roots = []
        tried.update(item[3] for item in roots)
        selected, log = original.bounded_completion(
            guide.problem, guide, roots, connectivity=connectivity,
            guide_weight=options.get("guide_weight", 1.04), width=original.BEAM_WIDTH,
            deadline=wave_deadline, incumbent_j=best_j,
        )
        detail["attempts"].append(dict(
            **log, checkpoint_s=checkpoint, trigger=trigger, opened_elapsed_s=elapsed,
            wall_s=perf_counter()-wave_started, shortlist=describe_roots(roots),
            best_J=selected["J"] if selected else None, best_Pd=selected["pd_final"] if selected else None,
        ))
        if selected is not None:
            found_at = log["best_monotonic_s"]-started
            best_j, last_strict = selected["J"], found_at
            contenders.append((found_at, selected))
            detail["last_strict_updates"].append(dict(elapsed_s=last_strict, J=best_j, source="bounded_completion"))

    def disarm():
        c0.heapq = ordinary_heap
        c0._history_entry = ordinary_history
        cached_type.advance = advance

    class ObservedHeap:
        heappush = staticmethod(ordinary_heap.heappush)
        heapify = staticmethod(ordinary_heap.heapify)

        @staticmethod
        def heappop(heap):
            nonlocal anchor, next_checkpoint, max_tick
            elapsed = perf_counter()-started
            threshold = original.CHECKPOINTS[next_checkpoint]
            if anchor is None and elapsed >= threshold-original.GROWTH_WINDOW:
                anchor = len(heap)
            if elapsed >= threshold:
                reason = trigger_reason(first_terminal=first_terminal, elapsed=elapsed,
                                        last_strict=last_strict, previous_open=anchor, current_open=len(heap))
                detail["checks"].append(dict(
                    checkpoint_s=threshold, elapsed_s=elapsed, open_count=len(heap), previous_open=anchor,
                    max_tick=max_tick, first_native_terminal_s=first_terminal,
                    last_strict_s=last_strict, trigger=reason,
                ))
                next_checkpoint += 1
                anchor = None
                if reason and _allow_waves and elapsed < max_seconds-original.FINISH_MARGIN:
                    run_wave(heap, trigger=reason, checkpoint=threshold, elapsed=elapsed)
                if next_checkpoint == len(original.CHECKPOINTS):
                    disarm()
            if perf_counter() >= deadline:
                raise c0._Deadline
            item = ordinary_heap.heappop(heap)
            max_tick = max(max_tick, item[2].tick)
            return item

    with (patch.object(c0, "heapq", ObservedHeap),
          patch.object(c0, "_history_entry", observe_history),
          patch.object(c0, "_CoarseCellGuide", ObservedGuide),
          patch.object(cached_type, "advance", observe_advance)):
        core_started = perf_counter()
        result = execute(problem, connectivity=connectivity, initial_waypoints=initial_waypoints,
                         max_seconds=max(0., deadline-perf_counter()), **options)

    result["diagnostics"]["stagnation"] = detail
    detail["first_native_terminal_seen_s"] = first_terminal
    detail["side_improvements"] = [_history_entry(s,t,"bounded_completion") for t,s in contenders]
    if not contenders or result["error"] is not None:
        return result
    best_time, best = min(contenders, key=lambda event: event[1]["J"])
    if result["J"] is not None and best["J"] >= result["J"]-OBJECTIVE_ATOL:
        return result
    offset = core_started-started
    events = sorted([dict(row, elapsed_s=row["elapsed_s"]+offset) for row in result["history"]]
                    + detail["side_improvements"], key=lambda row: row["elapsed_s"])
    history = []
    for item in events:
        if not history or item["J"] < history[-1]["J"] - OBJECTIVE_ATOL:
            history.append(item)
    detail.update(selected_source="bounded_completion", original_main_J=result["J"],
                  original_main_Pd=result["pd_final"])
    result.update(best=best, best_elapsed_s=best_time, history=history, J=best["J"],
                  pd_final=best["pd_final"], waypoints=best["waypoints"], path=best["path"],
                  survival=best["survival"])
    return result
