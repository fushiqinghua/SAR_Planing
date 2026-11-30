"""Read-only G16/G15a figures from the frozen H3/H4 archive.
One figure = one scientific message; no solver or drift generation.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
import importlib.metadata
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import warnings

import plot_g1_task_overview as g1
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator, ScalarFormatter
from figure_style import configure, PALETTE as C
from figure_replay import reconstruct, prefix_at, footprint_corners, require, close, SPECIAL_NAMES
from plot_g4b_probability_evolution import heading_family
from plot_g13a_g14a import read_csv, representative, check_text_blob, fingerprint, csv_out, relative_gain
from asar_repro.h2_inputs import load_h2_input
from asar_repro.physical_search import independent_replay

HERE=Path(__file__).resolve().parent
REPO=g1.REPO
ROOT=HERE.parent/"01_data_driven"
CONFIG=HERE/"g16_g15a_config.json"
TOL=1e-8
ARMS=("C0","Lazy","GateOnly","RescueOnly","FullGated")
FIXED=("single_global","three_global","three_quota")
GATED_COLOR=C["gated"]
BASE_COLOR=C["c0_8"]


def med(rows,key,divisor=1):
    vals=[float(r[key])/divisor for r in rows]
    require(vals and np.isfinite(vals).all(),f"Missing/invalid {key}")
    return float(statistics.median(vals))


def thirds(S0,S1):
    d=np.asarray(S0)-np.asarray(S1)
    require(d.shape==(61,),"Expected common 60 observations")
    return [float(d[i:j].sum()) for i,j in ((1,21),(21,41),(41,61))]


def first_positive(S):
    i=np.flatnonzero(1-np.asarray(S)>TOL)
    return int(i[0]) if len(i) else None


def resource_stats(rows,method,group):
    rep=representative(rows)
    return dict(group=group,method=method,representative_run=rep["run_id"],n=len(rows),
        J=float(rep["J"]),Pd=float(rep["Pd"]),OPEN=med(rows,"peak_open"),
        RSS_MiB=med(rows,"peak_rss_bytes",2**20),
        wall_s=med(rows,"algorithm_wall_s"),
        bounded_completion=sum(r["delivered_source"]=="bounded_completion" for r in rows))


def check_runs(rows,stage,count):
    require(len(rows)==count and len({r["run_id"] for r in rows})==count,
            "Run matrix incomplete or duplicate")
    for r in rows:
        require(r["stage"]==stage and r["status"]=="valid" and r["eligible"]=="True"
                and not r["watchdog"] and int(r["returncode"])==0
                and int(r["connectivity"])==8 and r["footprint"]=="heading_square"
                and float(r["seconds"])==30 and float(r["algorithm_wall_s"])<=30
                and r["replay"]=="fresh_original_and_independent_agree",
                f"Invalid frozen run {r['run_id']}")


def load_tables(cfg):
    # All historical report files are pinned to reviewed Git blobs. Only
    # text report line-ending differences are allowed; archived NPZ, route,
    # manifest and per-run record bytes are separately strict.
    checks={name:check_text_blob(REPO/name,digest) for name,digest in cfg["files"].items()}
    abl=read_csv(REPO/cfg["abl_report"]/"runs.csv")
    all_h4=read_csv(REPO/cfg["h4_report"]/"runs.csv")
    h4=[r for r in all_h4 if r["stage"]=="E30"]
    require(len(all_h4)==120 and len([r for r in all_h4 if r["stage"]=="S30"])==12,"H4 matrix differs")
    check_runs(abl,"ABL",75);check_runs(h4,"E30",108)
    absum=g1.read(REPO/cfg["abl_report"]/"summary.json")
    h4sum=g1.read(REPO/cfg["h4_report"]/"summary.json")
    require(absum["decision"]["valid_runs"]==75 and absum["decision"]["status"]=="ablation_complete"
            and h4sum["decision"]["status"]=="h4_no_transfer"
            and h4sum["decision"]["valid_E30"]==108
            and h4sum["decision"]["primary_date_wins"]==2,"Archived decision differs")
    groups=defaultdict(list)
    for r in abl:groups[(int(r["seed"]),r["method"])].append(r)
    require(set(groups)=={(s,m) for s in (3401,4401,4402,4501,4601) for m in ARMS},
            "Five-arm matrix differs")
    abstats=[resource_stats(groups[(s,m)],m,s) for s in (3401,4401,4402,4501,4601) for m in ARMS]
    h4stats=[]
    for m in ("C0","Lazy","Gated"):
        rr=[r for r in h4 if r["method"]==m]
        require(len(rr)==36 and len({r["instance"] for r in rr})==12,"H4 method group differs")
        h4stats.append(dict(group="H4_E30",method=m,n=36,OPEN=med(rr,"peak_open"),
            RSS_MiB=med(rr,"peak_rss_bytes",2**20),wall_s=med(rr,"algorithm_wall_s"),
            improvements=sum(r["accepted"]=="True" for r in rr)))
    close([r["RSS_MiB"] for r in h4stats],[258.59375,397.412109375,384.9140625],"H4 RSS medians")
    close([r["OPEN"] for r in h4stats],[29418,53678,52538],"H4 OPEN medians")
    f=read_csv(REPO/cfg["diagnostic"]/"fixed_work.csv")
    require(len(f)==45 and all(r["exact_work"]=="True" for r in f),"Fixed-work matrix differs")
    fstats=[]
    for m in FIXED:
        rr=[r for r in f if r["seed"]=="4501" and r["mode"]==m]
        require(len(rr)==3 and {r["rep"] for r in rr}=={"0","1","2"}
                and all(int(r["expanded"])==32768 and int(r["checkpoint"])==1024
                        and r["stop"]=="max_expansions" for r in rr),"Fixed-work control changed")
        fstats.append(dict(group="4501_fixed_work",method=m,n=3,
            OPEN=med(rr,"peak_open"),RSS_MiB=med(rr,"rss_peak_mib"),
            J=med(rr,"J"),Pd=med(rr,"Pd"),expanded=32768,checkpoint=1024,
            reserved_pops=med(rr,"reserved_pops")))
    close([r["OPEN"] for r in fstats],[1974,1974,44033],"Fixed-work OPEN differs")
    close([r["RSS_MiB"] for r in fstats],[104.14453125,104.5078125,352.75390625],"Fixed-work RSS differs")
    a45=[r for r in abstats if r["group"]==4501];a46=[r for r in abstats if r["group"]==4601]
    close([r["J"] for r in a45],[55.655905440000026]*5,"4501 quality not equal")
    close([r["Pd"] for r in a45],[.19140700799999988]*5,"4501 Pd not equal")
    close([r["OPEN"] for r in a45],[1987,49262,1987,1987,1987],"4501 OPEN differs")
    close([r["RSS_MiB"] for r in a45],[106.21875,381.74609375,106.3671875,106.515625,106.5546875],"4501 RSS differs")
    close([r["J"] for r in a46],[56.465312688000026]*3+[55.196889792]*2,"4601 ablation J differs")
    close([r["Pd"] for r in a46],[.16636651199999997]*3+[.23017550399999998]*2,"4601 ablation Pd differs")
    require([r["bounded_completion"] for r in a46]==[0,0,0,3,3],"4601 delivered source differs")
    capacity=read_csv(REPO/cfg["diagnostic"]/"capacity_4601.csv")
    require(len(capacity)==2,"Capacity diagnostic must preserve both attempts")
    late=next(r for r in capacity if r["mode"]=="C0_capacity")
    timely=next(r for r in capacity if r["mode"]=="C0_capacity_reserve")
    require(late["outer_disposition"]=="returned_after_deadline" and late["outer_budget_met"]=="False"
            and timely["outer_disposition"]=="accepted" and timely["outer_budget_met"]=="True",
            "120s diagnostic delivery identities differ")
    close(float(timely["J"]),55.191382368000006,"120s accepted J")
    return dict(abl=abl,h4=h4,all_h4=all_h4,abstats=abstats,h4stats=h4stats,fstats=fstats,
                fixed_rows=f,capacity=capacity,checks=checks)


def load_case(cfg,case,tables,paths):
    src=REPO/case["input_dir"];root=REPO/case["run_root"];g=cfg["physical"]
    g1.check_sha(src/"manifest.json",case["manifest_sha256"])
    g1.check_sha(src/"particles.npz",case["particle_sha256"])
    manifest=g1.read(src/"manifest.json");protocol=g1.read(root/"protocol.json")
    frozen=protocol["cases"][case["instance"]]
    identity=manifest["case"]
    require(identity==frozen["case"] and identity["seed"]==case["seed"]
            and identity["id"]==case["instance"] and identity["lkp_utc"][:10]==case["date"]
            and manifest["evidence"]==frozen["h3_evidence" if case["stage"]=="ABL" else "h4_evidence"]
            and frozen["manifest_sha256"]==case["manifest_sha256"]
            and frozen["input_sha256"]==case["particle_sha256"],"Frozen input identity differs")
    for name,h in manifest["files"].items():g1.check_sha(src/name,h)
    paths.update([src/"manifest.json",*[src/name for name in manifest["files"]]])
    problem,grid,_,info=load_h2_input(g1.ASAR,identity,src,g["footprint"])
    require(info["particle_sha256"]==case["particle_sha256"] and info["manifest_sha256"]==case["manifest_sha256"]
            and info["opendrift_runs_in_search"]==0 and (grid.rows,grid.cols)==(g["rows"],g["cols"])
            and problem.tick_count==g["K"] and info["actual_particles"]==g["N"],"Loader identity differs")
    close([problem.q,problem.speed_m_s,problem.horizon_s,problem.cell_width_m],[g["q"],g["v"],g["H"],g["d"]],"Physical parameters")
    with np.load(src/"particles.npz",allow_pickle=False) as z:
        data={k:z[k] for k in ("trajectory_id","initial_weights","cell_ids","time_utc")}
    arms=[];source_rows=tables["abl"] if case["stage"]=="ABL" else tables["h4"]
    for arm in case["runs"]:
        group=[r for r in source_rows if int(r["seed"])==case["seed"] and r["method"]==arm["method"]]
        rep=representative(group)
        require(rep["run_id"]==arm["id"] and rep["result_sha256"]==arm["result_sha256"],
                "Median representative changed")
        if arm["method"]!="C0":
            require(all(r["delivered_source"]=="bounded_completion" for r in group)
                    and len({r["route_sha256"] for r in group})==1,
                    "Selected rescue route not reproduced 3/3")
        run=root/"runs"/arm["id"];record_path=run/"record.json";result_path=run/"result.json"
        require(g1.git_blob(record_path)==arm["record_blob"],"Run record bytes changed")
        g1.check_sha(result_path,arm["result_sha256"]);paths.update([record_path,result_path])
        record,raw=g1.read(record_path),g1.read(result_path);task=raw["task"]
        require(record["status"]=="valid" and record["returncode"]==0 and not record["watchdog"]
                and record["task"]==task and record["files"]["result.json"]==arm["result_sha256"]
                and task["instance"]==case["instance"] and task["seed"]==case["seed"]
                and task["stage"]==case["stage"] and task["method"]==arm["method"]
                and task["connectivity"]==8 and task["footprint"]==g["footprint"] and task["seconds"]==30
                and raw["status"]=="valid" and raw["formal_optimality_certificate"] is False
                and raw["algorithm_wall_s"]<=30 and raw["deadline_overshoot_s"]==0
                and raw["reference_sha256"]==case["reference_sha256"]
                and raw["delivery"]["delivered_source"]==arm["delivered"]
                and raw["execution_audit"]["independent_original_model"] is True,
                "Delivered run identity differs")
        # Exact per-run protocol/tasks/reference-lock bytes, not merely a name.
        for name,h in record["frozen_evidence"].items():
            g1.check_sha(root/name,h);paths.add(root/name)
        require(raw["inputs"]["particle_sha256"]==case["particle_sha256"]
                and raw["inputs"]["manifest_sha256"]==case["manifest_sha256"]
                and raw["inputs"]["case"]==identity,"Input hashes differ")
        saved=raw["physical_replay"]
        primary=problem.replay(saved["waypoints"],connectivity=8)
        scalar=independent_replay(problem,saved["waypoints"],connectivity=8)
        g1.replay_match(saved,primary,TOL);g1.replay_match(saved,scalar,TOL)
        close([saved["J"],saved["pd_final"]],[arm["J"],arm["Pd"]],"Frozen J/Pd differs")
        close([saved["J"],saved["pd_final"]],[float(rep["J"]),float(rep["Pd"])],"Report J/Pd differs")
        require(len(saved["observations"])==len(primary["observations"])==g["K"],"Observation count")
        for a,b in zip(saved["observations"],primary["observations"],strict=True):
            require(a["tick"]==b["tick"] and a["sensed_particle_indices"]==b["sensed_particle_indices"]
                    and a["sensed_trajectory_ids"]==b["sensed_trajectory_ids"],"Archived hit identity differs")
            for key in ("aircraft_xy","heading_xy","time_s","mass_after"):
                close(a[key],b[key],f"Archived observation {key}")
        require(len(saved["segments"])==len(primary["segments"]),"Segment count")
        for a,b in zip(saved["segments"],primary["segments"],strict=True):
            for key in ("start_xy","actual_end_xy","start_time_s","end_time_s","target_xy"):
                close(a[key],b[key],f"Archived segment {key}")
        W,M,S=reconstruct(data,primary,grid.size,g["q"])
        times=np.asarray([0.]+primary["observation_times_s"])
        utc=np.asarray(data["time_utc"]).astype("datetime64[ns]")
        close((utc-utc[0])/np.timedelta64(1,"s"),times,"UTC/clock")
        centers=[]
        for k,t in enumerate(times):
            path=prefix_at(primary["segments"],t)
            pos=np.asarray(primary["observations"][k-1]["aircraft_xy"] if k else primary["segments"][0]["start_xy"])
            close(path[-1],pos,"Prefix position")
            close(np.linalg.norm(np.diff(path,axis=0),axis=1).sum(),g["v"]*t,"Prefix distance")
            centers.append(pos)
        arms.append(dict(method=arm["method"],label="C0-8" if arm["method"]=="C0" else "FullGated-8",
            id=arm["id"],score=primary,W=W,M=M,S=S,times=times,utc=utc,
            grid=M[:,:grid.size].reshape(-1,grid.rows,grid.cols),centers=np.asarray(centers),
            route=prefix_at(primary["segments"],g["H"]),first=first_positive(S),
            source=arm["delivered"],wall_s=raw["algorithm_wall_s"]))
    a,b=arms
    close(a["times"],b["times"],"Paired clocks");close(a["grid"][0],b["grid"][0],"Paired initial mass")
    require([a["first"],b["first"]]==case["first_positive"],"First positive ticks differ")
    gain=thirds(a["S"],b["S"])
    close(gain,case["gain_by_thirds"],"Third-wise gain differs")
    close(sum(gain),a["score"]["J"]-b["score"]["J"],"Sum of gain differs")
    if case["seed"]==5401:
        rr=[r for r in read_csv(REPO/cfg["h4_report"]/"survival_differences.csv")
            if r["seed"]=="5401" and r["pair"]=="Gated_vs_C0"]
        rr=sorted(rr,key=lambda r:int(r["observation"]))
        require(len(rr)==61 and [int(r["observation"]) for r in rr]==list(range(61)),"Frozen difference curve missing")
        close([float(r["baseline_M"]) for r in rr],a["S"],"H4 original C0 curve")
        close([float(r["arm_M"]) for r in rr],b["S"],"H4 original Gated curve")
        close([float(r["delta_M"]) for r in rr],b["S"]-a["S"],"H4 difference sign")
    qa=dict(seed=case["seed"],identity=case["identity"],date=case["date"],run_ids=[r["id"] for r in arms],
            J=[r["score"]["J"] for r in arms],Pd=[r["score"]["pd_final"] for r in arms],
            J_gain_percent=100*relative_gain(a["score"]["J"],b["score"]["J"]),
            Pd_gain_pp=100*(b["score"]["pd_final"]-a["score"]["pd_final"]),
            first_positive_ticks=[r["first"] for r in arms],first_positive_s=[float(r["times"][r["first"]]) for r in arms],
            J_gain_by_thirds=gain,thirds_share=[x/sum(gain) for x in gain],
            CST_special_mass=float(a["M"][0,grid.size:].sum()),
            terminal_special_mass=[float(r["M"][-1,grid.size:].sum()) for r in arms],
            delivered_sources=[r["source"] for r in arms],replayed_states=122)
    return dict(case=case,arms=arms,qa=qa,trajectory_id=data["trajectory_id"])


def fig_size(width,height):
    return (width/25.4,height/25.4)


def trf(lang):
    return lambda a,b:a if lang=="zh" else b


def route_map(cfg,data,lang,bold,view):
    """Two panels only: same CST initial mass, complete saved route."""
    tr=trf(lang);g=cfg["physical"];a,b=data["arms"];d=g["d"];hx=g["cols"]*d/2;hy=g["rows"]*d/2
    prior=a["grid"][0];y,x=np.nonzero(prior>0)
    left=-hx+x*d;top=hy-y*d
    pts=[np.column_stack((left,top-d)),np.column_stack((left+d,top)),a["route"],b["route"]]
    if view=="full":pts.append(np.array([[-hx,-hy],[hx,hy]]))
    xy=np.vstack(pts);lo,hi=xy.min(axis=0),xy.max(axis=0);center=(lo+hi)/2
    radius=max(hi-lo)/2+d*.8
    xlim=(center[0]-radius,center[0]+radius);ylim=(center[1]-radius,center[1]+radius)
    # Local view includes all nonzero CST cells and both entire flown routes.
    fig=plt.figure(figsize=fig_size(170,101))
    vmax=float(prior.max()*100);require(vmax>0,"No searchable CST mass")
    cmap=LinearSegmentedColormap.from_list("initial",["#FFFFFF","#EAF3F6","#BCD7E1","#78AAB9","#316B88"])
    norm=Normalize(0,vmax)
    for i,r in enumerate((a,b)):
        ax=fig.add_axes([.10+i*.47,.30,.36,.57])
        mesh=ax.pcolormesh(np.linspace(-hx,hx,g["cols"]+1)/1000,np.linspace(-hy,hy,g["rows"]+1)/1000,
            prior[::-1]*100,cmap=cmap,norm=norm,shading="flat",edgecolors="none",zorder=1)
        ax.set(xlim=np.asarray(xlim)/1000,ylim=np.asarray(ylim)/1000);ax.set_aspect("equal",adjustable="box")
        ax.add_patch(Rectangle((-hx/1000,-hy/1000),2*hx/1000,2*hy/1000,fill=False,
                               edgecolor=C["muted"],ls="--",lw=.6,zorder=2))
        ax.xaxis.set_major_locator(MaxNLocator(4));ax.yaxis.set_major_locator(MaxNLocator(4))
        color=(BASE_COLOR,GATED_COLOR)[i]
        path=r["route"]/1000;obs=r["centers"]/1000
        ax.plot(*path.T,color="white",lw=2.6,zorder=3)
        ax.plot(*path.T,color=color,lw=1.4,zorder=4)
        ax.scatter(*obs[1::5].T,s=6,facecolor="white",edgecolor=color,linewidth=.45,zorder=5)
        ax.scatter(*path[0],marker="D",s=28,facecolor="white",edgecolor=color,lw=1,zorder=6)
        ax.scatter(*path[-1],marker="x",s=30,color=color,lw=1.4,zorder=7)
        ax.scatter(*obs[r["first"]],marker="*",s=48,facecolor="#253440",edgecolor="white",lw=.5,zorder=8)
        ax.set_xlabel(tr("东向距离 (km)","East (km)"),labelpad=2)
        if i==0:ax.set_ylabel(tr("北向距离 (km)","North (km)"),labelpad=2)
        else:ax.tick_params(labelleft=False)
        ax.set_title(f"({chr(97+i)}) {r['label']}  |  J={r['score']['J']:.3f}",
                     loc="left",fontproperties=bold,fontsize=9,pad=3)
        ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
        ax.grid(color=C["grid"],lw=.35,alpha=.5,zorder=0)
    fig.text(.5,.985,f"Hudson Bay | LKP {data['case']['date']} UTC | seed {data['case']['seed']} | {data['case']['stage']}",
             ha="center",va="top",fontsize=8.5)
    handles=[Line2D([],[],marker="D",mfc="white",mec=BASE_COLOR,ls="none",ms=4,label="CSP"),
        Line2D([],[],marker="x",color=BASE_COLOR,ls="none",ms=5,label=tr("仿真末点","End at H")),
        Line2D([],[],marker="o",mfc="white",mec=BASE_COLOR,ls="none",ms=3.5,label=tr("观测点(抽样)","Sampled observations")),
        Line2D([],[],marker="*",color="#253440",ls="none",ms=6,label=tr("首次正预测收益","First positive predicted gain"))]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.225),ncol=4,frameon=False,
               handletextpad=.35,columnspacing=.8,fontsize=7.1)
    ca=fig.add_axes([.30,.126,.40,.014]);cb=fig.colorbar(mesh,cax=ca,orientation="horizontal")
    cb.locator=MaxNLocator(4);cb.update_ticks();cb.ax.tick_params(labelsize=7,pad=1,length=2)
    cb.set_label(tr("CST 初始每格概率质量 (%)","CST initial mass per cell (%)"),size=7.6,labelpad=1)
    fig.text(.5,.007,tr(f"共用 CST 初始概率场，不可搜索质量 {data['qa']['CST_special_mass']*100:.1f}% 计入总质量。",
                       f"Shared CST initial mass, including {data['qa']['CST_special_mass']*100:.1f}% unavailable mass."),
             ha="center",va="bottom",fontsize=7)
    data["qa"]["map"]=dict(view=view,coordinates_km=True,xlim_m=list(xlim),ylim_m=list(ylim),
                             color_scale_percent=[0,vmax],background="CST_initial_unconditional_cell_mass")
    return fig


def probability_curve(data,lang,bold):
    tr=trf(lang);a,b=data["arms"];q=data["qa"];t=a["times"]/60
    fig=plt.figure(figsize=fig_size(170,86));ax=fig.add_axes([.115,.21,.83,.62])
    for i,r in enumerate((a,b)):
        color=(BASE_COLOR,GATED_COLOR)[i]
        pd=100*np.clip(1-r["S"],0,1)
        ax.plot(t,pd,color=color,ls="--" if i==0 else "-",lw=1.65,
                label=f"{r['label']}  (J={r['score']['J']:.3f}, Pd={pd[-1]:.2f}%)")
        k=r["first"]
        ax.scatter(t[k],pd[k],s=36,marker="*",color=color,edgecolors="white",
                   linewidths=.35,clip_on=False,zorder=6)
        ax.axvline(t[k],ymax=.77,color=color,lw=.75,ls=":",alpha=.7)
    ax.set_xlim(0,t[-1]+.6);ax.set_ylim(0,max(5,100*(1-b["S"][-1]))*1.12)
    ax.set_xlabel(tr("物理搜索时间 (min)","Physical search time (min)"),labelpad=3)
    ax.set_ylabel(tr("累计发现概率 (%)","Cumulative Pd (%)"),labelpad=3)
    ax.grid(axis="y",color=C["grid"],lw=.5);ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    ax.set_title(tr(f"Seed {q['seed']}  |  J 改善 {q['J_gain_percent']:.2f}%  |  终点 Pd +{q['Pd_gain_pp']:.2f} pp",
                   f"Seed {q['seed']}  |  J gain {q['J_gain_percent']:.2f}%  |  Final Pd +{q['Pd_gain_pp']:.2f} pp"),
                 loc="left",fontproperties=bold,fontsize=9,pad=8)
    ax.legend(loc="upper left",frameon=False,fontsize=7.6)
    note=tr(f"星号标记首次正预测收益。C0 为 {q['first_positive_s'][0]:.1f} s，FullGated 为 {q['first_positive_s'][1]:.1f} s。",
            f"First positive predicted gain: C0 {q['first_positive_s'][0]:.1f}s; FullGated {q['first_positive_s'][1]:.1f}s (stars).")
    fig.text(.5,.03,note,ha="center",va="bottom",fontsize=7.3)
    return fig


def resource_figure(rows,reference,lang,bold,title,note,labels=None):
    """Single axes with normalized positions plus raw columns. No dual axis."""
    tr=trf(lang);ref=next(r for r in rows if r["method"]==reference)
    fig=plt.figure(figsize=fig_size(170,91 if len(rows)>3 else 77))
    ax=fig.add_axes([.23,.24,.47,.57]);y=np.arange(len(rows))
    vals=[[100*r[k]/ref[k] for r in rows] for k in ("OPEN","RSS_MiB")]
    ax.scatter(vals[0],y-.13,color=C["c0_8"],marker="o",s=25,zorder=3)
    ax.scatter(vals[1],y+.13,color=C["lazy"],marker="s",s=25,zorder=3)
    ax.axvline(100,color="#AD7939",lw=.9,ls="--")
    ax.set_xlim(0,max(112,max(map(max,vals))*1.12));ax.set_ylim(len(rows)-.5,-.5)
    ax.set_yticks(y,[labels.get(r["method"],r["method"]) if labels else r["method"] for r in rows])
    ref_label = labels.get(reference,reference) if labels else reference
    ax.set_xlabel(tr(f"相对 {ref_label} (%)",f"Relative to {ref_label} (%)"),labelpad=3)
    ax.grid(axis="x",color=C["grid"],lw=.45)
    ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    ax.tick_params(axis="y",length=0,pad=4)
    fig.text(.045,.965,title,va="top",fontproperties=bold,fontsize=10)
    # Table-aligned numeric values: transform the same y coordinates.
    for x,h,col in ((.79,tr("OPEN (节点)","OPEN (nodes)"),C["c0_8"]),(.93,"RSS (MiB)",C["lazy"])):
        fig.text(x,.84,h,ha="center",fontproperties=bold,fontsize=7.5,color=col)
    for i,r in enumerate(rows):
        yy=ax.get_position().y0+ax.get_position().height*(1-(i+.5)/len(rows))
        fig.text(.79,yy,f"{r['OPEN']:,.0f}",ha="center",va="center",fontsize=8)
        fig.text(.93,yy,f"{r['RSS_MiB']:.2f}",ha="center",va="center",fontsize=8)
    fig.legend(handles=[Line2D([],[],marker="o",color=C["c0_8"],ls="none",label="OPEN",ms=4.5),
                        Line2D([],[],marker="s",color=C["lazy"],ls="none",label="RSS",ms=4.5)],
               loc="upper center",bbox_to_anchor=(.46,.89),ncol=2,frameon=False,fontsize=7.3)
    fig.text(.045,.032,note,va="bottom",fontsize=7.4)
    return fig


def ablation_quality(rows,lang,bold):
    tr=trf(lang);base=next(r for r in rows if r["method"]=="C0");fig=plt.figure(figsize=fig_size(170,88))
    ax=fig.add_axes([.20,.23,.48,.58]);y=np.arange(len(rows))
    gains=[100*relative_gain(base["J"],r["J"]) for r in rows]
    colors=[C["gated"] if r["method"] in ("RescueOnly","FullGated") else C["c0_4"] for r in rows]
    ax.scatter(gains,y,c=colors,s=35,zorder=3);ax.axvline(0,color=C["muted"],lw=.7)
    ax.set(xlim=(-.15,2.65),ylim=(len(rows)-.5,-.5))
    ax.set_yticks(y,[r["method"] for r in rows]);ax.tick_params(axis="y",length=0,pad=4)
    ax.set_xlabel(tr("相对 C0 的 J 改善 (%)","J improvement vs C0 (%)"))
    ax.grid(axis="x",color=C["grid"],lw=.45);ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    fig.text(.045,.96,tr("4601 | 五臂消融：限宽续接的质量收益","4601 | Five-arm quality ablation"),
             va="top",fontproperties=bold,fontsize=10)
    for x,h in ((.78,"J"),(.92,"Pd (%)")):fig.text(x,.85,h,ha="center",fontproperties=bold,fontsize=8.2)
    for i,r in enumerate(rows):
        yy=ax.get_position().y0+ax.get_position().height*(1-(i+.5)/len(rows))
        ax.annotate(f"{gains[i]:.2f}",(gains[i],i),xytext=(5,0),textcoords="offset points",va="center",fontsize=7.4)
        fig.text(.78,yy,f"{r['J']:.4f}",ha="center",va="center",fontsize=8)
        fig.text(.92,yy,f"{100*r['Pd']:.4f}",ha="center",va="center",fontsize=8)
    fig.text(.045,.025,tr("已见实例，30s；RescueOnly / FullGated 均3/3交付限宽续接路线。",
                          "Seen case, 30s; RescueOnly / FullGated delivered bounded continuation in 3/3 runs."),fontsize=7.4)
    return fig


def save(fig,temp,name,dpi):
    try:
        fig.canvas.draw()
        for ext in ("pdf","svg","png"):
            fig.savefig(temp/f"{name}.{ext}",dpi=dpi,facecolor="white")
    finally:plt.close(fig)


def export_routes(temp,cases):
    rows=[];arrays={}
    for c in cases:
        seed=c["case"]["seed"]
        for r in c["arms"]:
            prefix=f"s{seed}_{r['method']}"
            for k in ("W","M","S","times","utc","centers","route"):arrays[prefix+"_"+k]=r[k]
            arrays[prefix+"_trajectory_id"]=c["trajectory_id"]
            for i,t in enumerate(r["times"]):
                n=r["grid"].shape[1]*r["grid"].shape[2]
                row=dict(seed=seed,method=r["method"],run_id=r["id"],tick=i,time_s=float(t),
                         utc=str(r["utc"][i]),S=float(r["S"][i]),Pd=float(np.clip(1-r["S"][i],0,1)),
                         J_prefix=float(r["S"][1:i+1].sum()),searchable_mass=float(r["M"][i,:n].sum()),
                         aircraft_x_m=float(r["centers"][i,0]),aircraft_y_m=float(r["centers"][i,1]))
                row.update({name:float(r["M"][i,n+j]) for j,name in enumerate(SPECIAL_NAMES)})
                rows.append(row)
    csv_out(temp/"timeline.csv",rows);np.savez_compressed(temp/"reconstructed_mass.npz",**arrays)
    csv_out(temp/"case_comparison.csv",[dict(seed=c["qa"]["seed"],J0=c["qa"]["J"][0],J1=c["qa"]["J"][1],
        Pd0=c["qa"]["Pd"][0],Pd1=c["qa"]["Pd"][1],J_gain_percent=c["qa"]["J_gain_percent"],
        Pd_gain_pp=c["qa"]["Pd_gain_pp"],first_C0=c["qa"]["first_positive_ticks"][0],
        first_Gated=c["qa"]["first_positive_ticks"][1],early_J_gain=c["qa"]["J_gain_by_thirds"][0],
        mid_J_gain=c["qa"]["J_gain_by_thirds"][1],late_J_gain=c["qa"]["J_gain_by_thirds"][2]) for c in cases])


CAP16="""# G16 分图题注草稿（独立图件，最终编号按论文排版）

