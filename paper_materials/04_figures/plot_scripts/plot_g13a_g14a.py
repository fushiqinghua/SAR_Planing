"""G13a + G14a: frozen H2/H4 result figures, not new experiments.

Read only the checked historical inputs/results. The plotting functions never
call a planner or regenerate drift. Use check mode before rendering.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import hashlib
import importlib.metadata
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import warnings

import plot_g1_task_overview as g1  # sets offline environment / Agg
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle
from matplotlib.ticker import MaxNLocator, ScalarFormatter
from figure_style import PALETTE as C, configure
from figure_replay import require, close, reconstruct, prefix_at, footprint_corners, SPECIAL_NAMES
from plot_g4b_probability_evolution import heading_family
from asar_repro.h2_inputs import load_h2_input
from asar_repro.physical_search import independent_replay

HERE = Path(__file__).resolve().parent
REPO = g1.REPO
FIG_ROOT = HERE.parent
CONFIG = HERE / "g13a_g14a_config.json"
TOL = 1e-8
PAIR_NAMES = ("Gated_vs_C0", "Gated_vs_Lazy", "Lazy_vs_C0")
SITES = ("lake_ontario", "arctic_ocean")
METHODS = {4:"C0-4", 8:"C0-8"}
COLORS = {4:C["c0_4"], 8:C["c0_8"]}


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def git_digest(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()


def check_text_blob(path,expected):
    # Git can convert report text between LF and CRLF. Do not relax raw
    # particle/result/manifest SHA checks. Record the actual local bytes.
    raw=Path(path).read_bytes()
    if git_digest(raw)==expected:
        return "exact"
    lf=raw.replace(b"\r\n",b"\n")
    require(expected in (git_digest(lf),git_digest(lf.replace(b"\n",b"\r\n"))),
            f"Frozen report changed: {path}")
    return "line_endings_only"


def checked_reports(cfg,which):
    names=[]
    for name in cfg["reports"]:
        if which=="G13a":
            if name.startswith(cfg["h2_root"]) or name.endswith("H2_PREREGISTRATION.md"):
                names.append(name)
        else:
            if not name.endswith(("s30_lock.json","inputs_lock.json")):
                names.append(name)
    return {name:check_text_blob(REPO/name,cfg["reports"][name]) for name in names}


def representative(rows):
    require(len(rows)==3 and {int(r["repetition"]) for r in rows}=={0,1,2},
            "Expected exactly three timing repetitions")
    require(all(np.isfinite(float(r["J"])) and np.isfinite(float(r["Pd"]))
                and float(r["J"])>=0 and -TOL<=float(r["Pd"])<=1+TOL for r in rows),
            "Nonfinite/illegal score")
    return sorted(rows,key=lambda r:(float(r["J"]),int(r["repetition"])))[1]


def relative_gain(ref,candidate):
    require(np.isfinite(ref) and np.isfinite(candidate) and ref>0,
            "Undefined relative gain; review rather than silently drop")
    return (ref-candidate)/ref


def two_seed_median(rows):
    require(len(rows)==2 and len({int(r["seed"]) for r in rows})==2,
            "Date must contain two distinct particle seeds")
    return statistics.median([float(r["gain"]) for r in rows])


def validate_h2(cfg):
    root=REPO/cfg["h2_root"]
    summary=g1.read(root/"summary.json");protocol=g1.read(root/"protocol.json")
    require(summary["completed_protocol"] and summary["status"]==cfg["g14a"]["h2_status"]
            and summary["stages"]["H30"]["completed"]==144
            and summary["stages"]["S30"]["completed"]==12,"H2 protocol not complete")
    require(summary["formal_optimality_certificate"] is False,"Unexpected certificate")
    rows=read_csv(root/"comparison.csv")
    formal=[r for r in rows if r["stage"]=="H30"]
    require(len(formal)==144 and len([r for r in rows if r["stage"]=="S30"])==12,
            "H2 matrix differs")
    groups=defaultdict(list)
    for r in formal:
        require(r["method"]=="completion_J" and int(r["connectivity"]) in (4,8)
                and r["footprint"] in ("heading_square","axis_square")
                and float(r["budget_s"])==30 and not r["watchdog"],"H2 run identity differs")
        groups[(r["instance"],r["footprint"],int(r["connectivity"]))].append(r)
    require(len(groups)==48,"H2 run group count differs")
    comparisons=summary["seed_comparisons"]
    require(len(comparisons)==24 and len({(r["instance"],r["footprint"]) for r in comparisons})==24,
            "H2 paired seed count differs")
    paired=[]
    for c in comparisons:
        instance=c["instance"];fp=c["footprint"]
        for graph,name in ((4,"four"),(8,"eight")):
            r=representative(groups[(instance,fp,graph)])
            require(r["run_id"]==c[name]["run_id"],"H2 representative ID differs")
            close([float(r["J"]),float(r["Pd"])],[c[name]["J"],c[name]["Pd"]],"H2 representative score differs")
        j4,j8=c["four"]["J"],c["eight"]["J"]
        raw=relative_gain(j4,j8)
        close(raw,c["relative_J_gain"],"H2 seed gamma differs")
        decided=0. if abs(j4-j8)<=protocol["config"]["decision"]["score_absolute"] else raw
        close(decided,c["decision_relative_J_gain"],"H2 decision gamma differs")
        case=protocol["instances"][instance]
        require(case["seed"]==c["seed"] and case["block_id"]==c["block_id"]
                and case["base_scene"]==c["base_scene"],"H2 case registry mismatch")
        paired.append(dict(batch="H2",instance=instance,seed=c["seed"],site=c["base_scene"],
            date=case["lkp_utc"][:10],block_id=c["block_id"],pair=fp,
            gain=raw,decision_gain=decided,baseline_J=j4,arm_J=j8,
            baseline_Pd=c["four"]["Pd"],arm_Pd=c["eight"]["Pd"],
            baseline_run=c["four"]["run_id"],arm_run=c["eight"]["run_id"]))
    grouped=defaultdict(list)
    for r in paired:grouped[(r["block_id"],r["pair"])].append(r)
    dates=[]
    registered={r["block_id"]:r for r in read_csv(root/"date_comparison.csv")}
    require(len(registered)==6 and len(grouped)==12,"H2 date matrix differs")
    threshold=cfg["g14a"]["h2_threshold"]
    close(threshold,protocol["config"]["decision"]["date_winner_min"],"H2 threshold differs")
    for (block,fp),rr in sorted(grouped.items()):
        raw=two_seed_median(rr)
        dec=two_seed_median([dict(r,gain=r["decision_gain"]) for r in rr])
        primary=fp=="heading_square"
        passes=bool(dec>=threshold-protocol["config"]["decision"]["relative_tolerance"]) if primary else None
        if primary:
            old=registered[block]
            close([raw,dec],[float(old["relative_J_gain"]),float(old["decision_relative_J_gain"])],
                  "H2 date gain differs")
            require(passes==(old["winner"]=="True"),"H2 date flag differs")
            require(sorted(int(s) for s in old["seeds"].split())==sorted(r["seed"] for r in rr),"H2 date seeds differ")
        dates.append(dict(batch="H2",site=rr[0]["site"],date=rr[0]["date"],block_id=block,
                          pair=fp,gain=raw,decision_gain=dec,passes=passes,
                          seeds=" ".join(str(r["seed"]) for r in sorted(rr,key=lambda r:r["seed"]))))
    require(sum(r["passes"] is True for r in dates)==6
            and summary["decision"]["status"]==cfg["g14a"]["h2_status"],"H2 result category differs")
    return summary,protocol,paired,dates


def load_route_pair(cfg,case_cfg,protocol,summary,paths):
    root=REPO/cfg["h2_root"];g=cfg["g13a"];instance=case_cfg["instance"]
    src=root/"inputs"/instance
    for name,digest in (("manifest.json",case_cfg["manifest_sha256"]),("particles.npz",case_cfg["particle_sha256"])):
        g1.check_sha(src/name,digest)
    manifest=g1.read(src/"manifest.json");case=manifest["case"]
    require(case==protocol["instances"][instance] and case["seed"]==case_cfg["seed"]
            and case["lkp_utc"][:10]=="2025-09-23","Wrong frozen H2 input")
    for name,digest in manifest["files"].items():g1.check_sha(src/name,digest)
    paths.update([src/"manifest.json",*[src/name for name in manifest["files"]]])
    problem,grid,_,info=load_h2_input(g1.ASAR,case,src,g["footprint"])
    require(info["particle_sha256"]==case_cfg["particle_sha256"]
            and info["manifest_sha256"]==case_cfg["manifest_sha256"]
            and info["opendrift_runs_in_search"]==0,"Loaded provenance mismatch")
    require((grid.rows,grid.cols)==(g["rows"],g["cols"]) and problem.tick_count==g["K"],
            "Grid or horizon differs")
    close([problem.q,problem.speed_m_s,problem.horizon_s,problem.cell_width_m],
          [g["q"],g["v_m_s"],g["H_s"],g["d_m"]],"Physical parameters differ")
    with np.load(src/"particles.npz",allow_pickle=False) as z:
        data={k:z[k] for k in ("trajectory_id","initial_weights","cell_ids","time_utc")}
    require(len(data["trajectory_id"])==g["N"],"Particle count differs")
    s30=g1.read(root/"s30_lock.json")["references"][instance][g["footprint"]]
    rep=next(x for x in summary["seed_comparisons"] if x["instance"]==instance and x["footprint"]==g["footprint"])
    out={}
    for arm in case_cfg["runs"]:
        graph=arm["connectivity"];folder=root/"runs"/arm["id"]
        record_path=folder/"record.json";result_path=folder/"result.json"
        require(g1.git_blob(record_path)==arm["record_blob"],"Run record raw bytes changed")
        g1.check_sha(result_path,arm["result_sha256"]);paths.update([record_path,result_path])
        record,bundle=g1.read(record_path),g1.read(result_path)
        task,raw=bundle["task"],bundle["result"]
        require(record["task"]==task and record["status"]=="completed" and record["returncode"]==0
                and not record["watchdog"] and record["result_sha256"]==arm["result_sha256"]
                and task["instance"]==instance and task["seed"]==case["seed"]
                and task["connectivity"]==graph and task["footprint"]==g["footprint"]
                and task["manifest_sha256"]==case_cfg["manifest_sha256"]
                and task["stage"]=="H30" and task["method"]=="completion_J" and task["seconds"]==30
                and raw["status"]=="valid" and raw["formal_optimality_certificate"] is False,
                "Run identity or original H2 validity differs")
        require(record["frozen_evidence"]["protocol_sha256"]==g1.sha(root/"protocol.json")
                and record["frozen_evidence"]["s30_lock_sha256"]==g1.sha(root/"s30_lock.json"),
                "Run protocol/initial-route lock bytes differ")
        require(raw["inputs"]["particle_sha256"]==case_cfg["particle_sha256"]
                and raw["inputs"]["manifest_sha256"]==case_cfg["manifest_sha256"]
                and raw["reference_run_id"]==s30["run_id"]
                and raw["reference_waypoints_sha256"]==s30["waypoints_sha256"],
                "Shared initialization differs")
        close([raw["reference_J"],raw["reference_pd"]],[s30["J"],s30["pd_final"]],"Reference score differs")
        saved=raw["physical_replay"]
        primary=problem.replay(saved["waypoints"],connectivity=graph)
        scalar=independent_replay(problem,saved["waypoints"],connectivity=graph)
        g1.replay_match(saved,primary,TOL);g1.replay_match(saved,scalar,TOL)
        name="four" if graph==4 else "eight"
        require(rep[name]["run_id"]==arm["id"],"Wrong representative ID")
        close([saved["J"],saved["pd_final"]],[arm["J"],arm["Pd"]],"Frozen score differs")
        close([saved["J"],saved["pd_final"]],[rep[name]["J"],rep[name]["Pd"]],"H2 median score differs")
        require(len(saved["observations"])==len(primary["observations"])==g["K"],"Observation count differs")
        for a,b in zip(saved["observations"],primary["observations"],strict=True):
            require(a["tick"]==b["tick"] and a["sensed_trajectory_ids"]==b["sensed_trajectory_ids"]
                    and a["sensed_particle_indices"]==b["sensed_particle_indices"],"Saved hit IDs differ")
            for key in ("aircraft_xy","heading_xy","time_s","mass_after"):
                close(a[key],b[key],f"Saved observation differs: {key}")
        require(len(saved["segments"])==len(primary["segments"]),"Segment count differs")
        for a,b in zip(saved["segments"],primary["segments"],strict=True):
            for key in ("start_xy","actual_end_xy","start_time_s","end_time_s","target_xy"):
                close(a[key],b[key],f"Saved segment differs: {key}")
        W,M,S=reconstruct(data,primary,grid.size,g["q"])
        times=np.asarray([0.]+primary["observation_times_s"])
        utc=np.asarray(data["time_utc"]).astype("datetime64[ns]")
        close((utc-utc[0])/np.timedelta64(1,"s"),times,"Physical and UTC time axis differ")
        prefixes=[];centers=[];corners=[]
        for k,t in enumerate(times):
            p=prefix_at(primary["segments"],t)
            o=primary["observations"][k-1] if k else None
            pos=np.asarray(o["aircraft_xy"] if o else primary["segments"][0]["start_xy"])
            close(p[-1],pos,"Prefix position mismatch")
            close(np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),g["v_m_s"]*t,"Prefix distance mismatch")
            prefixes.append(p);centers.append(pos)
            corners.append(footprint_corners(pos,o["heading_xy"],g["d_m"]) if o else None)
        out[graph]=dict(score=primary,W=W,M=M,S=S,times=times,utc=utc,grid=M[:,:grid.size].reshape(-1,grid.rows,grid.cols),
                        prefixes=prefixes,centers=np.asarray(centers),corners=corners,
                        trajectory_id=data["trajectory_id"],run_id=arm["id"],overshoot=raw["budget_overshoot_s"])
    a,b=out[4],out[8];close(a["times"],b["times"],"Paired physical clock differs")
    close(a["grid"][0],b["grid"][0],"Paired CST maps differ")
    delta=a["S"]-b["S"];gain=float(delta[1:].sum());early=float(delta[1:17].sum())
    close(gain,a["score"]["J"]-b["score"]["J"],"Integrated J gain differs")
    close([early,early/gain],[case_cfg["gain16"],case_cfg["gain16_share"]],"Early contribution differs")
    return out,dict(seed=case["seed"],instance=instance,date=case["lkp_utc"][:10],
                    gain_percent=100*relative_gain(a["score"]["J"],b["score"]["J"]),
                    early_J_gain=early,total_J_gain=gain,early_share=early/gain,
                    arms={str(graph):dict(run_id=r["run_id"],J=r["score"]["J"],Pd=r["score"]["pd_final"],
                        Pd16=float(1-r["S"][16]),final_xy=r["score"]["final_xy"],
                        last_edge_partial=r["score"]["last_edge_partial"],
                        H2_recorded_overshoot_s=r["overshoot"]) for graph,r in out.items()})


def g13_data(cfg):
    hashes=checked_reports(cfg,"G13a")
    summary,protocol,_,_=validate_h2(cfg)
    paths={REPO/n for n in hashes}
    cases={};qa=[]
    for c in cfg["g13a"]["cases"]:
        data,report=load_route_pair(cfg,c,protocol,summary,paths)
        cases[c["seed"]]=data;qa.append(report)
    require(sorted(cases)==cfg["g13a"]["seed_list"],"Missing selected seeds")
    return cases,dict(status="passed",figure="G13a",source="H2_valid_historical_reconstruction",
                      original_budget="H30; shared S30 separately; original H2 overshoot policy",
                      cases=qa,report_git_blob_checks=hashes),paths


def g14_data(cfg):
    checks=checked_reports(cfg,"G14a")
    _,_,h2seeds,h2dates=validate_h2(cfg)
    root=REPO/cfg["h4_report"];summary=g1.read(root/"summary.json")
    d=summary["decision"];thr=cfg["g14a"]["h4_threshold"]
    require(d["valid"] and d["status"]==cfg["g14a"]["h4_status"]
            and d["valid_E30"]==108 and d["valid_S30"]==12 and not d["primary_pass"]
            and summary["formal_optimality_certificate"] is False,"H4 validity or decision differs")
    runs=read_csv(root/"runs.csv");formal=[r for r in runs if r["stage"]=="E30"]
    require(len(runs)==120 and len(formal)==108 and len([r for r in runs if r["stage"]=="S30"])==12,
            "H4 matrix differs")
    require(all(r["status"]=="valid" and r["eligible"]=="True" and not r["watchdog"]
                and float(r["algorithm_wall_s"])<=30 and float(r["seconds"])==30
                and r["footprint"]=="heading_square" and int(r["connectivity"])==8 for r in formal),
            "H4 invalid or non-comparable E30")
    groups=defaultdict(list)
    for r in formal:groups[(r["instance"],r["method"])].append(r)
    require(len(groups)==36,"H4 group count differs")
    pairs=read_csv(root/"seed_pairs.csv");dates_csv=read_csv(root/"date_pairs.csv")
    require(len(pairs)==36 and len(dates_csv)==18,"H4 pair matrix differs")
    by_date=defaultdict(list);seed_rows=[]
    for r in pairs:
        require(r["status"]=="valid" and r["pair"] in PAIR_NAMES
                and r["pair"]==r["arm"]+"_vs_"+r["baseline"],"H4 seed pair differs")
        a,b=representative(groups[(r["instance"],r["arm"])]),representative(groups[(r["instance"],r["baseline"])])
        require(a["run_id"]==r["arm_run"] and b["run_id"]==r["baseline_run"]
                and a["seed"]==b["seed"]==r["seed"] and a["date"]==b["date"]==r["date"]
                and a["block_id"]==b["block_id"]==r["block_id"]
                and a["particle_sha256"]==b["particle_sha256"],"H4 pair identity differs")
        aj,bj,ap,bp=map(float,(a["J"],b["J"],a["Pd"],b["Pd"]))
        close([aj,bj,ap,bp],[float(r[x]) for x in ("arm_J","baseline_J","arm_Pd","baseline_Pd")],"H4 representative score differs")
        gain=relative_gain(bj,aj)
        close(gain,float(r["gamma"]),"H4 seed gain differs")
        close(100*(ap-bp),float(r["delta_Pd_pp"]),"H4 Pd difference differs")
        row=dict(batch="H4",site=r["site"],date=r["date"],block_id=r["block_id"],instance=r["instance"],
                 seed=int(r["seed"]),pair=r["pair"],gain=gain,decision_gain=gain,baseline_J=bj,arm_J=aj,
                 baseline_Pd=bp,arm_Pd=ap,baseline_run=b["run_id"],arm_run=a["run_id"])
        by_date[(r["block_id"],r["pair"])].append(row);seed_rows.append(row)
    dates=[]
    originals={(r["block_id"],r["pair"]):r for r in dates_csv}
    summary_dates={(r["block_id"],r["pair"]):r for r in summary["date_pairs"]}
    require(len(by_date)==len(originals)==len(summary_dates)==18,"H4 date completeness differs")
    for key,rr in sorted(by_date.items()):
        gain=two_seed_median(rr);r=originals[key];s=summary_dates[key]
        close([gain,gain],[float(r["relative_gain"]),s["relative_gain"]],"H4 date median differs")
        passes=gain>=thr
        require(passes==(r["passes_J"]=="True")==s["passes_J"]
                and int(r["complete_seeds"])==2,"H4 date flag differs")
        dates.append(dict(batch="H4",site=rr[0]["site"],date=rr[0]["date"],block_id=key[0],
                          pair=key[1],gain=gain,decision_gain=gain,passes=passes,
                          seeds=" ".join(str(r["seed"]) for r in sorted(rr,key=lambda r:r["seed"]))))
    primary=[r for r in dates if r["pair"]=="Gated_vs_C0"]
    inc=[r for r in dates if r["pair"]=="Gated_vs_Lazy"]
    require(len(primary)==len(inc)==6 and sum(r["passes"] for r in primary)==d["primary_date_wins"]==2
            and sum(r["passes"] for r in inc)==d["incremental_date_wins"]==1
            and all(sum(r["passes"] for r in primary if r["site"]==s)==1 for s in SITES),
            "H4 gate counts differ")
    return h2seeds+seed_rows,h2dates+dates,dict(status="passed",figure="G14a",
        report_git_blob_checks=checks,H2=dict(status=cfg["g14a"]["h2_status"],dates=6,
        heading_wins=6,threshold=cfg["g14a"]["h2_threshold"],valid_H30=144),
        H4=dict(status=d["status"],dates=6,primary_wins=2,incremental_wins=1,
        threshold=thr,valid_E30=108,primary_pass=False,required_primary_wins=4,
        required_per_region=2,actual_per_region=1)),{REPO/n for n in checks}


def map_limits(cfg,cases,view):
    g=cfg["g13a"];d=g["d_m"];hx=g["cols"]*d/2;hy=g["rows"]*d/2
    pts=[]
    for arms in cases.values():
        for r in arms.values():
            if view=="focus":
                y,x=np.nonzero(np.any(r["grid"]>0,axis=0));l=-hx+x*d;top=hy-y*d
                pts.extend([np.column_stack([l,top-d]),np.column_stack([l+d,top])])
            pts.extend([r["prefixes"][-1],*[x for x in r["corners"] if x is not None]])
    if view=="full":pts.append(np.asarray([[-hx,-hy],[hx,hy]]))
    xy=np.vstack(pts);lo,hi=xy.min(axis=0),xy.max(axis=0);c=(lo+hi)/2;r=max(hi-lo)/2+d*.45
    return (float(c[0]-r),float(c[0]+r)),(float(c[1]-r),float(c[1]+r))


def build_g13(cfg,cases,qa,lang,view,tick,bold):
    zh=lang=="zh";tr=lambda a,b:a if zh else b
    g=cfg["g13a"];d=g["d_m"];hx=g["cols"]*d/2;hy=g["rows"]*d/2
    xedges=np.linspace(-hx,hx,g["cols"]+1);yedges=np.linspace(-hy,hy,g["rows"]+1)
    xlim,ylim=map_limits(cfg,cases,view)
    # Same color limits across both seeds, both methods AND both exported times.
    vmax=max(float(r["grid"][g["snapshot_ticks"]].max()*100) for a in cases.values() for r in a.values())
    require(vmax>0,"Empty probability scale")
    norm=Normalize(0,vmax);cmap=LinearSegmentedColormap.from_list("paired_mass",["#FFFFFF","#EAF3F6","#BCD7E1","#78AAB9","#316B88"])
    fig=plt.figure(figsize=(g["width_mm"]/25.4,g["height_mm"]/25.4))
    fig.text(.5,.984,tr(f"Lake Ontario | 2025-09-23 UTC | k={tick}, t={tick*9.26:.2f} s",
                       f"Lake Ontario | 23 Sep 2025 UTC | k={tick}, t={tick*9.26:.2f} s"),
             ha="center",va="top",fontsize=9)
    loc=[(.115,.665),(.585,.665),(.115,.355),(.585,.355)]
    for i,(seed,graph) in enumerate((s,c) for s in g["seed_list"] for c in (4,8)):
        r=cases[seed][graph];x,y=loc[i];ax=fig.add_axes([x,y,.35,.27])
        ax.set(xlim=xlim,ylim=ylim);ax.set_aspect("equal",adjustable="box")
        ax.xaxis.set_major_locator(MaxNLocator(4,prune="both"));ax.yaxis.set_major_locator(MaxNLocator(4,prune="both"))
        for axis in (ax.xaxis,ax.yaxis):
            f=ScalarFormatter(useOffset=False);f.set_scientific(False);axis.set_major_formatter(f)
        if i<2:ax.tick_params(labelbottom=False)
        else:ax.set_xlabel(tr("东向距离 (m)","East (m)"),labelpad=2)
        if i%2:ax.tick_params(labelleft=False)
        else:ax.set_ylabel(tr("北向距离 (m)","North (m)"),labelpad=2)
        ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
        mesh=ax.pcolormesh(xedges,yedges,r["grid"][tick,::-1]*100,cmap=cmap,norm=norm,
                          shading="flat",edgecolors="#DCE5EA",linewidth=.22,zorder=1)
        ax.add_patch(Rectangle((-hx,-hy),2*hx,2*hy,fill=False,edgecolor=C["muted"],lw=.65,ls="--",zorder=2))
        path=r["prefixes"][tick];xy=r["centers"]
        ax.plot(*path.T,color="white",lw=2.3,zorder=3)
        ax.plot(*path.T,color=COLORS[graph],lw=1.2,zorder=4)
        ax.scatter(*xy[1:tick+1].T,s=6,facecolor="white",edgecolor=COLORS[graph],linewidth=.4,zorder=5)
        ax.scatter(*xy[0],s=24,marker="D",facecolor="white",edgecolor=COLORS[graph],linewidth=1,zorder=7)
        ax.add_patch(Polygon(r["corners"][tick],closed=True,fill=False,edgecolor=C["gated"],lw=.8,ls="--",zorder=6))
        ax.scatter(*xy[tick],s=25,marker="x" if tick==g["K"] else "o",color=C["gated"],linewidth=1.2,zorder=8)
        pd=(1-r["S"][tick])*100;special=r["M"][tick,g["rows"]*g["cols"]:].sum()*100
        ax.set_title(f"({chr(97+i)}) seed {seed} · {METHODS[graph]}",loc="left",pad=12,
                     fontproperties=bold,fontsize=9)
        ax.text(0,1.006,tr(f"Pd {pd:.2f}% | 不可搜索质量 {special:.3f}%",
                            f"Pd {pd:.2f}% | unavailable {special:.3f}%"),
                transform=ax.transAxes,va="bottom",fontsize=7.6)
    handles=[Line2D([],[],color=COLORS[4],lw=1.3,label="C0-4"),
             Line2D([],[],color=COLORS[8],lw=1.3,label="C0-8"),
             Line2D([],[],marker="o",mfc="white",mec=C["c0_8"],ms=3.6,ls="none",label=tr("观测点","Observation")),
             Line2D([],[],marker="D",mfc="white",mec=C["c0_8"],ms=4.3,ls="none",label="CSP"),
             Line2D([],[],marker="x" if tick==g["K"] else "o",color=C["gated"],ms=4.5,ls="none",label=tr("仿真末点" if tick==g["K"] else "当前点","End at H" if tick==g["K"] else "Current point")),
             Line2D([],[],color=C["gated"],lw=.8,ls="--",label=tr("本次覆盖代理","Current footprint"))]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.298),ncol=3,frameon=False,
               columnspacing=1.6,handletextpad=.45,borderaxespad=0)
    ca=fig.add_axes([.23,.244,.54,.010]);cb=fig.colorbar(mesh,cax=ca,orientation="horizontal")
    cb.locator=MaxNLocator(nbins=4);cb.update_ticks();cb.ax.tick_params(labelsize=7.2,pad=1,length=2)
    cb.set_label(tr("每格未发现概率质量 (%)","Undetected probability mass per cell (%)"),size=8,labelpad=1.5)
    for i,seed in enumerate(g["seed_list"]):
        ax=fig.add_axes([.115+i*.465,.073,.35,.119]);a,b=cases[seed][4],cases[seed][8]
        t=a["times"]
        for graph,r in ((4,a),(8,b)):
            ax.plot(t,100*(1-r["S"]),color=COLORS[graph],ls="--" if graph==4 else "-",lw=1.25)
        ax.axvline(t[16],color=C["muted"],ls=":",lw=.8)
        ax.set_xlim(0,t[-1]);ax.set_ylim(0,103);ax.set_yticks([0,50,100])
        ax.set_xlabel(tr("物理时间 (s)","Physical time (s)"),labelpad=2)
        if i==0:ax.set_ylabel(tr("累计发现概率 (%)","Cumulative Pd (%)"),labelpad=2)
        else:ax.tick_params(labelleft=False)
        gain=100*relative_gain(a["score"]["J"],b["score"]["J"])
        ax.set_title(f"({chr(101+i)}) seed {seed} | J {gain:.2f}% ↓",loc="left",pad=3,fontproperties=bold,fontsize=8.6)
        ax.text(.97,.07,tr(f"J: {a['score']['J']:.3f} → {b['score']['J']:.3f}",
                          f"J: {a['score']['J']:.3f} to {b['score']['J']:.3f}"),
                transform=ax.transAxes,ha="right",va="bottom",fontsize=7.4)
        ax.grid(axis="y",color=C["grid"],lw=.45);ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    fig.text(.5,.012,tr("同一物理时刻、统一视野与色标；不可搜索质量另计，未重新归一化。",
                        "Common physical clock, extent and color scale; unavailable mass retained."),
             ha="center",va="bottom",fontsize=7.2)
    qa.update(view=view,xlim_m=xlim,ylim_m=ylim,color_scale_percent=[0,vmax],snapshot_ticks=g["snapshot_ticks"])
    return fig


def date_label(r):
    return ("Lake " if r["site"]=="lake_ontario" else "Hudson ")+r["date"][5:]


def split_h4_cases(cfg,dates,seeds):
    """Display-only partition of the full H4 results, never used for statistics."""
    g=cfg["g14a"]
    primary=[r for r in dates if r["batch"]=="H4" and r["pair"]=="Gated_vs_C0"]
    require(len(primary)==6 and len({r["block_id"] for r in primary})==6,
            "Display partition requires six complete primary dates")
    by_block={r["block_id"]:r for r in primary}
    pos_blocks,lim_blocks=g["positive_blocks"],g["limitation_blocks"]
    require(len(pos_blocks)==2 and len(lim_blocks)==4
            and set(pos_blocks).isdisjoint(lim_blocks)
            and set(pos_blocks)|set(lim_blocks)==set(by_block),"Display partition incomplete")
    positive=[by_block[b] for b in pos_blocks]
    limited=[by_block[b] for b in lim_blocks]
    require([r["date"] for r in positive]==g["positive_dates"]
            and all(r["passes"] is True for r in positive)
            and all(r["passes"] is False for r in limited),
            "Selected date identities or original threshold flags changed")
    for r in primary:
        require(sum(d["batch"]=="H4" and d["block_id"]==r["block_id"]
                    and d["pair"]=="Gated_vs_Lazy" for d in dates)==1,
                "Missing Lazy comparison")
    risk=sorted([r for r in seeds if r["batch"]=="H4" and r["pair"]=="Gated_vs_Lazy"
                 and 100*(r["arm_Pd"]-r["baseline_Pd"])<-.5],key=lambda r:r["seed"])
    require([r["seed"] for r in risk]==g["risk_seeds"],
            "Seed-level Pd risk set changed")
    close([100*(r["arm_Pd"]-r["baseline_Pd"]) for r in risk],
          [-1.503528,-.69264],"Frozen Pd risk values changed")
    return positive,limited,risk


def build_g14(cfg,dates,lang,bold,selected=False):
    zh=lang=="zh";tr=lambda a,b:a if zh else b
    g=cfg["g14a"];fig=plt.figure(figsize=(g["width_mm"]/25.4,g["height_mm"]/25.4))
    h2=sorted([r for r in dates if r["batch"]=="H2" and r["pair"]=="heading_square"],
              key=lambda r:(SITES.index(r["site"]),r["date"]))
    h4=sorted([r for r in dates if r["batch"]=="H4" and r["pair"]=="Gated_vs_C0"],
              key=lambda r:(SITES.index(r["site"]),r["date"]))
    if selected:
        h4=[r for block in g["positive_blocks"] for r in h4 if r["block_id"]==block]
        require(len(h4)==2,"Selected panel requires two validated dates")
    lookup={(r["batch"],r["block_id"],r["pair"]):r for r in dates}
    def panel(ax,rows,series,threshold,xlim,title,detail=False):
        h4_panel = rows[0]["batch"] == "H4"
        ypos=np.arange(len(rows));ax.set_yticks(ypos,[date_label(r) for r in rows]);ax.invert_yaxis()
        ax.set_xlim(*xlim);ax.set_ylim(len(rows)-.5,-.5)
        ax.axvline(0,color="#77838D",lw=.65,zorder=0)
        ax.axvline(threshold*100,color="#AD7939",ls="--",lw=.85,zorder=2.5)
        for i,r in enumerate(rows):
            if i%2==1:ax.axhspan(i-.5,i+.5,color="#F4F7F9",zorder=-2)
        for ii,(pair,color,marker) in enumerate(series):
            vals=[100*lookup[(r["batch"],r["block_id"],pair)]["gain"] for r in rows]
            yy=ypos+(-.21 if ii==0 else .21)
            ax.scatter(vals,yy,color=color,marker=marker,s=19,zorder=3,edgecolors=color,linewidths=.5)
            for v,y in zip(vals,yy,strict=True):
                # exact labels keep zeros and very small gains visible;
                # negative values remain signed.
                label = f"{v:.4f}" if h4_panel else f"{v:.2f}"
                left = h4_panel and v <= 0.02
                ax.annotate(label, (v,y), xytext=(-4 if left else 4,0), textcoords="offset points",
                            ha="right" if left else "left", va="center", fontsize=7.1, color="black")
        ax.set_xlabel(tr("J 相对改善 (%)","Relative J improvement (%)"),labelpad=2)
        ax.set_title(title,loc="left",fontproperties=bold,fontsize=9,pad=6)
        ax.grid(axis="x",color=C["grid"],lw=.45,zorder=-1)
        ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
        ax.tick_params(axis="y",length=0,pad=3)
    ax=fig.add_axes([.24,.685,.70,.205])
    s2=[("heading_square",C["c0_8"],"o"),("axis_square","#8BA3B6","s")]
    panel(ax,h2,s2,g["h2_threshold"],(-.35,14.6),
        tr("(a) H2 多方向搜索：全部6个日期","(a) H2: all six dates"))
    # Same six-date result above; detail is a linear-axis inset panel, not a new dataset.
    detail=[r for r in h2 if r["block_id"]!="lake_h2_d3"]
    ax=fig.add_axes([.24,.378,.70,.184])
    panel(ax,detail,s2,g["h2_threshold"],(0,1.95),
        tr("(b) H2 局部放大：其余5个日期","(b) H2 detail: other five dates"))
    handles=[Line2D([],[],marker="o",color=C["c0_8"],ls="none",label=tr("航向覆盖（主）","Heading (primary)"),ms=4),
             Line2D([],[],marker="s",color="#8BA3B6",ls="none",label=tr("轴对齐覆盖","Axis-aligned"),ms=4),
             Line2D([],[],color="#AD7939",ls="--",lw=.85,label=tr("主门槛 0.5%","Primary threshold 0.5%"))]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.58,.975),frameon=False,ncol=3,
               columnspacing=1.0,handletextpad=.4,fontsize=7.4)
    fig.text(.24,.617,tr("航向覆盖：6/6 日期达到 0.5%（原 H2 筛选通过）",
                         "Heading: 6/6 dates reach 0.5% (H2 screen passed)"),fontsize=8)
    ax=fig.add_axes([.24,.145,.70,.128] if selected else [.24,.075,.70,.198])
    s4=[("Gated_vs_C0",C["gated"],"o"),("Gated_vs_Lazy",C["lazy"],"s")]
    title=(tr("(c) H4 典型收益案例（事后选例）","(c) H4 selected positive cases (post hoc)")
           if selected else tr("(c) H4 自适应求解：全部6个日期","(c) H4: all six dates"))
    panel(ax,h4,s4,g["h4_threshold"],(-.48,2.98),title)
    handles=[Line2D([],[],marker="o",color=C["gated"],ls="none",label="Gated vs C0",ms=4),
             Line2D([],[],marker="s",color=C["lazy"],ls="none",label="Gated vs Lazy",ms=4),
             Line2D([],[],color="#AD7939",ls="--",lw=.85,label=tr("门槛 0.1%","Threshold 0.1%"))]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.57,.332),frameon=False,ncol=3,
               columnspacing=1.1,handletextpad=.4,fontsize=7.4)
    if selected:
        fig.text(.5,.045,tr("仅展示相对 C0 达标的2个日期；其余案例另图展示。",
                            "Only the two qualifying dates vs C0; limitations shown separately."),
                 ha="center",va="bottom",fontsize=7.8)
        fig.text(.5,.016,tr("完整 H4：2/6 达标，未通过预设总体筛选。",
                            "Full H4: 2/6 qualify; overall screen not passed."),
                 ha="center",va="bottom",fontsize=7.8)
    else:
        fig.text(.5,.016,tr("H4 主比较 2/6，未通过预设门槛；相对 Lazy 为 1/6，包含负收益。",
                            "H4 primary: 2/6, screen failed; vs Lazy: 1/6, including regression."),
                 ha="center",va="bottom",fontsize=7.8)
    return fig


def build_h4_cases(cfg,dates,rows,risk,lang,bold,limited=False):
    """Independent compact H4 figures for the results and limitations sections."""
    zh=lang=="zh";tr=lambda a,b:a if zh else b
    fig=plt.figure(figsize=(170/25.4,(127 if limited else 79)/25.4))
    title=(tr("(a) 未达到相对 C0 改善门槛的4个日期",
              "(a) Four dates below the primary gain threshold") if limited
           else tr("H4 典型收益案例（事后选例）","H4 positive cases (post hoc selection)"))
    lookup={(r["block_id"],r["pair"]):r for r in dates if r["batch"]=="H4"}
    ax=fig.add_axes([.225,.535,.725,.292] if limited else [.225,.30,.725,.445])
    y=np.arange(len(rows))
    ax.set_yticks(y,[date_label(r) for r in rows])
    ax.set_ylim(len(rows)-.5,-.5)
    ax.set_xlim((-.19,.21) if limited else (-.30,3.0))
    ax.axvline(0,color="#77838D",lw=.75,zorder=0)
    ax.axvline(cfg["g14a"]["h4_threshold"]*100,color="#AD7939",ls="--",lw=.85,zorder=2.5)
    for i in range(len(rows)):
        if i%2:ax.axhspan(i-.5,i+.5,color="#F4F7F9",zorder=-2)
    pairs=[("Gated_vs_C0",C["gated"],"o"),("Gated_vs_Lazy",C["lazy"],"s")]
    for i,(pair,color,marker) in enumerate(pairs):
        vals=[100*lookup[(r["block_id"],pair)]["gain"] for r in rows]
        yy=y+(-.18 if i==0 else .18)
        ax.scatter(vals,yy,color=color,marker=marker,s=28,zorder=3,linewidths=.5)
        for v,j in zip(vals,yy,strict=True):
            left = not limited and v <= 0.02
            ax.annotate(f"{v:.4f}", (v,j), xytext=(-5 if left else 5,0), textcoords="offset points",
                        ha="right" if left else "left", va="center", fontsize=8, color="black")
    ax.set_title(title,loc="left",fontproperties=bold,fontsize=9.4,pad=6)
    ax.set_xlabel(tr("J 相对改善 (%)","Relative J improvement (%)"),labelpad=2)
    ax.grid(axis="x",color=C["grid"],lw=.45,zorder=-1)
    ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    ax.tick_params(axis="y",length=0,pad=4)
    handles=[Line2D([],[],marker="o",color=C["gated"],ls="none",label="Gated vs C0",ms=4.5),
             Line2D([],[],marker="s",color=C["lazy"],ls="none",label="Gated vs Lazy",ms=4.5),
             Line2D([],[],color="#AD7939",ls="--",lw=.85,label=tr("门槛 0.1%","Threshold 0.1%"))]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.58,.985),
               frameon=False,ncol=3,columnspacing=1.4,handletextpad=.45,fontsize=8)
    if limited:
        bx=fig.add_axes([.225,.155,.725,.225])
        yy=np.arange(len(risk));vals=[100*(r["arm_Pd"]-r["baseline_Pd"]) for r in risk]
        bx.barh(yy,vals,height=.38,color=C["lazy"],edgecolor=C["lazy"],alpha=.9)
        bx.axvline(0,color="#77838D",lw=.75)
        bx.axvline(-.5,color="#AD7939",lw=.85,ls="--")
        bx.set_xlim(-1.95,.15);bx.set_ylim(len(risk)-.5,-.5)
        bx.set_yticks(yy,[f"seed {r['seed']}" for r in risk])
        for v,y0 in zip(vals,yy,strict=True):
            bx.annotate(f"{v:.4f}",(v,y0),xytext=(-5,0),textcoords="offset points",
                        ha="right",va="center",fontsize=8)
        bx.set_title(tr("(b) 相对 Lazy 的单实例终点发现概率风险",
                        "(b) Seed-level terminal Pd risks vs Lazy"),
                     loc="left",fontproperties=bold,fontsize=9.4,pad=5)
        bx.set_xlabel(tr("终点 Pd 差值 (百分点)","Terminal Pd difference (percentage points)"),labelpad=2)
        bx.grid(axis="x",color=C["grid"],lw=.45);bx.set_axisbelow(True)
        bx.spines["top"].set_visible(False);bx.spines["right"].set_visible(False)
        bx.tick_params(axis="y",length=0,pad=4)
        fig.text(.5,.016,tr("完整 H4 主比较仅2/6日期达标；(b)含正例日期中的5402。",
                            "Full H4: 2/6 primary dates qualify; (b) includes seed 5402 from a positive date."),
                 ha="center",va="bottom",fontsize=7.5)
    else:
        fig.text(.5,.095,tr("完整 H4 中相对 C0 达标的2/6日期；其余4日期另图。",
                            "Two of six H4 dates qualify vs C0; other four shown separately."),
                 ha="center",va="bottom",fontsize=7.5)
        fig.text(.5,.035,tr("原总体筛选未通过；本图仅用于典型收益分析。",
                            "Overall screen not passed; selected case illustration only."),
                 ha="center",va="bottom",fontsize=7.5)
    return fig


def build_g14_single(cfg, dates, lang, bold, batch):
    """One compact paired comparison per experiment, with exact values by row."""
    zh = lang == "zh"
    tr = lambda a, b: a if zh else b
    h2 = batch == "H2"
    if h2:
        series = (
            ("heading_square", tr("航向覆盖", "Heading"), C["c0_8"], "o"),
            ("axis_square", tr("轴对齐", "Axis-aligned"), "#8BA3B6", "s"),
        )
        title = tr("H2  八邻接相对四邻接", "H2  Eight- vs four-connected search")
        conclusion = tr("航向覆盖 6/6 个日期达到 0.5% 门槛。",
                        "Heading coverage: 6/6 dates reach the 0.5% threshold.")
        xlim, xticks = (0, 13.5), [0, 3, 6, 9, 12]
    else:
        series = (
            ("Gated_vs_C0", tr("对 C0", "vs C0"), C["gated"], "o"),
            ("Gated_vs_Lazy", tr("对 Lazy", "vs Lazy"), C["lazy"], "s"),
        )
        title = tr("H4  FullGated 的日期级收益", "H4  Date-level gains of FullGated")
        conclusion = tr("对 C0 2/6 达标，总体筛选未通过。对 Lazy 1/6 达标。",
                        "Vs C0: 2/6 qualify, overall screen failed. Vs Lazy: 1/6.")
        xlim, xticks = (-.25, 2.65), [-.2, 0, .5, 1, 1.5, 2, 2.5]

    by_block = {(r["block_id"], r["pair"]): r for r in dates if r["batch"] == batch}
    rows = sorted(
        (r for r in by_block.values() if r["pair"] == series[0][0]),
        key=lambda r: (SITES.index(r["site"]), r["date"]),
    )
    require([r["site"] for r in rows] == [site for site in SITES for _ in range(3)],
            f"{batch} requires three dates per region")
    gains = [[100 * by_block[(r["block_id"], pair)]["gain"] for r in rows]
             for pair, *_ in series]
    threshold = 100 * cfg["g14a"][f"{batch.lower()}_threshold"]
    positions = np.asarray([0, 1, 2, 3.5, 4.5, 5.5])
    fig = plt.figure(figsize=(cfg["g14a"]["width_mm"] / 25.4, 90 / 25.4))
    left, bottom, width, height = .265, .224, .467, .516
    ax = fig.add_axes([left, bottom, width, height])
    ax.set(xlim=xlim, ylim=(6.06, -.55), xticks=xticks, yticks=[])
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=C["grid"], lw=.45)
    for spine in ("left", "top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color("#8A969F")
    ax.set_xlabel(tr("J 相对改善 (%)", "Relative J improvement (%)"), labelpad=3)
    ax.axvline(0, color="#87939D", lw=.65)
    gate_color = "#AD7939"
    ax.axvline(threshold, color=gate_color, lw=.95, ls="--", zorder=2)
    ax.annotate(tr(f"{threshold:g}% 门槛", f"{threshold:g}% threshold"),
                (threshold, 1), xycoords=ax.get_xaxis_transform(),
                xytext=(4, 3), textcoords="offset points", ha="left", va="bottom",
                fontsize=7.7)

    fig.text(.045, .962, title, ha="left", va="top", fontproperties=bold, fontsize=10.5)
    header_y = .84
    site_x, day_x = .045, .177
    fig.text(site_x, header_y, tr("地区", "Region"), va="center", fontproperties=bold, fontsize=8)
    fig.text(day_x, header_y, tr("日期", "Date"), va="center", fontproperties=bold, fontsize=8)
    fig.add_artist(Line2D([.045, .962], [.785, .785], transform=fig.transFigure,
                          color="#BDC8CF", lw=.6))
    guide = ax.get_yaxis_transform()

    def col(figure_x):
        return (figure_x - left) / width

    ax.plot([col(.045), col(.962)], [2.75, 2.75], transform=guide, clip_on=False,
            color="#D4DFE5", lw=.65)
    sites = (tr("安大略湖", "Lake Ontario"), tr("哈德逊湾", "Hudson Bay"))
    for name, y in zip(sites, (1, 4.5), strict=True):
        ax.text(col(site_x), y, name, transform=guide, va="center", fontsize=8.1)
    for row, y in zip(rows, positions, strict=True):
        ax.text(col(day_x), y, row["date"][5:], transform=guide, va="center", fontsize=8.2)

    for x, offset, (_, label, color, marker), values in zip(
            (.817, .933), (-.147, .147), series, gains, strict=True):
        fig.add_artist(Line2D([x - .047], [header_y], transform=fig.transFigure,
                              marker=marker, ms=4.3, color=color, ls="none"))
        fig.text(x, header_y, label, ha="center", va="center", fontproperties=bold, fontsize=8)
        ax.scatter(values, positions + offset, color=color, marker=marker, s=23,
                   edgecolors="white", linewidths=.35, zorder=4)
        for value, y in zip(values, positions, strict=True):
            ax.text(col(x), y, f"{value:.4f}%", transform=guide,
                    ha="center", va="center", fontsize=8.2)

    fig.text(.045, .045, conclusion, ha="left", va="bottom", fontsize=8.2)
    return fig


def csv_out(path,rows):
    require(len(rows)>0,"No rows to export")
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)


def outputs_g13(tmp,cases,qa):
    rows=[]; arrays={}
    for seed,arms in cases.items():
        for graph,r in arms.items():
            prefix=f"s{seed}_c{graph}"
            for key in ("W","M","S","times","utc","trajectory_id"):
                arrays[prefix+"_"+key]=r[key]
            n=r["grid"].shape[1]*r["grid"].shape[2]
            for k,t in enumerate(r["times"]):
                row=dict(seed=seed,connectivity=graph,run_id=r["run_id"],tick=k,time_s=float(t),
                         utc=str(r["utc"][k]),S=float(r["S"][k]),Pd=float(np.clip(1-r["S"][k],0,1)),
                         J_prefix=float(r["S"][1:k+1].sum()),searchable_mass=float(r["M"][k,:n].sum()),
                         aircraft_x_m=float(r["centers"][k,0]),aircraft_y_m=float(r["centers"][k,1]))
                row.update({name:float(r["M"][k,n+i]) for i,name in enumerate(SPECIAL_NAMES)})
                rows.append(row)
    csv_out(tmp/"timeline.csv",rows)
    np.savez_compressed(tmp/"reconstructed_mass.npz",**arrays)
    csv_out(tmp/"case_comparison.csv",[dict(seed=r["seed"],instance=r["instance"],
        J4=r["arms"]["4"]["J"],J8=r["arms"]["8"]["J"],Pd4=r["arms"]["4"]["Pd"],Pd8=r["arms"]["8"]["Pd"],
        gain_percent=r["gain_percent"],early_J_gain=r["early_J_gain"],early_share=r["early_share"]) for r in qa["cases"]])


CAP13="""# G13a 题注草稿

