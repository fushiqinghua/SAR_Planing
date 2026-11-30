"""G4b: observed mass evolution of the exact approved G1 historical route.

Run from repository root, in the existing maritime-sar plotting environment.
Only read and replay saved data. --check validates all 50 states and prefixes;
normal rendering exports four snapshots plus the complete survival curve.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import warnings

# Import G1 first: it sets Agg, PROJ_NETWORK and ASAR_OFFLINE before imports.
import plot_g1_task_overview as g1
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.font_manager import FontProperties, fontManager, weight_dict
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon,Rectangle
from matplotlib.ticker import MaxNLocator,ScalarFormatter
from figure_style import PALETTE as C,configure
from figure_replay import reconstruct,prefix_at,footprint_corners,SPECIAL_NAMES,close,require

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent/"01_data_driven"/"G4b"
CONFIG=HERE/"g4b_config.json"
REPO=g1.REPO
STEM="G4b_probability_evolution"


def verified(cfg):
    require(cfg["figure"]=="G4b" and cfg["schema"]==1
            and cfg["selected_ticks"]==[0,5,19,49],"Unexpected G4b protocol")
    gc=g1.read(HERE/cfg["g1_config"])
    # Reuse the already reviewed exact data identity, original loader,
    # independent scalar scorer and archived-hit verification from G1.
    d=g1.load_verified(gc)
    src,score=d["src"],d["score"]
    path=src/"particles.npz"
    g1.check_sha(path,gc["particle_sha256"])
    with np.load(path,allow_pickle=False) as archive:
        data={key:archive[key] for key in ("trajectory_id","initial_weights","cell_ids","time_utc")}
    ex=gc["expected"]; rows,cols=ex["rows"],ex["cols"]; n=rows*cols
    W,M,S=reconstruct(data,score,n,ex["q"],cfg["style"]["tol"])
    times=np.asarray([0.]+score["observation_times_s"],float)
    utc=np.asarray(data["time_utc"]).astype("datetime64[ns]")
    close((utc-utc[0])/np.timedelta64(1,"s"),times,"UTC and observation clock differ")
    close(times[-1],ex["H_s"],"H mismatch")
    prefixes=[]; centers=[]; corners=[]
    for k,t in enumerate(times):
        path_k=prefix_at(score["segments"],t)
        pos=np.asarray(score["observations"][k-1]["aircraft_xy"] if k else score["segments"][0]["start_xy"])
        close(path_k[-1],pos,f"Prefix endpoint differs at tick {k}")
        length=np.linalg.norm(np.diff(path_k,axis=0),axis=1).sum()
        close(length,ex["v_m_s"]*t,f"Prefix distance differs at tick {k}")
        prefixes.append(path_k);centers.append(pos)
        corners.append(footprint_corners(pos,score["observations"][k-1]["heading_xy"],ex["d_m"]) if k else None)
    centers=np.asarray(centers)
    pd=1-S
    # Only eliminate round-off-sized negatives such as -4.44e-16 at CST.
    pd_display=np.clip(pd,0,1)
    selected=[]
    for expected in cfg["expected_snapshots"]:
        k=expected["tick"]
        close([times[k],S[k],pd_display[k]],[expected["time_s"],expected["S"],expected["Pd"]],
              f"Frozen snapshot score differs at {k}")
        close(centers[k],expected["position_xy"],f"Frozen snapshot position differs at {k}")
        selected.append(dict(tick=k,time_s=float(times[k]),utc=str(utc[k]),S=float(S[k]),
            Pd=float(pd_display[k]),J_prefix=float(S[1:k+1].sum()),
            searchable_mass=float(M[k,:n].sum()),
            special_mass={name:float(M[k,n+i]) for i,name in enumerate(SPECIAL_NAMES)},
            aircraft_xy=centers[k].tolist(),
            sensed_ids=score["observations"][k-1]["sensed_trajectory_ids"] if k else [],
            interior_observation=bool(k and score["observations"][k-1]["fraction_of_edge"]<1-1e-8),
            prefix_distance_m=float(np.linalg.norm(np.diff(prefixes[k],axis=0),axis=1).sum())))
    grid=M[:,:n].reshape(len(times),rows,cols)
    close(grid[0],d["cst_grid"],"G1 and G4b CST cell maps differ")
    qa=dict(status="passed",figure="G4b",identity=cfg["identity"],
            G1_qa=d["qa"],all_observation_frames=len(times),selected=selected,
            mass_ledger="per-ID recurrence and all cell/special masses agree",
            path_prefixes="all 50 physical time positions and v*t distances agree",
            first_positive_tick=int(np.flatnonzero(pd_display>1e-8)[0]) if np.any(pd_display>1e-8) else None,
            all_selected_color_scale="linear probability mass percent, shared across four panels")
    return dict(g1_config=gc,verified_g1=d,W=W,M=M,S=S,pd=pd_display,times=times,utc=utc,
                grid=grid,prefixes=prefixes,centers=centers,corners=corners,qa=qa,trajectory_id=data["trajectory_id"])


def limits(data,view):
    ex=data["g1_config"]["expected"]; d=ex["d_m"];R,Cn=ex["rows"],ex["cols"]
    hx,hy=Cn*d/2,R*d/2
    if view=="full":
        # Include all footprint vertices and actual route geometry as well.
        xy=np.vstack([[-hx,-hy],[hx,hy],data["prefixes"][-1],
                      *[p for p in data["corners"] if p is not None]])
    else:
        # Common focus region from the union of ALL 50 positive-mass cells,
        # full route and every observation footprint, never per-panel zoom.
        r,c=np.nonzero(np.any(data["grid"]>0,axis=0))
        require(len(r)>0,"No searchable probability mass")
        left=-hx+c*d;top=hy-r*d
        xy=np.vstack([np.column_stack([left,top-d]),np.column_stack([left+d,top]),
                      data["prefixes"][-1],*[p for p in data["corners"] if p is not None]])
    lo,hi=xy.min(axis=0),xy.max(axis=0)
    center=(lo+hi)/2;radius=max(hi-lo)/2+d*.45
    return (float(center[0]-radius),float(center[0]+radius)),(float(center[1]-radius),float(center[1]+radius))


def heading_family(body_font, language):
    fallbacks = (
        ("Microsoft YaHei", "DengXian", "Noto Sans CJK SC", "Source Han Sans SC")
        if language == "zh" else ("DejaVu Serif",)
    )
    bold_families = {
        entry.name for entry in fontManager.ttflist
        if entry.style == "normal" and weight_dict.get(entry.weight, entry.weight) >= 700
    }
    return next((name for name in (body_font, *fallbacks) if name in bold_families), body_font)


def build(cfg,data,lang,view,heading_font):
    zh=lang=="zh";tr=lambda a,b:a if zh else b
    ink = "#000000"
    bold = FontProperties(family=heading_font, weight="bold")
    ex=data["g1_config"]["expected"];d=ex["d_m"];R,Cn=ex["rows"],ex["cols"]
    hx,hy=Cn*d/2,R*d/2
    xedges=np.linspace(-hx,hx,Cn+1);yedges=np.linspace(-hy,hy,R+1)
    ticks=cfg["selected_ticks"];xlim,ylim=limits(data,view)
    vmax=float(data["grid"][ticks].max()*100)
    require(vmax>0,"Empty color scale")
    norm=Normalize(0,vmax)
    cmap=LinearSegmentedColormap.from_list("g4b_mass",["#FFFFFF","#EAF3F6","#BCD7E1","#78AAB9","#316B88"])
    fig=plt.figure(figsize=(cfg["style"]["width_mm"]/25.4,cfg["style"]["height_mm"]/25.4))
    fig.text(.5,.985,tr("Lake Ontario  |  2025-08-12 UTC  |  seed 3101  |  同一八邻接航迹",
                       "Lake Ontario  |  2025-08-12 UTC  |  seed 3101  |  Same eight-connected path"),
             ha="center",va="top",fontsize=8.6,color=ink)
    # Fixed, equal-area axes; same position/scale across all four snapshots.
    locations=[(.105,.650),(.575,.650),(.105,.322),(.575,.322)]
    meshes=[]
    for i,(k,(x,y)) in enumerate(zip(ticks,locations,strict=True)):
        ax=fig.add_axes([x,y,.36,.282])
        ax.set_xlim(*xlim);ax.set_ylim(*ylim);ax.set_aspect("equal",adjustable="box")
        ax.xaxis.set_major_locator(MaxNLocator(4,prune="both"))
        ax.yaxis.set_major_locator(MaxNLocator(4,prune="both"))
        for axis in (ax.xaxis,ax.yaxis):
            formatter=ScalarFormatter(useOffset=False);formatter.set_scientific(False);axis.set_major_formatter(formatter)
        ax.tick_params(labelcolor=ink)
        if i<2: ax.tick_params(labelbottom=False)
        else: ax.set_xlabel(tr("东向距离 (m)","East (m)"),labelpad=2,color=ink)
        if i%2: ax.tick_params(labelleft=False)
        else: ax.set_ylabel(tr("北向距离 (m)","North (m)"),labelpad=2,color=ink)
        ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
        mesh=ax.pcolormesh(xedges,yedges,data["grid"][k,::-1]*100,norm=norm,cmap=cmap,
                  shading="flat",edgecolors="#DCE5EA",linewidth=.24,zorder=1)
        meshes.append(mesh)
        ax.add_patch(Rectangle((-hx,-hy),2*hx,2*hy,fill=False,edgecolor=C["muted"],
                               lw=.75,ls=(0,(4,3)),zorder=3))
        # Title uses same-route, post-observation values, not per-panel renormalization.
        sp=float(data["M"][k,R*Cn:].sum()*100)
        sp_label="<0.001" if 0<sp<.0005 else f"{sp:.3f}"
        title=f"({chr(97+i)})  k = {k}, t = {data['times'][k]:.2f} s"
        subtitle=tr(f"累计发现概率 {data['pd'][k]*100:.2f}%   特殊质量 {sp_label}%",
                    f"Pd {data['pd'][k]*100:.2f}%   special {sp_label}%")
        ax.set_title(title,loc="left",y=1,pad=12.5,fontproperties=bold,fontsize=8.6,color=ink)
        ax.text(0,1.008,subtitle,transform=ax.transAxes,ha="left",va="bottom",fontsize=8.6,color=ink)
        prefix=data["prefixes"][k]
        if k:
            ax.plot(prefix[:,0],prefix[:,1],color="white",lw=2.4,solid_joinstyle="round",zorder=5)
            ax.plot(prefix[:,0],prefix[:,1],color=C["c0_8"],lw=1.2,solid_joinstyle="round",zorder=6)
            obs=data["centers"][1:k+1]
            ax.scatter(obs[:,0],obs[:,1],s=6,facecolor="white",edgecolor=C["c0_8"],linewidth=.42,zorder=7)
            ax.add_patch(Polygon(data["corners"][k],closed=True,fill=False,edgecolor=C["gated"],
                                 lw=.9,ls=(0,(3,2)),zorder=8))
            ax.scatter(*data["centers"][k],marker="x" if k==ex["K"] else "o",s=32,
                       color=C["gated"],linewidth=1.25,zorder=10)
        ax.scatter(*data["centers"][0],marker="D",s=27,facecolors="white",edgecolors=C["c0_8"],
                   linewidth=1.1,zorder=9)
    handles=[
        Line2D([],[],color=C["c0_8"],lw=1.2,label=tr("规划前缀","Path prefix")),
        Line2D([],[],marker="o",mfc="white",mec=C["c0_8"],ms=3.6,ls="none",label=tr("观测点","Observations")),
        Line2D([],[],marker="D",mfc="white",mec=C["c0_8"],ms=4.7,ls="none",label="CSP"),
        Line2D([],[],marker="o",color=C["gated"],ms=4,ls="none",label=tr("当前点","Current point")),
        Line2D([],[],marker="x",color=C["gated"],ms=5,ls="none",label=tr("仿真末点","End at H")),
        Line2D([],[],color=C["gated"],ls=(0,(3,2)),lw=.9,label=tr("本次覆盖代理","Current footprint")),
    ]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.267),
               ncol=3,frameon=False,labelcolor=ink,columnspacing=1.4,handletextpad=.45,borderaxespad=0)
    ca=fig.add_axes([.235,.213,.53,.010]);cb=fig.colorbar(meshes[0],cax=ca,orientation="horizontal")
    cb.set_ticks(np.linspace(0,vmax,4));cb.outline.set_linewidth(.45)
    cb.ax.tick_params(labelsize=7.3,length=2,pad=1,labelcolor=ink)
    cb.set_label(tr("每格未发现概率质量 (%)","Undetected probability mass per cell (%)"),size=8,labelpad=1.5,color=ink)
    # Complete post-observation curve; points at common clock, connecting line
    # only a visual guide. No continuous expected-time area interpretation.
    ax=fig.add_axes([.115,.060,.785,.105])
    t,S=data["times"],data["S"]*100
    ax.plot(t,S,marker=".",ms=2.3,color=C["c0_8"],lw=1.15)
    ax.scatter(t[ticks],S[ticks],s=19,facecolor=C["gated"],edgecolor="white",linewidth=.45,zorder=4)
    for i,k in enumerate(ticks):
        ax.axvline(t[k],color=C["grid"],lw=.65,zorder=0)
        ax.annotate(f"{chr(97+i)}",xy=(t[k],S[k]),xytext=(0,-10 if k==0 else 5),
                    textcoords="offset points",ha="center",fontsize=7.4,color=ink)
    ax.set_xlim(-8,t[-1]+8);ax.set_ylim(0,105);ax.set_yticks([0,50,100])
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.tick_params(labelcolor=ink)
    ax.set_xlabel(tr("物理搜索时间 (s)","Physical search time (s)"),labelpad=2,color=ink)
    ax.set_ylabel(tr("未发现质量 (%)","Undetected mass (%)"),labelpad=2,color=ink)
    ax.set_title(tr("(e) 全观测时钟的未发现质量","(e) Undetected mass on the common clock"),
                 loc="left",fontproperties=bold,fontsize=9,pad=3,color=ink)
    ax.text(.985,.92,f"J = {data['S'][1:].sum():.4f}",transform=ax.transAxes,
            ha="right",va="top",fontproperties=bold,fontsize=8.4,color=ink)
    ax.grid(axis="y",color=C["grid"],linewidth=.45)
    ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    note=tr("四幅图共享坐标及线性色标；特殊质量另计，未重新归一化。",
            "Common axes and linear color scale; special mass retained, no renormalization.")
    if view=="focus":
        note=tr("统一局部视野（包含全部非零格），特殊质量另计。",
                "Shared focus (all nonzero cells); special mass retained separately.")
    fig.text(.5,.007,note,ha="center",va="bottom",fontsize=7.2,color=ink)
    data["qa"].update(view=view,xlim_m=xlim,ylim_m=ylim,color_scale_percent=[0,vmax])
    return fig


def write_csv(path,data):
    M,S,times=data["M"],data["S"],data["times"]
    n=data["grid"].shape[1]*data["grid"].shape[2]
    fields=["tick","time_s","utc","S","Pd","J_prefix","searchable_mass",*SPECIAL_NAMES,
            "aircraft_x_m","aircraft_y_m"]
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for k,t in enumerate(times):
            row=dict(tick=k,time_s=float(t),utc=str(data["utc"][k]),S=float(S[k]),
                     Pd=float(data["pd"][k]),J_prefix=float(S[1:k+1].sum()),
                     searchable_mass=float(M[k,:n].sum()),aircraft_x_m=float(data["centers"][k,0]),
                     aircraft_y_m=float(data["centers"][k,1]))
            row.update({name:float(M[k,n+i]) for i,name in enumerate(SPECIAL_NAMES)})
            writer.writerow(row)


def caption(data):
    return """# G4b 题注草稿

