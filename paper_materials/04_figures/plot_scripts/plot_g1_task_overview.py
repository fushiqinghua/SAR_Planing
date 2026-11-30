"""G1: data-driven thesis figure from the immutable H2 Lake 3101 archive.

No drift generation, solver calls, network downloads, synthetic particles,
invented coastline or source-file changes. Original and independent replays
only score the already saved route. Run --check before rendering.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import warnings

os.environ["MPLBACKEND"] = "Agg"
os.environ["PROJ_NETWORK"] = "OFF"
os.environ["ASAR_OFFLINE"] = "1"
HERE = Path(__file__).resolve().parent
FIG_ROOT = HERE.parent
REPO = HERE.parents[2]
ASAR = REPO / "asar_repro"
CONFIG = HERE / "g1_config.json"
OUTPUT_ROOT = FIG_ROOT / "01_data_driven" / "G1"
sys.path.insert(0, str(ASAR / "src"))

import numpy as np
import matplotlib
matplotlib.use("Agg", force=True)
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator, ScalarFormatter
from figure_style import PALETTE as C, configure
from asar_repro.grid import GridGraph
from asar_repro.gridding import ParticleGrid
from asar_repro.h2_inputs import load_h2_input
from asar_repro.physical_search import independent_replay


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def git_blob(path):
    raw = Path(path).read_bytes()
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def check_sha(path, fingerprint):
    require(path.is_file() and sha(path) == fingerprint,
            f"Missing or changed frozen file: {path}; check checkout/LFS/line endings. Do not regenerate.")


def close(a, b, message, tol=1e-8):
    a, b = np.asarray(a), np.asarray(b)
    require(a.shape == b.shape and np.all(np.isfinite(a)) and np.all(np.isfinite(b))
            and np.allclose(a, b, atol=tol, rtol=0), message)


def replay_match(saved, actual, tol):
    for key in ("waypoints", "connectivity", "footprint", "observation_times_s", "last_edge_partial"):
        require(saved[key] == actual[key], f"Replay mismatch: {key}")
    for key in ("J", "pd_final", "physical_duration_s", "distance_m", "survival", "final_weights"):
        close(saved[key], actual[key], f"Replay mismatch: {key}", tol)


def point_xy(transformer, lon, lat):
    x, y = transformer.transform(lon, lat)
    return np.stack((x, y), axis=-1).astype(float)


def timestamp(value):
    return np.datetime64(str(value).replace("Z", ""), "ns")


def load_verified(cfg):
    """Validate exact archived files, UTC, particle IDs and full route scores."""
    require(cfg["schema"] == 1 and cfg["figure"] == "G1", "Unexpected figure config")
    root = REPO / cfg["h2_root"]
    src = root / "inputs" / cfg["instance"]
    run = root / "runs" / cfg["run_id"]
    check_sha(src / "manifest.json", cfg["manifest_sha256"])
    check_sha(src / "particles.npz", cfg["particle_sha256"])
    check_sha(run / "result.json", cfg["result_sha256"])
    require(git_blob(run / "record.json") == cfg["record_git_blob"],
            "Frozen run record changed (check CRLF/checkout); no silent conversion.")
    manifest, meta, request, record, bundle = (
        read(p) for p in (src / "manifest.json", src / "metadata.json", src / "request.json",
                          run / "record.json", run / "result.json"))
    for name, expected in manifest["files"].items():
        check_sha(src / name, expected)
    case = manifest["case"]
    require(all(case[k] == v for k, v in cfg["case"].items()), "Wrong registered case/UTC")
    require(case == meta["case"] == request["case"], "Case identity mismatch")
    require(record["status"] == "completed" and record["returncode"] == 0
            and not record["watchdog"] and record["result_sha256"] == cfg["result_sha256"],
            "Representative record not valid")
    task, result = bundle["task"], bundle["result"]
    require(record["task"] == task and task["instance"] == cfg["instance"]
            and task["seed"] == case["seed"] and task["manifest_sha256"] == cfg["manifest_sha256"]
            and task["stage"] == "H30" and task["method"] == "completion_J"
            and task["seconds"] == 30 and task["repetition"] == 1,
            "Representative run identity differs")
    ex = cfg["expected"]
    require(task["footprint"] == ex["footprint"] and task["connectivity"] == ex["connectivity"],
            "Footprint or connectivity differs")
    saved = result["physical_replay"]
    require(result["inputs"]["particle_sha256"] == cfg["particle_sha256"]
            and result["inputs"]["manifest_sha256"] == cfg["manifest_sha256"]
            and result["inputs"]["opendrift_runs_in_search"] == 0
            and result["formal_optimality_certificate"] is False, "Result provenance differs")
    # Use the original loader and both original scoring implementations.
    problem, grid, _, info = load_h2_input(ASAR, case, src, ex["footprint"])
    require(info["particle_sha256"] == cfg["particle_sha256"], "Loader particle hash differs")
    require((grid.rows, grid.cols) == (ex["rows"], ex["cols"])
            and problem.tick_count == ex["K"] and problem.q == ex["q"], "Frozen geometry/clock differs")
    close([problem.cell_width_m, problem.speed_m_s, problem.horizon_s],
          [ex["d_m"], ex["v_m_s"], ex["H_s"]], "Physical parameters changed")
    tol = cfg["style"]["score_tol"]
    primary = problem.replay(saved["waypoints"], connectivity=ex["connectivity"])
    scalar = independent_replay(problem, saved["waypoints"], connectivity=ex["connectivity"])
    replay_match(saved, primary, tol)
    replay_match(saved, scalar, tol)
    close([saved["J"], saved["pd_final"], saved["physical_duration_s"], saved["distance_m"]],
          [ex["J"], ex["Pd"], ex["H_s"], ex["v_m_s"] * ex["H_s"]], "Expected score/budget mismatch")
    require(saved["last_edge_partial"] is ex["last_edge_partial"]
            and saved["observation_count"] == ex["K"], "Observation or end status changed")
    close(saved["final_xy"], ex["final_xy"], "Actual final position differs")
    # Check per-observation and per-segment geometry used by the drawing.
    for key in ("segments", "observations"):
        require(len(saved[key]) == len(primary[key]), f"{key} length differs")
    for a,b in zip(saved["segments"],primary["segments"],strict=True):
        for k in ("start_xy","actual_end_xy","target_xy","start_time_s","end_time_s","planned_arrival_time_s"):
            close(a[k],b[k],f"Segment mismatch: {k}",tol)
        require(a["partial"] == b["partial"], "Segment partial flag differs")
    for a,b in zip(saved["observations"],primary["observations"],strict=True):
        for k in ("aircraft_xy","heading_xy","time_s","mass_after"):
            close(a[k],b[k],f"Observation mismatch: {k}",tol)
        require(a["tick"] == b["tick"] and a["sensed_trajectory_ids"] == b["sensed_trajectory_ids"]
                and a["sensed_particle_indices"] == b["sensed_particle_indices"],
                "Observation hit identity differs")
    with np.load(src / "particles.npz",allow_pickle=False) as z:
        data={key:z[key] for key in z.files}
    weights=np.asarray(data["initial_weights"],float)
    ids=np.asarray(data["trajectory_id"])
    require(ids.shape == (ex["N"],) and len(np.unique(ids)) == ex["N"]
            and weights.shape == ids.shape and np.all(weights >= 0), "Particle IDs/weights invalid")
    close(weights.sum(),1.0,"Initial mass not one",tol)
    raw_time=np.asarray(data["raw_time_utc"]).astype("datetime64[ns]")
    frames=np.asarray(data["time_utc"]).astype("datetime64[ns]")
    require(frames[0] == timestamp(case["cst_utc"]) and frames[-1] == timestamp(case["end_utc"])
            and len(frames)==ex["K"]+1, "Search time axis mismatch")
    ix=[]
    for utc in cfg["native_frames_utc"]:
        matches=np.flatnonzero(raw_time==timestamp(utc))
        require(len(matches)==1,f"Required native UTC frame missing/ambiguous: {utc}")
        ix.append(int(matches[0]))
    require(ix == sorted(ix) and ix[-1] >= ix[0],"Native frames not chronological")
    geo=ParticleGrid(GridGraph(ex["rows"],ex["cols"]),tuple(meta["config"]["csp_lon_lat"]),ex["d_m"])
    transform=geo.projection
    raw_xy=point_xy(transform,data["raw_lon"],data["raw_lat"])
    cst_xy=point_xy(transform,data["lon"][0],data["lat"][0])
    cells=np.asarray(data["cell_ids"][0])
    raw_cells=np.asarray(data["raw_cell_ids"])
    require(raw_xy.shape==(len(raw_time),ex["N"],2)
            and raw_cells.shape==(len(raw_time),ex["N"]) and cells.shape==ids.shape,
            "Native/observation archive shape mismatch")
    require(np.array_equal(raw_cells[ix[-1]],cells), "Native CST and observation CST cell map differs")
    valid=np.isfinite(cst_xy).all(axis=1)
    close(raw_xy[ix[-1]][valid],cst_xy[valid],"Native CST and planning CST positions differ",tol)
    n=grid.size
    require(np.all((cells>=0)&(cells<n+4)), "Invalid cell ID")
    masses=np.bincount(cells,weights=weights,minlength=n+4)
    close(masses.sum(),1.0,"Mass ledger mismatch",tol)
    special={k:float(masses[v]) for k,v in geo.special.items()}
    # mass_audit.json includes a different audit route at later ticks; only use
    # its CST prior for this initial-map comparison.
    ledger=read(src/"mass_audit.json")[0]
    for name,value in special.items():
        close(value,ledger["prior_"+name],f"CST prior special mass {name}",tol)
    close(masses[:n].sum(),ledger["prior_searchable"],"CST prior searchable mass",tol)
    # Recompute the grid-cell sequence with each true observation's hit list.
    remaining=weights.copy()
    survival=[float(remaining.sum())]
    for obs in saved["observations"]:
        k=obs["tick"]
        idx=np.asarray(obs["sensed_particle_indices"],dtype=int)
        require(np.all((idx>=0)&(idx<ex["N"])) and len(np.unique(idx))==len(idx)
                and np.all(data["cell_ids"][k][idx]<n)
                and np.array_equal(ids[idx],np.asarray(obs["sensed_trajectory_ids"],dtype=ids.dtype)),
                "Hit list cannot be reconciled with original particles")
        remaining[idx]*=1-ex["q"]
        survival.append(float(remaining.sum()))
        close(survival[-1],obs["mass_after"],"Observation mass does not match recomputed state",tol)
    close(survival,saved["survival"],"Recomputed survival differs",tol)
    close(remaining,saved["final_weights"],"Final particle weights differ",tol)
    close(sum(survival[1:]),saved["J"],"Objective mismatch",tol)
    close(1-survival[-1],saved["pd_final"],"Final Pd mismatch",tol)
    # Fixed, evenly spaced IDs (not selected by trajectory appearance).
    order=np.argsort(ids)
    count=cfg["style"]["example_particle_tracks"]
    tracks=order[np.linspace(0,len(order)-1,count,dtype=int)]
    lkp=point_xy(transform,*meta["config"]["lkp_lon_lat"])
    csp=point_xy(transform,*meta["config"]["csp_lon_lat"])
    raw_counts=[]
    for i in ix:
        finite=np.isfinite(raw_xy[i]).all(axis=1)
        raw_counts.append(dict(utc=str(raw_time[i]),finite=int(finite.sum()),
             nonfinite=int((~finite).sum()),special_mass={
                 k:float(weights[raw_cells[i]==v].sum()) for k,v in geo.special.items()}))
    qa=dict(status="passed",figure="G1",case=case,run_id=cfg["run_id"],
            particle_sha256=cfg["particle_sha256"],result_sha256=cfg["result_sha256"],
            primary_and_scalar_replay="agreed",particle_observation_recurrence="agreed",
            J=saved["J"],Pd=saved["pd_final"],K=ex["K"],H_s=ex["H_s"],
            distance_m=saved["distance_m"],actual_end_xy=saved["final_xy"],
            planned_end_xy=saved["segments"][-1]["target_xy"],last_edge_partial=saved["last_edge_partial"],
            CST_searchable_mass=float(masses[:n].sum()),CST_special_mass=special,
            native_frames=raw_counts,example_trajectory_ids=ids[tracks].tolist())
    return dict(raw_xy=raw_xy,raw_cells=raw_cells,ix=ix,tracks=tracks,
                cst_grid=masses[:n].reshape(grid.rows,grid.cols),lkp=lkp,csp=csp,
                score=saved,qa=qa,src=src,run=run)


def build_figure(cfg,d,lang):
    ex=cfg["expected"]; zh=lang=="zh"; score=d["score"]
    tr=lambda a,b:a if zh else b
    fig=plt.figure(figsize=(cfg["style"]["width_mm"]/25.4,cfg["style"]["height_mm"]/25.4))
    ax=fig.add_axes([.086,.350,.40,.550])
    bx=fig.add_axes([.575,.350,.40,.550])
    width=ex["d_m"]; half_x=ex["cols"]*width/2;half_y=ex["rows"]*width/2
    all_xy=[d["raw_xy"][i] for i in d["ix"]]
    all_xy.append(d["raw_xy"][d["ix"][0]:d["ix"][-1]+1,d["tracks"]].reshape(-1,2))
    all_xy.extend([np.asarray([d["lkp"],d["csp"],[-half_x,-half_y],[half_x,half_y]])])
    all_xy.append(np.asarray([s[k] for s in score["segments"] for k in ("start_xy","actual_end_xy","target_xy")]))
    pts=np.concatenate(all_xy);pts=pts[np.isfinite(pts).all(axis=1)]
    lo=pts.min(axis=0);hi=pts.max(axis=0)
    center=(hi+lo)/2;radius=max(hi-lo)*.56
    for a in (ax,bx):
        a.set_xlim(center[0]-radius,center[0]+radius);a.set_ylim(center[1]-radius,center[1]+radius)
        a.set_aspect("equal",adjustable="box")
        a.xaxis.set_major_locator(MaxNLocator(5));a.yaxis.set_major_locator(MaxNLocator(5))
        for axis in (a.xaxis,a.yaxis):
            formatter=ScalarFormatter(useOffset=False);formatter.set_scientific(False)
            axis.set_major_formatter(formatter)
        a.set_xlabel(tr("东向距离 (m)","East (m)"),labelpad=2)
        a.set_ylabel(tr("北向距离 (m)","North (m)"),labelpad=2)
        a.spines["top"].set_visible(False);a.spines["right"].set_visible(False)
    ax.set_title(tr("(a) 目标漂移预测","(a) Predicted target drift"),loc="left",pad=6,fontweight="normal")
    bx.set_title(tr("(b) 初始概率场与规划航迹","(b) Initial mass and planned path"),loc="left",pad=6,fontweight="normal")
    for a in (ax,bx):
        a.add_patch(Rectangle((-half_x,-half_y),2*half_x,2*half_y,fill=False,
                   edgecolor=C["muted"],lw=.8,ls=(0,(4,3)),zorder=5))
    # Light tracks show only the fixed subset; every finite particle in the
    # selected raw frames remains visible with transparent markers.
    for idx in d["tracks"]:
        path=d["raw_xy"][d["ix"][0]:d["ix"][-1]+1,idx]
        ax.plot(path[:,0],path[:,1],color=C["drift_initial"],alpha=.28,lw=.45,zorder=1)
    markers=("o","s","o")
    colors=(C["drift_initial"],C["drift_mid"],C["drift_end"])
    labels=(tr("LKP 粒子","LKP particles"),tr("30 min 粒子","30 min particles"),tr("CST 粒子","CST particles"))
    h=[]
    for j,i in enumerate(d["ix"]):
        xy=d["raw_xy"][i];finite=np.isfinite(xy).all(axis=1)
        h.append(ax.scatter(xy[finite,0],xy[finite,1],s=6 if j==2 else 8,marker=markers[j],
            facecolors=colors[j] if j==2 else "none",edgecolors=colors[j],linewidths=.45,
            alpha=.65 if j==2 else .55,zorder=j+2,label=labels[j]))
    lkp=ax.scatter(*d["lkp"],marker="+",s=48,color=C["ink"],linewidth=1.3,zorder=7,label="LKP")
    csp=ax.scatter(*d["csp"],marker="D",s=27,facecolors="white",edgecolors=C["c0_8"],
                   linewidth=1.1,zorder=7,label="CSP")
    ax.grid(True,color=C["grid"],linewidth=.45,alpha=.6,zorder=0)
    # The actual cell mass, not a KDE or interpolation. Row 0 is north.
    xedges=np.linspace(-half_x,half_x,ex["cols"]+1)
    yedges=np.linspace(-half_y,half_y,ex["rows"]+1)
    values=d["cst_grid"][::-1]*100
    cmap=LinearSegmentedColormap.from_list("probability",["#FFFFFF","#EAF3F6","#BCD7E1","#78AAB9","#316B88"])
    top=float(values.max());require(top>0,"Empty initial grid mass; use a different reviewed design, not fabricated color.")
    mesh=bx.pcolormesh(xedges,yedges,values,vmin=0,vmax=top,cmap=cmap,
                      shading="flat",edgecolors="#DCE5EA",linewidth=.23,zorder=1)
    # Draw the full continuous route from actual segment endpoints, NOT
    # integer vertex sequence. A fine white halo separates path from cells.
    coords=np.asarray([score["segments"][0]["start_xy"]]+[s["actual_end_xy"] for s in score["segments"]])
    bx.plot(coords[:,0],coords[:,1],color="white",lw=2.5,solid_joinstyle="round",zorder=7)
    line,=bx.plot(coords[:,0],coords[:,1],color=C["c0_8"],lw=1.25,solid_joinstyle="round",
                 zorder=8,label=tr("规划航迹","Planned path"))
    obs=np.asarray([r["aircraft_xy"] for r in score["observations"]])
    dots=bx.scatter(obs[:,0],obs[:,1],s=5,facecolors="white",edgecolors=C["c0_8"],
                    linewidths=.4,zorder=9,label=tr("观测位置","Observation"))
    start=bx.scatter(*coords[0],marker="D",s=33,facecolors="white",edgecolors=C["c0_8"],
                     linewidths=1.15,zorder=11,label="CSP")
    end=bx.scatter(*score["final_xy"],marker="x",s=35,color=C["gated"],linewidth=1.45,zorder=12,
                   label=tr("实际末点","End at H"))
    last=score["segments"][-1]
    dashed=None
    if last["partial"]:
        v=np.asarray([last["actual_end_xy"],last["target_xy"]])
        dashed,=bx.plot(v[:,0],v[:,1],color=C["muted"],lw=1,ls=(0,(3,2)),zorder=6,
                        label=tr("未执行末段","Unflown tail"))
        bx.scatter(*last["target_xy"],marker="o",s=18,facecolors="none",edgecolors=C["muted"],lw=.65,zorder=6)
    # Separate legends and a horizontal color scale, outside the data area.
    fig.legend(handles=[*h,lkp,csp],loc="upper center",bbox_to_anchor=(.286,.270),
               ncol=2,frameon=False,columnspacing=.75,handletextpad=.35,borderaxespad=0)
    handles=[line,dots,start,end]+([dashed] if dashed else [])
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.775,.270),
               ncol=3,frameon=False,columnspacing=.75,handletextpad=.35,borderaxespad=0)
    ca=fig.add_axes([.62,.186,.31,.013]); cb=fig.colorbar(mesh,cax=ca,orientation="horizontal")
    cb.set_ticks(np.linspace(0,top,4))
    cb.ax.tick_params(labelsize=7,length=2,pad=1);cb.outline.set_linewidth(.45)
    cb.set_label(tr("CST 每格初始概率质量 (%)","CST initial mass per cell (%)"),size=7.6,labelpad=1.5)
    # North and scale are conveyed by the metric axes, no decorative basemap.
    fig.text(.5,.982,tr("Lake Ontario  |  2025-08-12 UTC  |  PIW-2  |  500 粒子",
                       "Lake Ontario  |  2025-08-12 UTC  |  PIW-2  |  500 particles"),
             ha="center",va="top",fontsize=8.6,color=C["muted"])
    # Compact segmented timeline. Widths are illustrative, not proportional.
    tx=fig.add_axes([.09,.043,.85,.075]);tx.set_xlim(0,1);tx.set_ylim(0,1);tx.axis("off")
    pos=[.025,.57,.975]; y=.48
    tx.plot(pos[:2],[y,y],color=C["drift_end"],lw=2,solid_capstyle="round")
    tx.plot(pos[1:],[y,y],color=C["gated"],lw=2,solid_capstyle="round")
    for x in pos:tx.plot([x],[y],"o",ms=3.4,color=C["ink"])
    tx.text((pos[0]+pos[1])/2,.72,tr("预漂移 60 min","Pre-drift: 60 min"),ha="center",fontsize=8,color=C["drift_end"])
    tx.text((pos[1]+pos[2])/2,.72,tr("搜索 H = 453.74 s","Search H = 453.74 s"),ha="center",fontsize=8,color=C["gated"])
    for x,label,ha in zip(pos,["LKP 14:45:00","CST 15:45:00","H 15:52:33.740"],["left","center","right"]):
        tx.text(x,.25,label,ha=ha,va="top",fontsize=7.7)
    fig.text(.5,.010,tr("物理时间轴（非等比例）","Physical timeline (not to scale)"),
             ha="center",va="bottom",fontsize=7,color=C["muted"])
    return fig


def caption_text(cfg,d):
    q=d["qa"]; counts=q["native_frames"]
    mass=q["CST_special_mass"]
    nonfinite=", ".join(str(x["nonfinite"]) for x in counts)
    return f"""# G1 题注及数据说明