真实历史环境下四邻接与八邻接概率搜索航迹的对比。每行对应 Lake Ontario 2025-09-23 的一个固定粒子实例（3301、3302），左、右分别为 C0-4、C0-8 的原 H2 H30 中位 J 代表路线。在相同物理时间处展示未归一化的格网未发现概率质量及截至该时刻的规划前缀；橙色虚线表示该次观测的航向方形几何探测代理。底部曲线为各代表路线在完整共同观测时钟上的累计发现概率，点划竖线标记第16次观测。k16 版用于分析前段收益，k49 版用于展示完整航迹。每幅图使用相同物理航时、观测时钟、粒子输入（同 seed）、共享 S30 和覆盖代理。各图保持统一坐标及线性色标，不可搜索质量单列。

两例来自 H2 改善最大的 Lake 日期，仅用于定性机制解释，不代表全部日期。H2 六日期完整结果见 G14a。J 是主目标，Pd 是对应路线终点概率；非实际发现事件。原 H2 H30 预算及原有效性规则，S30 生成另计；不声称 H4 严格外层30秒交付。不存在返航、实机转弯或相机标定的额外验证。
"""
CAP14="""# G14a 题注草稿

不同历史日期下的累计未发现质量相对改善。（a）H2 同一物理模型及 C0 基础求解内八邻接相对于四邻接的六日期结果，航向覆盖为预注册主比较，轴对齐覆盖为敏感性分析；（b）H2 除 Lake 09-23 外五个日期的线性局部放大（与a为同一数据，不重复统计）；（c）H4 FullGated 相对 C0 与 Lazy 的六日期结果。相对改善定义为 (J_ref-J_method)/J_ref，每日期取两个粒子 seed 的配对相对改善中位数，每 seed 的路线由三次重复中位 J 确定。零及负收益完整保留。H2 主门槛0.5%，6/6日期达标；H4 主门槛0.1%，2/6日期达标（原要求至少4/6且各地区2/3），总体筛选未通过；相对 Lazy 仅1/6达标。两批实验各自独立，不拼接性能排名，不作统计显著性或所有海况普遍收益声明。图为真实历史环境重建仿真。
"""


CAP14_SELECTED="""# G14a 正文精选组合版题注

