"""Reverify the trial archive and report same-route and date-level outcomes."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from pathlib import Path
from statistics import median
import traceback

import run_study as runner
import study_protocol as study

h4=study.h4


def csv_write(path,rows):
    fields=list(dict.fromkeys(name for row in rows for name in row))
    with path.open("x",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def collect(out,tasks,original):
    problems, rows = {}, []
    for task in tasks:
        identity=study.frozen.task_id(task)
        folder=out/"runs"/identity
        row=dict(task,run_id=identity,status="missing",eligible=False)
        try:
            if not (folder/"record.json").exists():
                rows.append(row)
                continue
            record,result=runner.saved_run(out,task,original)
            row.update(status=record["status"],watchdog=record["watchdog"],
                       process_wall_s=record["process_wall_s"],returncode=record["returncode"],
                       rss_mib=record["peak_rss_bytes"]/2**20,
                       record_sha256=study.digest(folder/"record.json"))
            if result is None:
                row["error"]=(record["error"] or {}).get("message")
                rows.append(row)
                continue
            with (folder/"rss.csv").open(encoding="ascii",newline="") as stream:
                if max(int(v["rss_bytes"]) for v in csv.DictReader(stream)) != record["peak_rss_bytes"]:
                    raise ValueError("RSS sampling/peak ledger mismatch")
            case=task["instance"]
            if case not in problems:
                problem, _, _, _ = h4.load_h4_input(study.SOURCE,original["cases"][case],"heading_square")
                problems[case]=problem
            score=result["physical_replay"]
            replay,scalar=h4.h3.dual_replay(problems[case],score["waypoints"],8)
            h4.compare_scores(replay,score)
            h4.compare_scores(scalar,result["independent_replay"])
            phase,=result["raw"]["phases"]
            inner=phase["inner"]
            detail=inner["diagnostics"]
            gate=detail.get("stagnation",detail.get("gated",{}))
            attempts=gate.get("attempts",[])
            wins=gate.get("side_improvements",[])
            row.update(
                eligible=record["status"]=="valid", J=score["J"], Pd=score["pd_final"],
                route_sha256=study.object_digest(score["waypoints"]), s30_J=inner["initial_score"]["J"],
                s30_Pd=inner["initial_score"]["pd_final"], result_sha256=study.digest(folder/"result.json"),
                algorithm_wall_s=result["algorithm_wall_s"], algorithm_cpu_s=result["algorithm_cpu_s"],
                replay_valid=True, peak_open=inner["peak_open"], expanded=inner["expanded"], generated=inner["generated"],
                inner_stop=inner["stop_reason"], first_native_s=detail.get("first_search_terminal_generated_s"),
                wave_attempts=len(attempts), waves_nonempty=sum(bool(a["shortlist"]) for a in attempts),
                wave_seconds=sum(a["wall_s"] for a in attempts), side_improvements=len(wins),
                stalled_waves=sum(a.get("trigger")=="stalled_after_native_terminal" and bool(a["shortlist"]) for a in attempts),
                stalled_winning_waves=sum(a.get("trigger")=="stalled_after_native_terminal" and a["best_J"] is not None for a in attempts),
                no_terminal_waves=sum(a.get("trigger","no_native_terminal_growing_open")=="no_native_terminal_growing_open"
                                    and bool(a["shortlist"]) for a in attempts),
                delivery_source=result["delivery"]["delivered_source"], **result["delivery"],
            )
        except Exception as exc:
            row.update(status="evidence_error",eligible=False,error=str(exc),traceback=traceback.format_exc())
        rows.append(row)
    return rows


def compare(rows):
    groups=defaultdict(list)
    for row in rows:
        groups[row["seed"],row["method"]].append(row)
    representatives={}
    for key, group in groups.items():
        if len(group)==3 and all(row["eligible"] for row in group):
            representatives[key]=sorted(group,key=lambda row:(row["J"],row["repetition"]))[1]
    pairs=[]
    date_buckets=defaultdict(list)
    for seed in study.SEEDS:
        for label in ("Gated","RescueOnly","Stall"):
            base=representatives.get((seed,"C0"))
            row=representatives.get((seed,label))
            if not row or not base:
                pairs.append(dict(seed=seed,method=label,status="incomplete_pair"))
                continue
            delta=(base["J"]-row["J"])/base["J"] if base["J"]>0 else None
            item=dict(seed=seed,method=label,status="valid",site=row["site"],date=row["date"],
                      base_J=base["J"], base_Pd=base["Pd"], J=row["J"], Pd=row["Pd"],
                      gain_J_fraction=delta, delta_Pd_pp=100*(row["Pd"]-base["Pd"]),
                      base_run=base["run_id"], run_id=row["run_id"], route_sha256=row["route_sha256"])
            pairs.append(item)
            date_buckets[row["date"],row["site"],label].append(item)
    dates=[]
    for (date,site,arm),group in sorted(date_buckets.items()):
        full=len(group)==2 and all(row["gain_J_fraction"] is not None for row in group)
        gain=median(row["gain_J_fraction"] for row in group) if full else None
        dates.append(dict(date=date,site=site,method=arm,J_gain_fraction=gain,
                          reaches_H4_date_threshold=gain is not None and gain>=.001,
                          worst_Pd_pp=min(row["delta_Pd_pp"] for row in group),seeds=len(group)))
    return representatives,pairs,dates


def guardrows(rows, pairs, protocol):
    acceptance=protocol["acceptance"]
    tol=acceptance["J_tolerance"]
    strict=acceptance["strict_J_improvement"]
    pdguard=acceptance["Pd_guard_pp"]/100
    by_key={(r["seed"],r["repetition"],r["method"]):r for r in rows if r["eligible"]}
    specific=[]
    for seed in (5401,5502,5201,5202):
        for rep in range(3):
            g=by_key.get((seed,rep,"Stall"))
            c=by_key.get((seed,rep,"C0"))
            row=dict(seed=seed,rep=rep,complete=bool(g and c),passed=False)
            if g and c:
                ok_pd=g["Pd"]>=c["Pd"]-pdguard-tol
                row.update(J=g["J"],Pd=g["Pd"],C0_J=c["J"],C0_Pd=c["Pd"],S30_J=g["s30_J"],
                           source=g["delivery_source"],run_id=g["run_id"],Pd_guard=ok_pd,
                           route_sha256=g["route_sha256"])
                if seed==5401:
                    row.update(passed=g["J"]<=acceptance["J_5401"]+tol and
                               g["Pd"]>=acceptance["Pd_5401"]-tol)
                elif seed==5502:
                    row.update(passed=g["accepted"] and g["J"]<g["s30_J"]-strict and ok_pd)
                else:
                    row.update(passed=g["J"]<=protocol["lake_historical"][str(seed)]["J"]+tol and ok_pd)
            specific.append(row)
    lake_pairs=[r for r in pairs if r["status"]=="valid" and r["method"]=="Stall" and r["seed"] in (5201,5202)]
    lake_median_pass=(len(lake_pairs)==2 and all(row["J"]<=protocol["lake_historical"][str(row["seed"])]["J"]+tol
                                              and row["delta_Pd_pp"]>=-acceptance["Pd_guard_pp"]-1e-6
                                              for row in lake_pairs))
    return dict(
        per_trial=specific,  # Paired Pd is a report guard; solver selection still minimizes J.
        hits={str(seed):sum(r["passed"] for r in specific if r["seed"]==seed) for seed in (5401,5502,5201,5202)},
        lake_historical_median_J_and_paired_Pd=lake_median_pass,
    )


def aggregates(rows):
    data={}
    for arm in study.ARMS:
        group=[r for r in rows if r["method"]==arm]
        clean=[r for r in group if r["eligible"]]
        value=dict(planned=len(group),eligible=len(clean),statuses=dict(Counter(r["status"] for r in group)))
        if clean:
            value.update(
                rss_median_mib=median(r["rss_mib"] for r in clean),
                peak_open_median=median(r["peak_open"] for r in clean),
                cpu_median_s=median(r["algorithm_cpu_s"] for r in clean),
                wall_median_s=median(r["algorithm_wall_s"] for r in clean),
                max_wall_s=max(r["algorithm_wall_s"] for r in clean),
                sources=dict(Counter(r["delivery_source"] for r in clean)),
                stops=dict(Counter(r["inner_stop"] for r in clean)),
                waves=sum(r["waves_nonempty"] for r in clean),
                stalled_waves=sum(r["stalled_waves"] for r in clean),
                stalled_winning_waves=sum(r["stalled_winning_waves"] for r in clean),
            )
        data[arm]=value
    return data


def focus_plot(folder,rows,rep):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig,(left,right)=plt.subplots(1,2,figsize=(12,4.2),layout="constrained")
    focus=(5401,5502,5201,5202)
    colors=("#567287","#aa7055","#817096","#237e72")
    for idx,(method,color) in enumerate(zip(study.ARMS,colors,strict=True)):
        xs,ys=[],[]
        for i,s in enumerate(focus):
            baseline,current=rep.get((s,"C0")),rep.get((s,method))
            if baseline is not None and current is not None and baseline["J"]>0:
                xs.append(i+(idx-1.5)*.18)
                ys.append(100*(baseline["J"]-current["J"])/baseline["J"])
        left.bar(xs,ys,width=.17,color=color,label=method)
    left.axhline(0,color="#677581",linewidth=.7)
    left.set_xticks(range(4),[str(s) for s in focus])
    left.set(xlabel="Frozen H4 seed",ylabel="Relative J improvement vs C0 (%)",title="Same-budget route quality")
    left.legend(frameon=False,ncol=2,loc="best")
    for arm,color in zip(study.ARMS,colors,strict=True):
        values=[r for r in rows if r["method"]==arm and r["eligible"]]
        if values:
            right.scatter([r["peak_open"] for r in values],[r["rss_mib"] for r in values],
                          s=18,color=color,alpha=.58,label=arm)
    right.set(xlabel="Peak OPEN states",ylabel="Peak RSS (MiB)",title="Matched resource envelope")
    right.legend(frameon=False,ncol=2,loc="best")
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",alpha=.2)
        ax.set_axisbelow(True)
    fig.savefig(folder/"comparison.png",dpi=180)
    plt.close(fig)


def render(summary,pairs,dates):
    status=summary["status"]
    lines=["# H4 单堆停滞续接","",f"执行状态为 **{status}**，合格 {summary['eligible']}/144 次。",
           "原 H4 粒子、S30 航点、目标 J、评分器和物理模型通过冻结复核。",
           "各臂外层预算为 30 秒，预留 2 秒交付。以下为已见 H4 档案上的受控对照。","",
           "## 三个重点",""]
    focus=summary["focus"]
    lines += [
        f"- 5401 同一路线 J ≤ 56.273365920 且 Pd ≥ 17.5151808% 共 {focus['hits']['5401']}/3。",
        f"- 5502 在 Pd 护栏内严格改善 S30 共 {focus['hits']['5502']}/3。",
        f"- Lake 8 月 19 日 5201 和 5202 各有 {focus['hits']['5201']}/3、{focus['hits']['5202']}/3 "
        f"次保住历史 J 和同配对 Pd 护栏。两 seed 中位路线的合并门槛为 "
        f"{'通过' if focus['lake_historical_median_J_and_paired_Pd'] else '未通过'}。","","## 代表路线","",
        "| seed | 臂 | J | Pd | 对 C0 J 改善 | 对 C0 Pd 差（百分点） |",
        "|---|---|---:|---:|---:|---:|"]
    for row in pairs:
        if row["seed"] in (5201,5202,5401,5502) and row["status"]=="valid":
            gain=row["gain_J_fraction"]
            lines.append(f"| {row['seed']} | {row['method']} | {row['J']:.9f} | {row['Pd']:.8%} | "
                         f"{gain:+.4%} | {row['delta_Pd_pp']:+.4f} |")
    lines += ["", "## 资源与停止", "",
              "| 臂 | 合格数 | RSS 中位 MiB | OPEN 中位 | CPU 中位秒 | 外层中位秒 | 启动续接 |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for arm,value in summary["arms"].items():
        if value["eligible"]:
            lines.append(f"| {arm} | {value['eligible']}/36 | {value['rss_median_mib']:.2f} | "
                         f"{value['peak_open_median']:.0f} | {value['cpu_median_s']:.3f} | "
                         f"{value['wall_median_s']:.3f} | {value['waves']} |")
    lines += ["", f"Stall 日期 J 达到 0.1% 的数量为 {summary['stall_dates_improving']}/6。",
              "每 seed 各臂以 J 中位的相同路线读 Pd。全部停止原因、尝试和来源见逐次记录。",
              "", "[逐次记录](runs.csv) · [逐种子配对](seed_pairs.csv) · [日期对照](dates.csv) · [对照图](comparison.png)",""]
    return "\n".join(lines)


def report(out):
    protocol,tasks,original=study.lock(out,full=True)
    study.fixed_gate(out)
    rows=collect(out,tasks,original)
    rep,pairs,dates=compare(rows)
    valid=sum(row["eligible"] for row in rows)
    focus=guardrows(rows,pairs,protocol)
    summary=dict(
        status="complete" if valid==144 else "evaluation_invalid_or_incomplete",registered=144,eligible=valid,
        statuses=dict(Counter(row["status"] for row in rows)),focus=focus,arms=aggregates(rows),
        stall_dates_improving=sum(row["reaches_H4_date_threshold"] for row in dates if row["method"]=="Stall"),
        fixed_work_sha256=study.digest(out/"fixed_work.json"),protocol_sha256=study.digest(out/"protocol.json"),
        scope="seen_H4_mechanism_validation",formal_optimality_certificate=False,
    )
    folder=out/"analysis"
    folder.mkdir(parents=True,exist_ok=False)
    csv_write(folder/"runs.csv",rows)
    csv_write(folder/"seed_pairs.csv",pairs)
    csv_write(folder/"dates.csv",dates or [dict(status="no_valid_dates")])
    focus_plot(folder,rows,rep)
    (folder/"REPORT.md").write_text(render(summary,pairs,dates),encoding="utf-8")
    summary["files"]={p.name:study.digest(p) for p in folder.iterdir()}
    study.save(folder/"summary.json",summary)
    print(f"{summary['status']} {valid}/144, focus {focus['hits']}, "
          f"Lake gate {focus['lake_historical_median_J_and_paired_Pd']}, "
          f"Stall dates at 0.1% {summary['stall_dates_improving']}/6",flush=True)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=study.DEFAULT_OUT)
    report(parser.parse_args().out.resolve())