真实历史环境重建仿真中同一搜索航迹的未发现概率质量演化。
（a）搜索开始（CST，k=0）；（b）第5次观测后（46.30 s）；
（c）第19次观测后（175.94 s）；（d）第49次观测后（453.74 s，任务截止）。
四幅图均使用与G1相同的Lake Ontario 3101粒子档案和八邻接代表航迹，展示当前时刻每格未发现概率质量和截至该时刻的规划前缀。橙色虚线方形仅表示该时刻的航向方形探测代理；并非累计扫掠区域。特殊状态未发现质量保留于总质量S中，未在网格中强行归一化。（e）为全部公共观测时刻的未发现概率质量曲线，连线仅用于辅助阅读。该结果为历史环境驱动的仿真，不是实飞或实际发现事件。

English: Evolution of unconditional undetected probability mass along one planned trajectory in a reconstructed historical environment. Panels (a–d) show the initial state and the post-observation states at ticks 5, 19 and 49 on the same Lake Ontario seed-3101 route. The outlined square represents the geometric observation proxy at the displayed event, not cumulative coverage. Panel (e) shows the common-clock undetected mass. Special-state mass is retained; no renormalization is applied. The connected points are not an exact continuous-time MTTD integral.

核验附注：第19次观测发生于对角航段内部，末次观测位置为H截断实际末点。每个面板均只绘制对应时刻之前的规划前缀；0时刻无观测、无当前覆盖方形。各面板统一线性色标，色值为每格无条件未发现概率质量百分比。详细数值见 timeline.csv、qa.json。
"""


def fingerprint(path):
    b=Path(path).read_bytes()
    result={"sha256_bytes":hashlib.sha256(b).hexdigest()}
    if Path(path).suffix in (".py",".json",".md",".csv"):
        result["sha256_lf"]=hashlib.sha256(b.replace(b"\r\n",b"\n")).hexdigest()
    return result


def provenance(cfg,data,args,font,heading_font,out):
    d=data["verified_g1"];src=d["src"];run=d["run"]
    paths=[src/name for name in g1.read(src/"manifest.json")["files"]]
    paths += [src/"manifest.json",run/"record.json",run/"result.json",
              CONFIG,HERE/cfg["g1_config"],HERE/"figure_style.py",HERE/"figure_replay.py",
              HERE/"test_g4b_replay.py",HERE/"plot_g1_task_overview.py",Path(__file__)]
    try:
        head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=REPO,text=True).strip()
    except (OSError,subprocess.CalledProcessError):
        head=None
    return dict(figure="G4b",identity=cfg["identity"],source_review_commit=cfg["source_review_commit"],
        evidence_commit=data["g1_config"]["evidence_commit"],local_git_head=head,
        case=data["g1_config"]["case"],run_id=data["g1_config"]["run_id"],
        selected_ticks=cfg["selected_ticks"],font=font,heading_font=heading_font,language=args.lang,view=args.view,
        dpi=args.dpi,figure_mm=[cfg["style"]["width_mm"],cfg["style"]["height_mm"]],
        color_scale_percent=data["qa"]["color_scale_percent"],xlim_m=data["qa"]["xlim_m"],
        ylim_m=data["qa"]["ylim_m"],projection="AEQD WGS84 centered at CSP",
        dependencies={k:importlib.metadata.version(k) for k in ("numpy","matplotlib","pyproj")},
        sources={p.resolve().relative_to(REPO).as_posix():fingerprint(p) for p in paths},
        output_files={p.name:g1.sha(p) for p in out.iterdir() if p.is_file()})


def main():
    cfg=g1.read(CONFIG);style=cfg["style"]
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check",action="store_true")
    ap.add_argument("--lang",choices=("zh","en"),default=style["language"])
    ap.add_argument("--view",choices=("focus","full"),default=style["view"])
    ap.add_argument("--font");ap.add_argument("--dpi",type=int,default=style["dpi"])
    ap.add_argument("--out",type=Path,default=ROOT/"local_r1")
    args=ap.parse_args()
    require(300<=args.dpi<=1200,"Use 300–1200 dpi")
    data=verified(cfg)
    print(json.dumps(data["qa"],ensure_ascii=False,indent=2))
    if args.check:
        print("PASS: all 50 states, full probability ledger and physical prefixes verified; no images written.")
        return
    font=configure(args.lang,args.font)
    heading_font=heading_family(font,args.lang)
    out=args.out.resolve()
    require(ROOT.resolve() in out.parents and not out.exists(),
            "Use a new child directory of 01_data_driven/G4b")
    out.parent.mkdir(parents=True,exist_ok=True)
    tmp=Path(tempfile.mkdtemp(prefix=".render_",dir=out.parent));fig=None
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("error",message=r"Glyph .* missing from (font|current font)")
            fig=build(cfg,data,args.lang,args.view,heading_font);fig.canvas.draw()
            for ext in ("pdf","svg","png"):
                fig.savefig(tmp/(STEM+"."+ext),dpi=args.dpi,facecolor="white")
        write_csv(tmp/"timeline.csv",data)
        np.savez_compressed(tmp/"reconstructed_mass.npz",weights=data["W"],cell_mass=data["M"],
                            S=data["S"],time_s=data["times"],utc=data["utc"],
                            selected_ticks=np.asarray(cfg["selected_ticks"]),
                            trajectory_id=data["trajectory_id"])
        (tmp/"caption.md").write_text(caption(data),encoding="utf-8")
        (tmp/"qa.json").write_text(json.dumps(data["qa"],ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        (tmp/(STEM+".provenance.json")).write_text(
            json.dumps(provenance(cfg,data,args,font,heading_font,tmp),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        require(not out.exists(),"Output appeared during rendering")
        tmp.rename(out);print("Rendered:",out,"font:",font)
    except BaseException:
        print("Unpublished diagnostic output:",tmp,file=sys.stderr);raise
    finally:
        if fig is not None:plt.close(fig)


if __name__=="__main__":
    main()
