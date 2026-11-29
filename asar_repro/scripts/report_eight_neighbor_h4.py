#!/usr/bin/env python3
"""Recheck and report all H4 tasks using the pre-registered date-level rules."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
from statistics import median
import traceback

import h4_protocol as h4
import run_eight_neighbor_h4 as run
from h4_protocol import DEFAULT_OUT, digest, read, save, stamp, task_id
from prepare_eight_neighbor_h4 import load_h4_input

REGION = {"lake_ontario": "Lake Ontario", "arctic_ocean": "Hudson Bay"}
FORMAL_PAIRS = (("Gated", "C0"), ("Gated", "Lazy"), ("Lazy", "C0"))
DEVELOPMENT_PAIRS = (
    ("FullGated", "GateOnly"), ("GateOnly", "Lazy"), ("RescueOnly", "C0"),
    ("FullGated", "RescueOnly"), ("FullGated", "C0"),
)


def table(path, rows):
    keys = list(dict.fromkeys(key for row in rows for key in row))
    if not keys:
        return
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def collect(out, p, tasks):
    models = {}
    rows, tracks = [], {}
    for task in tasks:
        identity = task_id(task)
        folder = out / "runs" / identity
        row = dict(task, run_id=identity, status="missing", eligible=False)
        try:
            if not (folder / "record.json").is_file():
                rows.append(row)
                continue
            record, result = run.saved_run(out, task, p)
            row.update(status=record["status"], peak_rss_bytes=record["peak_rss_bytes"],
                       process_wall_s=record["process_wall_s"], watchdog=record["watchdog"],
                       returncode=record["returncode"], record_sha256=digest(folder / "record.json"))
            if result is None:
                row["error"] = (record["error"] or {}).get("message")
                rows.append(row)
                continue
            case = p["cases"][task["instance"]]
            if task["instance"] not in models:
                if task["stage"] == "ABL":
                    model, *_ = run.h3.load_h3_input(h4.H3, case["case"], case["h3_evidence"], "heading_square")
                else:
                    model, *_ = load_h4_input(out, case, "heading_square")
                models[task["instance"]] = model
            model = models[task["instance"]]
            original = result["physical_replay"]
            recomputed, independent = run.h3.dual_replay(model, original["waypoints"], task["connectivity"])
            run.compare_scores(recomputed, original)
            run.compare_scores(independent, result["independent_replay"])
            row.update(
                eligible=record["status"] == "valid", J=original["J"], Pd=original["pd_final"],
                algorithm_wall_s=result["algorithm_wall_s"], algorithm_cpu_s=result["algorithm_cpu_s"],
                input_load_s=result["input_load_s"], audit_wall_s=result["audit_wall_s"],
                deadline_overshoot_s=result["deadline_overshoot_s"],
                physical_duration_s=original["physical_duration_s"], distance_m=original["distance_m"],
                route_sha256=run.legacy.object_digest(original["waypoints"]),
                replay="fresh_original_and_independent_agree", result_sha256=digest(folder / "result.json"))
            tracks[identity] = original
            if task["stage"] == "S30":
                init = result["initialization"]
                row.update(initial_J=init["initial_J"], inner_stop=init["stop_reason"],
                           first_improvement_s=init["best_found_elapsed_s"], late_candidates=len(init["late_candidates"]))
            else:
                phase, = result["raw"]["phases"]
                inner = phase["inner"]
                d = inner["diagnostics"]
                g = d.get("gated", {})
                row.update(
                    result["delivery"], initial_J=result["raw"]["initial_score"]["J"],
                    inner_stop=inner["stop_reason"], inner_status=inner["status"], peak_open=inner["peak_open"],
                    expanded=inner["expanded"], generated=inner["generated"],
                    first_terminal_s=d.get("first_search_terminal_generated_s"),
                    first_improvement_s=next((event["elapsed_s"] for event in inner["history"]
                                              if event["J"] < inner["initial_score"]["J"] - 1e-10), None),
                    gate_mode=g.get("mode", d.get("h4_ablation", {}).get("mode")),
                    gate_waves=len(g.get("attempts", [])), wave_roots=sum(len(w["shortlist"]) for w in g.get("attempts", [])),
                    side_awards=len(g.get("side_improvements", [])),
                    late_candidate_not_delivered=phase["reason"] in {"returned_after_deadline", "validation_after_deadline"},
                )
        except Exception as error:
            row.update(status="evidence_error", eligible=False, error=str(error), traceback=traceback.format_exc())
        rows.append(row)
    return rows, tracks


def representatives(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["instance"], row["method"]].append(row)
    result = {}
    for key, group in groups.items():
        if len(group) == 3 and {x["repetition"] for x in group} == {0, 1, 2} and all(x["eligible"] for x in group):
            result[key] = sorted(group, key=lambda x: (x["J"], x["repetition"]))[1]
    return result


def all_seed_pairs(rows, pairs, thresholds):
    by_key = representatives(rows)
    seeds = {row["instance"]: row for row in rows}
    result = []
    for identity, seed in sorted(seeds.items(), key=lambda item: item[1]["seed"]):
        for arm, baseline in pairs:
            a, b = by_key.get((identity, arm)), by_key.get((identity, baseline))
            row = {key: seed[key] for key in ("instance", "seed", "site", "date", "block_id")}
            row.update(pair=f"{arm}_vs_{baseline}", arm=arm, baseline=baseline, status="missing_valid_triplet")
            if a and b:
                delta_pd = 100 * (a["Pd"] - b["Pd"])
                row.update(
                    status="valid", arm_run=a["run_id"], baseline_run=b["run_id"],
                    arm_J=a["J"], baseline_J=b["J"], arm_Pd=a["Pd"], baseline_Pd=b["Pd"],
                    delta_J=b["J"] - a["J"], gamma=(b["J"] - a["J"]) / b["J"] if b["J"] != 0 else None,
                    delta_Pd_pp=delta_pd, Pd_risk=delta_pd < -thresholds["pd_loss_warning_pp"],
                    arm_peak_RSS_MiB=a["peak_rss_bytes"] / 2**20,
                    baseline_peak_RSS_MiB=b["peak_rss_bytes"] / 2**20,
                    arm_peak_open=a["peak_open"], baseline_peak_open=b["peak_open"],
                    arm_cpu_s=a["algorithm_cpu_s"], baseline_cpu_s=b["algorithm_cpu_s"],
                    arm_wall_s=a["algorithm_wall_s"], baseline_wall_s=b["algorithm_wall_s"],
                )
            result.append(row)
    return result


def date_pairs(seed_pairs, thresholds):
    groups = defaultdict(list)
    for row in seed_pairs:
        groups[row["block_id"], row["pair"]].append(row)
    dates = []
    threshold = thresholds["primary_relative_J_gain_threshold"]
    for (identity, pair), rows in groups.items():
        seeds = [row for row in rows if row["status"] == "valid"]
        gains = [row["gamma"] for row in seeds if row["gamma"] is not None]
        defined = len(seeds) == len(gains) == 2
        gain = median(gains) if defined else None
        dates.append(dict(
            block_id=identity, site=rows[0]["site"], date=rows[0]["date"], pair=pair,
            complete_seeds=len(seeds), relative_gain=gain, passes_J=gain is not None and gain >= threshold,
            worst_seed_gain=min(gains, default=None),
            worst_seed_delta_Pd_pp=min((row["delta_Pd_pp"] for row in seeds), default=None),
            Pd_risk_seeds=sum(row["Pd_risk"] for row in seeds),
            seeds_gain_at_least_half_percent=sum(value >= .005 for value in gains),
        ))
    return dates


def decision(rows, seed_pairs, dates, thresholds, *, s30_valid):
    able = len(rows) == 108 and all(row["eligible"] for row in rows) and s30_valid == 12
    primary = [x for x in dates if x["pair"] == "Gated_vs_C0"]
    increment = [x for x in dates if x["pair"] == "Gated_vs_Lazy"]
    primary_seeds = [r for r in seed_pairs if r["pair"] == "Gated_vs_C0" and r["status"] == "valid"]
    risk = [r["instance"] for r in primary_seeds if r["Pd_risk"]]
    site_wins = {site: sum(row["passes_J"] for row in primary if row["site"] == site) for site in REGION}
    wins = sum(site_wins.values())
    inc_wins = sum(row["passes_J"] for row in increment)
    inc_hudson = sum(row["passes_J"] for row in increment if row["site"] == "arctic_ocean")
    date_floor = len(primary) == 6 and all(row["relative_gain"] is not None
                                         and row["relative_gain"] >= thresholds["date_regression_limit"]
                                         for row in primary)
    seed_floor = len(primary_seeds) == 12 and all(
        row["gamma"] is not None and row["gamma"] >= thresholds["seed_regression_limit"] for row in primary_seeds)
    primary_pass = (able and date_floor and seed_floor and wins >= thresholds["primary_min_date_wins"]
                    and all(n >= thresholds["primary_min_wins_each_region"] for n in site_wins.values()))
    increment_pass = (able and len(increment) == 6 and inc_wins >= thresholds["incremental_pair_min_date_wins"]
                      and inc_hudson >= thresholds["incremental_pair_min_hudson_wins"])
    if not able:
        status = "evaluation_invalid"
    elif not primary_pass:
        status = "h4_no_transfer"
    elif not increment_pass:
        status = "h4_J_transfer_no_increment"
    else:
        status = "h4_J_and_increment_transfer"
    return dict(
        status=status, valid=able, valid_S30=s30_valid, valid_E30=sum(row["eligible"] for row in rows),
        primary_pass=bool(primary_pass), primary_date_wins=wins, region_wins=site_wins,
        date_regression_floor_pass=date_floor, seed_regression_floor_pass=seed_floor,
        incremental_pass=bool(increment_pass), incremental_date_wins=inc_wins, incremental_hudson_wins=inc_hudson,
        Pd_risk_seeds=risk, with_Pd_risk=bool(risk), dual_metric_label_allowed=bool(primary_pass and not risk),
    )


def aggregations(rows):
    arms = {}
    for arm in dict.fromkeys(row["method"] for row in rows):
        group = [row for row in rows if row["method"] == arm]
        clean = [row for row in group if row["eligible"]]
        arm_data = dict(valid=len(clean), planned=len(group), states=dict(Counter(row["status"] for row in group)))
        if clean:
            arm_data.update(
                peak_RSS_MiB_median=median(row["peak_rss_bytes"] for row in clean) / 2**20,
                peak_open_median=median(row["peak_open"] for row in clean),
                peak_open_max=max(row["peak_open"] for row in clean),
                cpu_s_sum=sum(row["algorithm_cpu_s"] for row in clean),
                wall_s_median=median(row["algorithm_wall_s"] for row in clean),
                fallback_S30=sum(row["fallback_s30"] for row in clean),
                dispositions=dict(Counter(row["disposition"] for row in clean)),
                stop_reasons=dict(Counter(row["inner_stop"] for row in clean)),
                delivery_sources=dict(Counter(row["delivered_source"] for row in clean)),
            )
        arms[arm] = arm_data
    return arms


def curves(pairs, tracks):
    for row in pairs:
        if row["status"] != "valid":
            continue
        a, b = tracks[row["arm_run"]], tracks[row["baseline_run"]]
        if a["observation_times_s"] != b["observation_times_s"]:
            raise ValueError("H4 compared remaining mass on different clocks")
        for k, (seconds, ma, mb) in enumerate(zip([0.0, *a["observation_times_s"]], a["survival"], b["survival"], strict=True)):
            yield dict(instance=row["instance"], pair=row["pair"], date=row["date"], seed=row["seed"],
                       observation=k, seconds=seconds, arm_M=ma, baseline_M=mb, delta_M=ma - mb)


def figures(folder, dates, pairs, arms, *, ablation):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3), layout="constrained")
    if ablation:
        order = [row for row in pairs if row["status"] == "valid" and row["pair"] == "FullGated_vs_C0"
                 and row["gamma"] is not None]
        axes[0].bar([str(row["seed"]) for row in order], [row["gamma"] for row in order], color="#277a71")
        axes[0].set(xlabel="Seen development seed", ylabel="Relative J improvement", title="Full Gated vs C0")
    else:
        order = [row for row in dates if row["pair"] == "Gated_vs_C0" and row["relative_gain"] is not None]
        labels = [row["date"][5:] for row in order]
        axes[0].bar(labels, [row["relative_gain"] for row in order],
                    color=["#277a71" if row["site"] == "lake_ontario" else "#3b6597" for row in order])
        axes[0].axhline(.001, color="#6f6461", linestyle="--", linewidth=1.2, label="0.1% threshold")
        axes[0].legend(frameon=False, loc="best")
        axes[0].set(xlabel="Historical forcing date (2025)", ylabel="Median relative J improvement", title="Gated vs C0")
    axes[0].axhline(0, color="#788490", linewidth=.8)
    axes[0].yaxis.set_major_formatter(PercentFormatter(1, decimals=2))
    rss = [(arm, data["peak_RSS_MiB_median"]) for arm, data in arms.items() if data.get("valid")]
    axes[1].bar([arm for arm, _ in rss], [value for _, value in rss], color="#3b6597")
    axes[1].set(ylabel="Peak RSS median (MiB)", title="Working-set memory")
    axes[1].tick_params(axis="x", labelrotation=18 if ablation else 0)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.25)
        ax.set_axisbelow(True)
    fig.savefig(folder / "date_gain_memory.png", dpi=170)
    plt.close(fig)


def render(report):
    result, arms, dates = report["decision"], report["resources"], report["date_pairs"]
    title = "H3 已见实例机制消融" if report["ablation"] else "H4 新历史天气日期验证"
    lines = [f"# {title}", "", f"状态为 **{result['status']}**。", ""]
    if report["ablation"]:
        lines += ["消融沿用五个已见的 H3 粒子实例和共享 S30。它只用于解释队列门控和限宽续接的作用。", ""]
    else:
        lines += [f"S30 合格 {result['valid_S30']}/12，E30 合格 {result['valid_E30']}/108。",
                  f"Gated 对 C0 达到 0.1% J 门槛共 {result['primary_date_wins']}/6 日期，"
                  f"Lake {result['region_wins']['lake_ontario']}/3，Hudson {result['region_wins']['arctic_ocean']}/3。",
                  f"Gated 对 Lazy 达到 0.1% J 门槛共 {result['incremental_date_wins']}/6 日期，"
                  f"其中 Hudson {result['incremental_hudson_wins']}/3。", ""]
        risk = ", ".join(result["Pd_risk_seeds"]) or "无"
        lines += [f"相较配对 C0 的 Pd 护栏风险 seed 为 {risk}。日期级和 seed 级 J 退化护栏"
                  f"分别为 {'通过' if result['date_regression_floor_pass'] else '未通过'}、"
                  f"{'通过' if result['seed_regression_floor_pass'] else '未通过'}。", "",
                  "| 日期块 | 地区 | 配对 | 日期 J 改善 | 最差 seed Pd 变化（百分点） |",
                  "|---|---|---|---:|---:|"]
        for row in dates:
            gain = row["relative_gain"]
            pd = row["worst_seed_delta_Pd_pp"]
            gs = "缺失或未定义" if gain is None else f"{gain:+.4%}"
            ps = "缺失" if pd is None else f"{pd:+.5f}"
            lines.append(f"| {row['date']} | {REGION[row['site']]} | {row['pair']} | {gs} | {ps} |")
    lines += ["", "## 资源与交付", "",
              "| 臂 | 有效/计划 | RSS 中位数 MiB | OPEN 中位数 | CPU 合计秒 | 外层耗时中位数秒 | S30 交付 |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for arm, values in arms.items():
        if values["valid"]:
            lines.append(f"| {arm} | {values['valid']}/{values['planned']} | {values['peak_RSS_MiB_median']:.2f} | "
                         f"{values['peak_open_median']:.0f} | {values['cpu_s_sum']:.2f} | "
                         f"{values['wall_s_median']:.3f} | {values['fallback_S30']} |")
        else:
            lines.append(f"| {arm} | 0/{values['planned']} | — | — | — | — | — |")
    lines += ["", "正式对照采用相同 30 秒外层预算和 2 秒交付预留。历史 nowcast 用于历史强迫场重建。"
              "日期为外推单位，seed 和计时重复分别嵌套在日期及 seed 内。结论限于本协议的实例和预算。", "",
              "[运行证据](runs.csv) · [seed 配对](seed_pairs.csv) · [同钟剩余质量差分](survival_differences.csv) · "
              "[J 与资源图](date_gain_memory.png)", ""]
    return "\n".join(lines)


def qualification_report(out):
    paths = sorted((out / "qualification").glob("*.json"))
    if not paths:
        raise ValueError("Run H4 source qualification first")
    audit = read(paths[-1])
    folder = out / "reports" / stamp()
    folder.mkdir(parents=True)
    data = dict(status="qualification_incomplete", qualified_dates=len(audit["selected"]),
                selected=audit["selected"], replacements=audit["replacements"], waiting=audit["waiting"],
                exhausted=audit["exhausted"], date_audit=paths[-1].relative_to(out).as_posix(),
                audit_sha256=digest(paths[-1]), formal_S30=0, formal_E30=0)
    save(folder / "summary.json", data)
    table(folder / "qualification.csv", [{key: row.get(key) for key in ("date", "scene", "block_id", "status", "reason")}
                                         for row in audit["dates"]])
    rows = ["# H4 日期来源资格", "", f"状态为 **qualification_incomplete**，已选 {data['qualified_dates']}/6 日期。",
            "S30 与 E30 均为 0 次。", "", "| 日期块 | 日期 | 状态 | 原因 |", "|---|---|---|---|"]
    rows.extend(f"| {row['block_id']} | {row['date']} | {row['status']} | {row.get('reason', '通过').replace('|', '/')} |"
                for row in audit["dates"])
    (folder / "REPORT.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return folder


def analyze(out, *, ablation=False):
    p, tasks = run.verify_protocol(out, full=True)
    expected_role = "seen_h3_development_ablation" if ablation else "independent_new_h4_dates"
    if p["role"] != expected_role:
        raise ValueError("H4 report scope differs from the frozen experiment")
    thr = p["config"]["thresholds"]
    if ablation:
        s30 = []
        rows, tracks = collect(out, p, tasks["ABL"])
        pairs = all_seed_pairs(rows, DEVELOPMENT_PAIRS, thr)
        dates = []
        validity = sum(row["eligible"] for row in rows)
        verdict = dict(status="ablation_complete" if validity == 75 else "evaluation_invalid",
                       planned=75, valid_runs=validity)
    else:
        s30, _ = collect(out, p, tasks["S30"])
        rows, tracks = collect(out, p, tasks["E30"])
        pairs = all_seed_pairs(rows, FORMAL_PAIRS, thr)
        dates = date_pairs(pairs, thr)
        verdict = decision(rows, pairs, dates, thr, s30_valid=sum(row["eligible"] for row in s30))
    folder = out / "reports" / stamp()
    folder.mkdir(parents=True)
    arms = aggregations(rows)
    table(folder / "runs.csv", s30 + rows)
    table(folder / "seed_pairs.csv", pairs)
    table(folder / "date_pairs.csv", dates)
    table(folder / "survival_differences.csv", list(curves(pairs, tracks)))
    figures(folder, dates, pairs, arms, ablation=ablation)
    report = dict(decision=verdict, resources=arms, date_pairs=dates, ablation=ablation,
                  protocol_sha256=digest(out / "protocol.json"), formal_optimality_certificate=False,
                  source_kind="historical_reconstruction_not_online_forecast",
                  run_states=dict(Counter(row["status"] for row in rows)),
                  report_files=h4.inventory(folder.iterdir(), folder))
    save(folder / "summary.json", report)
    (folder / "REPORT.md").write_text(render(report), encoding="utf-8")
    print(verdict, flush=True)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("formal", "ablation", "qualification"))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    ablation = args.command == "ablation"
    out = args.out or (h4.ABLATION_OUT if ablation else DEFAULT_OUT)
    out = run.resolve_ablation(out) if ablation else h4.resolve_out(out)
    folder = qualification_report(out) if args.command == "qualification" else analyze(out, ablation=ablation)
    print(folder, flush=True)


if __name__ == "__main__":
    main()