## G16_4601_routes / G16_5401_routes
Hudson Bay 历史环境重建下 C0-8 与 FullGated-8 的典型航迹比较。左、右使用相同 CST 初始格网概率质量（不是搜索后概率场）、同一粒子实现、同一物理时域和观测时钟及各自实际截断航迹；星号为首次非零预测发现概率的观测位置，小圆为每隔5个观测的抽样位置。不可搜索概率质量仍计入总质量。4601 是已见 H3 输入上的五臂消融中位 J 代表路线，5401 是独立 H4 日期中的事后选定单 seed；C0 在5401交付 S30，FullGated 两例均由限宽续接交付。漂移对象均为 LIFE-RAFT-DB-10 救生筏模型，非实际飞行或人员GPS。

## G16_4601_pd / G16_5401_pd
同一代表路线在公共物理观测时钟上的累计发现概率曲线。4601 的 J 改善2.2464%、终点 Pd +6.3809个百分点，FullGated 首次正预测收益晚于 C0，净改善来自中后段；5401 的 J 改善4.9260%、终点 Pd +13.8929个百分点，首次正预测收益提前231.5s。曲线为模型预测，首次正收益并非真实发现事件。两批均为已生成 S30 后30s增量优化；不将两例当整体迁移证据。完整 H4 原总体筛选未过（2/6日期）。
"""
CAP15="""# G15a 分图题注草稿