不同历史日期下的累计未发现质量相对改善及典型收益案例。（a）H2 八邻接相对四邻接的完整六日期对比；（b）H2 其余五个较小收益日期的线性局部放大；（c）H4 中相对 C0 达到预设单日期改善门槛的两个典型案例（Lake 2025-08-19、Hudson 2025-08-22），同时列出相对 Lazy 的收益。子图(c)为事后选例，不是全体日期。完整H4相对C0仅2/6日期达到0.1%，原总体筛选未通过。其余日期和单实例风险见 G14a_H4_limitations，完整六日期见 G14a_date_level_gain。每日期由两个seed配对相对J改善的中位数计算，每seed采用三次中位J对应路线。两批实验分别评价。
"""

CAP14_POSITIVE="""# H4 典型收益案例题注

H4 自适应搜索优化方法在两个典型改善日期的相对 J 收益。Lake Ontario 2025-08-19 与 Hudson Bay 2025-08-22 为完整六日期中相对 C0 达到0.1%预设单日期门槛的两个日期，属于事后选例。Lake 对 Lazy 持平，Hudson 对 Lazy 改善2.3458%。每日期为两个粒子seed配对相对改善中位数，三次重复按中位J确定代表路线。完整H4主比较仅2/6达标、总体筛选未通过；其余日期及单seed风险另图说明。该图用于解释局部收益，不代表总体性能。
"""

CAP14_LIMITATIONS="""# H4 局限性分析题注