中文：真实历史环境下的目标漂移预测与无人机概率搜索任务总览。
(a) 基于2025年8月12日Lake Ontario历史HRRR风场及LOOFS水流、Leeway PIW-2模型生成的500粒子漂移预测；细线为按固定ID规则选择的{len(q['example_trajectory_ids'])}条示例粒子轨迹。
(b) CST时刻初始格网概率质量及物理八邻接代表规划航迹（C0 / completion_J，H2 H30，seed 3101）。
物理搜索航时453.74 s，观测49次，规划算法预算30 s（共同S30初始化另计）。
末点为物理时域截止的实际末位置，虚线为未执行的计划末段。
该图为真实历史环境重建仿真，不是实际飞行或目标GPS记录；覆盖与探测概率为未标定代理。

English: Target-drift prediction and UAV probabilistic search in a reconstructed historical environment.
(a) Leeway particle ensemble for the Lake Ontario PIW-2 case (12 August 2025, seed 3101).
(b) Initial cell probability mass at CST and the representative eight-connected planned trajectory over the fixed horizon.
The dashed tail, if present, is unflown. This is simulation, not a field-flight record.

核验附注（写作参考，不必全部放在正式图注中）：
- J={q['J']:.9f}，Pd={q['Pd']*100:.6f}%，同一代表路线。
- CST可搜索质量={q['CST_searchable_mass']:.9f}；特殊状态质量={json.dumps(mass,ensure_ascii=False)}。
- 三个原生帧缺少有限坐标的粒子数（不造点）={nonfinite}。
- 面板(b)是CST初始质量与整条规划路线的叠加，不是搜索后的概率场。
- 原H2协议下核验有效，非H4严格外层30秒协议；不据此推断严格实时外层保证。
- 未绘制海岸线、未核验风流箭头、真实人员轨迹或实际目标发现点。
"""


def provenance(cfg,d,args,font,out):
    files=[d["src"] / name for name in read(d["src"]/"manifest.json")["files"]]
    files.extend([d["src"]/"manifest.json",d["run"]/"record.json",d["run"]/"result.json",
                  CONFIG,Path(__file__),HERE/"figure_style.py"])
    try:
        head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip()
    except (OSError,subprocess.CalledProcessError):
        head=None
    return dict(figure="G1",identity=cfg["identity"],evidence_commit=cfg["evidence_commit"],
        local_git_head=head,case=cfg["case"],run_id=cfg["run_id"],language=args.lang,font=font,
        dpi=args.dpi,figure_mm=[cfg["style"]["width_mm"],cfg["style"]["height_mm"]],
        projection="AEQD, WGS84; centered at CSP; east/north in metres",
        dependencies={k:importlib.metadata.version(k) for k in ("numpy","matplotlib","pyproj")},
        sources={p.resolve().relative_to(REPO).as_posix():sha(p) for p in files},
        output_files={p.name:sha(p) for p in out.iterdir() if p.is_file()})


def main():
    cfg=read(CONFIG)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check",action="store_true",help="Validate real data and replay only; do not draw.")
    ap.add_argument("--lang",choices=("zh","en"),default=cfg["style"]["language"])
    ap.add_argument("--font",help="Exact installed font family; no bundled fonts")
    ap.add_argument("--dpi",type=int,default=cfg["style"]["dpi"])
    ap.add_argument("--out",type=Path,default=OUTPUT_ROOT/"local_r1",help="New directory under 01_data_driven/G1")
    args=ap.parse_args()
    require(300<=args.dpi<=1200,"Use 300–1200 dpi")
    d=load_verified(cfg)
    print(json.dumps(d["qa"],ensure_ascii=False,indent=2))
    if args.check:
        print("PASS: verified source bytes and dual replay; no images written.")
        return
    font=configure(args.lang,args.font)
    dest=args.out.resolve()
    require(OUTPUT_ROOT.resolve() in dest.parents and not dest.exists(),
            "Output must be a fresh child directory under 01_data_driven/G1. Use local_r2 for revisions.")
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix=".render_",dir=dest.parent))
    fig=None
    try:
        # Missing glyphs are a hard failure: thesis figures must not contain boxes.
        with warnings.catch_warnings():
            warnings.filterwarnings("error",message=r"Glyph .* missing from (font|current font)")
            fig=build_figure(cfg,d,args.lang)
            fig.canvas.draw()
            stem=temp/"G1_task_overview"
            for ext in ("pdf","svg","png"):
                fig.savefig(stem.with_suffix("."+ext),dpi=args.dpi,facecolor="white")
        (temp/"caption.md").write_text(caption_text(cfg,d),encoding="utf-8")
        (temp/"qa.json").write_text(json.dumps(d["qa"],ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        (temp/"G1_task_overview.provenance.json").write_text(
            json.dumps(provenance(cfg,d,args,font,temp),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        require(not dest.exists(),"Output directory appeared while rendering")
        temp.rename(dest)
        print("Rendered:",dest,"font:",font)
    except BaseException:
        print("Render attempt not published; diagnostic temporary directory:",temp,file=sys.stderr)
        raise
    finally:
        if fig is not None:plt.close(fig)


if __name__=="__main__":
    main()