## G15a_4501_ablation_resources（正文首选）
4501 五臂30s消融的 OPEN 与进程峰值RSS。各方法三次资源中位数，点位为相对 Lazy 的百分比（100%为参考），右列为原始绝对值；所有臂的 J=55.65590544、Pd=19.1407008% 相同。GateOnly 相对 Lazy 的 OPEN 和 RSS 分别减少约96.0%和72.1%，属于该已见实例的受控门控机制证据，不代表普遍资源下降。

## G15a_4601_ablation_quality（正文首选）
4601 五臂30s消融。每臂按三次J中位选择路线，右列Pd为同条路线，左侧为相对C0的J改善。RescueOnly 和 FullGated 均3/3交付限宽续接路线；GateOnly、Lazy、C0同分。该例质量收益归因于受限续接，而不是入口门控本身。

## G15a_4501_fixed_work（研究动机或补充）
固定32,768次有效展开、共同前1024次全局展开的4501诊断。三组各三次，资源中位数以 three_quota 为参考，右列原始节点和MiB。三组质量相同。该实验是固定工作量诊断，不是30s消融或120s容量试验。

## G15a_H4_resources（局限性）
H4 全108次 E30 正式运行（每方法36次）峰值OPEN及RSS的中位数。相对 C0 为100%，右列原单位。Gated 相对 C0 的RSS更高、相对 Lazy 略低；完整H4主筛选未过，不宣称普遍节省计算资源。资源中位按36次运行取值，不代表独立天气样本。