H4 自适应搜索优化方法的收益局限与终点概率权衡。（a）相对 C0 未达到0.1%预设单日期改善门槛的四个日期（Lake 07-29、10-07，Hudson 08-29、10-10），保留相对 C0 和 Lazy 的持平、微小改善及负收益；（b）完整 H4 中相对 Lazy 的终点发现概率降幅超过0.5个百分点的两个粒子实例（5402、5601），虚线为−0.5个百分点风险界限。5402 属于正向日期 Hudson 08-22，说明日期级收益不能排除单实例风险。日期级和seed级指标分开，均为同路线配对计算。完整H4主比较2/6达标，未通过预设总体筛选；全部六日期见 G14a_date_level_gain。并非真实发现事件。
"""


CAP14_H2_SINGLE = """# H2 六日期四／八邻接对照

在固定物理模型和 C0 求解框架下，展示八邻接相对四邻接的日期级 J 改善率。航向覆盖为预注册主比较，轴对齐覆盖用于敏感性分析。右侧列出与点位对应的数值。每日期取两个粒子 seed 的相对改善中位数，种子路线按三次运行的中位 J 选定。航向覆盖 6/6 个日期达到 0.5% 门槛。数据来自历史环境重建仿真。
"""

CAP14_H4_SINGLE = """# H4 六日期 FullGated 对照