## 附属表
capacity_4601.csv 保留原120秒容量诊断两个尝试（首次候选超时未交付；预留2秒的复跑按时交付），只作诊断、不得与30s主表排名。ablation_all_seeds.csv 保留五个seed全部五臂数据，含3401的Pd权衡等非典型结果。
"""


def produce(cfg,which,args,tables):
    paths={REPO/n for n in tables["checks"]}
    if which=="G16":
        cases=[load_case(cfg,c,tables,paths) for c in cfg["cases"]]
        qa=dict(status="passed",figure=which,source_checks=tables["checks"],cases=[c["qa"] for c in cases],
                total_replayed_states=sum(c["qa"]["replayed_states"] for c in cases),
                original_H4_decision="h4_no_transfer",selection="posthoc mechanism cases")
    else:
        qa=dict(status="passed",figure=which,source_checks=tables["checks"],ablation_runs=75,H4_E30=108,
                fixed_work_runs=45,capacity_attempts=2,ablation_groups=tables["abstats"],
                H4_resource_groups=tables["h4stats"],fixed_work_4501=tables["fstats"])
    print(json.dumps(qa,ensure_ascii=False,indent=2),flush=True)
    if args.check:
        print("PASS:",which,"; no images written",flush=True);return
    dest=ROOT/which/args.version
    require(not dest.exists(),"Output exists; use a new local_rN")
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix=".render_",dir=dest.parent))
    font=configure(args.lang,args.font);heading=heading_family(font,args.lang)
    bold=FontProperties(family=heading,weight="bold")
    mpl.rcParams.update({"text.color":"black","axes.labelcolor":"black","xtick.color":"black","ytick.color":"black"})
    tr=trf(args.lang)
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("error",message=r"Glyph .* missing from (font|current font)")
            if which=="G16":
                for c in cases:
                    seed=c["case"]["seed"]
                    save(route_map(cfg,c,args.lang,bold,args.view),temp,f"G16_{seed}_routes",args.dpi)
                    save(probability_curve(c,args.lang,bold),temp,f"G16_{seed}_pd",args.dpi)
                export_routes(temp,cases);(temp/"caption.md").write_text(CAP16,encoding="utf-8")
            else:
                a45=[r for r in tables["abstats"] if r["group"]==4501]
                a46=[r for r in tables["abstats"] if r["group"]==4601]
                save(resource_figure(a45,"Lazy",args.lang,bold,
                    tr("4501 | 五臂消融：搜索资源","4501 | Five-arm resource ablation"),
                    tr("30s，三次中位；各方法 J / Pd 相同。","30s, medians of 3 runs; identical J/Pd.")),
                     temp,"G15a_4501_ablation_resources",args.dpi)
                save(ablation_quality(a46,args.lang,bold),temp,"G15a_4601_ablation_quality",args.dpi)
                save(resource_figure(tables["fstats"],"three_quota",args.lang,bold,
                    tr("4501 | 固定展开量的前沿诊断","4501 | Fixed-work frontier diagnosis"),
                    tr("32,768次展开，各三次中位；J / Pd 相同。","32,768 expansions; median of 3; identical J/Pd."),
                    {"single_global":tr("单堆全局","Single global"),"three_global":tr("三堆全局","Three global"),"three_quota":tr("三堆配额","Three quota")}),
                     temp,"G15a_4501_fixed_work",args.dpi)
                save(resource_figure(tables["h4stats"],"C0",args.lang,bold,
                    tr("H4 | 完整新日期资源对照","H4 | Full new-date resource comparison"),
                    tr("每方法36次；完整H4总体筛选未通过。","36 runs per method; H4 overall screen not passed.")),
                     temp,"G15a_H4_resources",args.dpi)
                csv_out(temp/"ablation_all_seeds.csv",tables["abstats"])
                csv_out(temp/"H4_resource_summary.csv",tables["h4stats"])
                csv_out(temp/"fixed_work_4501.csv",tables["fstats"])
                csv_out(temp/"capacity_4601.csv",tables["capacity"])
                (temp/"caption.md").write_text(CAP15,encoding="utf-8")
        (temp/"qa.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        paths.update([CONFIG,Path(__file__),HERE/"test_g16_g15a.py",HERE/"figure_replay.py",
            HERE/"figure_style.py",HERE/"plot_g1_task_overview.py",
            HERE/"plot_g4b_probability_evolution.py",HERE/"plot_g13a_g14a.py"])
        prov=dict(figure=which,evidence_commit=cfg["evidence_commit"],review_commit=cfg["review_commit"],
            local_git_head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip(),
            language=args.lang,body_font=font,heading_font=heading,dpi=args.dpi,
            packages={k:importlib.metadata.version(k) for k in ("numpy","matplotlib","pyproj")},
            sources={f.relative_to(REPO).as_posix():fingerprint(f) for f in sorted(paths)},
            output_files={f.name:g1.sha(f) for f in temp.iterdir() if f.is_file()})
        (temp/"provenance.json").write_text(json.dumps(prov,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        require(not dest.exists(),"Output appeared");temp.rename(dest);print("Rendered",dest)
    except BaseException:
        print("Unpublished diagnostics:",temp,file=sys.stderr);raise


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--figure",choices=("G16","G15a","all"),default="all")
    ap.add_argument("--check",action="store_true");ap.add_argument("--lang",choices=("zh","en"),default="zh")
    ap.add_argument("--view",choices=("focus","full"),default="focus");ap.add_argument("--font")
    ap.add_argument("--dpi",type=int,default=600);ap.add_argument("--version",default="local_r1")
    args=ap.parse_args()
    require(300<=args.dpi<=1200,"Use 300–1200 dpi")
    require(args.version.startswith("local_") and Path(args.version).name==args.version
            and "/" not in args.version and "\\" not in args.version,"Fresh local_rN only")
    cfg=g1.read(CONFIG);require(cfg["schema"]==1,"Wrong config")
    tables=load_tables(cfg)
    for which in ("G16","G15a") if args.figure=="all" else (args.figure,):
        produce(cfg,which,args,tables)


if __name__=="__main__":
    main()