展示 FullGated 分别相对 C0 与 Lazy 的日期级 J 改善率。每日期取两个粒子 seed 的相对改善中位数，种子路线按三次运行的中位 J 选定。相对 C0 有 2/6 个日期达到 0.1%，总体筛选未通过。相对 Lazy 有 1/6 个日期达到 0.1%。单实例终点发现概率风险见独立局限性图。数据来自历史环境重建仿真。
"""


def fingerprint(path):
    data=Path(path).read_bytes()
    r={"sha256_bytes":hashlib.sha256(data).hexdigest()}
    if Path(path).suffix in (".py",".json",".md",".csv"):
        r["sha256_lf"]=hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest()
    return r


def save_figure(fig,folder,stem,dpi):
    fig.canvas.draw()
    for ext in ("pdf","svg","png"):
        fig.savefig(folder/(stem+"."+ext),dpi=dpi,facecolor="white")


def produce(cfg,figure,args):
    if figure=="G13a":
        cases,qa,paths=g13_data(cfg)
    else:
        seeds,dates,qa,paths=g14_data(cfg)
        positive,limited,risk=split_h4_cases(cfg,dates,seeds)
        qa["display_partition"]=dict(identity=cfg["g14a"]["display_identity"],
            positive_blocks=[r["block_id"] for r in positive],
            limitation_blocks=[r["block_id"] for r in limited],
            risk_seeds=[dict(seed=r["seed"],delta_Pd_pp=100*(r["arm_Pd"]-r["baseline_Pd"])) for r in risk],
            selection_after_evaluation=True,total_dates=6,primary_wins=2,all_rows_retained=True)
    print(json.dumps(qa,ensure_ascii=False,indent=2),flush=True)
    if args.check:
        print(f"PASS: {figure}; no images generated.",flush=True);return
    dest=FIG_ROOT/"01_data_driven"/figure/args.version
    require(not dest.exists(),"Output exists; choose a new --version")
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix=".render_",dir=dest.parent));fig=None
    font=configure(args.lang,args.font);heading=heading_family(font,args.lang)
    mpl.rcParams.update({"text.color":"black","axes.labelcolor":"black","xtick.color":"black","ytick.color":"black"})
    bold=FontProperties(family=heading,weight="bold")
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("error",message=r"Glyph .* missing from (font|current font)")
            if figure=="G13a":
                for tick in cfg["g13a"]["snapshot_ticks"]:
                    fig=build_g13(cfg,cases,qa,args.lang,args.view,tick,bold)
                    save_figure(fig,temp,f"G13a_trajectory_k{tick}",args.dpi)
                    plt.close(fig);fig=None
                outputs_g13(temp,cases,qa)
                (temp/"caption.md").write_text(CAP13,encoding="utf-8")
            elif args.g14a_layout == "single":
                for batch, caption in (("H2", CAP14_H2_SINGLE), ("H4", CAP14_H4_SINGLE)):
                    fig = build_g14_single(cfg, dates, args.lang, bold, batch)
                    save_figure(fig, temp, f"G14a_{batch}_single_panel", args.dpi)
                    plt.close(fig);fig=None
                    (temp / f"caption_{batch}_single.md").write_text(caption, encoding="utf-8")
            else:
                # Full companion + selected composite + standalone evidence groups.
                for selected,stem in ((False,"G14a_date_level_gain"),(True,"G14a_selected_cases")):
                    fig=build_g14(cfg,dates,args.lang,bold,selected=selected)
                    save_figure(fig,temp,stem,args.dpi)
                    plt.close(fig);fig=None
                for is_limited,rr,stem in ((False,positive,"G14a_H4_positive"),
                                           (True,limited,"G14a_H4_limitations")):
                    fig=build_h4_cases(cfg,dates,rr,risk,args.lang,bold,limited=is_limited)
                    save_figure(fig,temp,stem,args.dpi)
                    plt.close(fig);fig=None
                (temp/"caption.md").write_text(CAP14,encoding="utf-8")
                (temp/"caption_selected.md").write_text(CAP14_SELECTED,encoding="utf-8")
                (temp/"caption_positive.md").write_text(CAP14_POSITIVE,encoding="utf-8")
                (temp/"caption_limitations.md").write_text(CAP14_LIMITATIONS,encoding="utf-8")
        if figure == "G14a":
            csv_out(temp / "seed_pairs.csv", seeds)
            csv_out(temp / "date_comparison.csv", dates)
        (temp/"qa.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        paths.update([CONFIG,Path(__file__),HERE/"figure_replay.py",HERE/"figure_style.py",
                      HERE/"plot_g1_task_overview.py",HERE/"plot_g4b_probability_evolution.py",
                      HERE/"test_g13a_g14a.py"])
        prov=dict(figure=figure,evidence_commit=cfg["evidence_commit"],review_commit=cfg["review_commit"],
                  local_git_head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip(),
                  language=args.lang,body_font=font,heading_font=heading,dpi=args.dpi,
                  dependencies={k:importlib.metadata.version(k) for k in ("numpy","matplotlib","pyproj")},
                  sources={p.relative_to(REPO).as_posix():fingerprint(p) for p in sorted(paths)},
                  output_files={p.name:g1.sha(p) for p in temp.iterdir() if p.is_file()})
        if figure == "G14a":
            prov["layout"] = args.g14a_layout
        (temp/"provenance.json").write_text(json.dumps(prov,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        require(not dest.exists(),"Destination appeared during rendering");temp.rename(dest)
        print("Rendered",dest,flush=True)
    except BaseException:
        print("Unpublished diagnostic output:",temp,file=sys.stderr);raise
    finally:
        if fig is not None:plt.close(fig)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--figure",choices=("G13a","G14a","all"),default="all")
    ap.add_argument("--check",action="store_true")
    ap.add_argument("--lang",choices=("zh","en"),default="zh")
    ap.add_argument("--view",choices=("focus","full"),default="focus")
    ap.add_argument("--font")
    ap.add_argument("--g14a-layout", choices=("registered", "single"), default="registered")
    ap.add_argument("--dpi",type=int,default=600)
    ap.add_argument("--version",default="local_r1")
    args=ap.parse_args()
    require(300<=args.dpi<=1200,"Use 300–1200 dpi")
    require(args.version.startswith("local_") and Path(args.version).name==args.version
            and "\\" not in args.version and "/" not in args.version,"Use a fresh local_rN name")
    cfg=g1.read(CONFIG)
    require(cfg["schema"]==1,"Unknown plotting config")
    for figure in ("G13a","G14a") if args.figure=="all" else (args.figure,):
        produce(cfg,figure,args)


if __name__=="__main__":
    main()
