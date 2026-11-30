"""Read-only per-observation posterior mass and physical path prefix helpers.

All weights are unconditional remaining probability. No planner, drift
generation, KDE, or post-hoc renormalization is involved.
"""
from __future__ import annotations
import numpy as np

SPECIAL_NAMES=("land","outside","inactive","unknown")


def require(ok,message):
    if not ok:
        raise ValueError(message)


def close(a,b,message,tol=1e-8):
    a,b=np.asarray(a),np.asarray(b)
    require(a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
            and np.allclose(a,b,atol=tol,rtol=0),message)


def reconstruct(data,score,n_cells,q,tol=1e-8):
    """Return K+1 ID weights, cell masses incl. special bins, and survival.

    The caller must independently validate the saved hit lists against the
    original physical model (G1 loader does this). The cell locations are the
    CURRENT frame, not the previous frame. k=0 has no sensing.
    """
    ids=np.asarray(data["trajectory_id"])
    initial=np.asarray(data["initial_weights"],dtype=float)
    cells=np.asarray(data["cell_ids"])
    K=len(score["observations"])
    require(ids.ndim==1 and len(np.unique(ids))==len(ids)
            and initial.shape==ids.shape and (initial>=0).all()
            and np.isfinite(initial).all(),"Invalid fixed particle IDs or weights")
    require(cells.shape==(K+1,len(ids)) and cells.dtype.kind in "iu"
            and np.all((cells>=0)&(cells<n_cells+4)),"Invalid archived cells")
    require(0<=q<=1,"Invalid q")
    close(initial.sum(),1.0,"Initial mass not one",tol)
    W=np.empty((K+1,len(ids)),dtype=float);W[0]=initial
    M=np.empty((K+1,n_cells+4),dtype=float)
    M[0]=np.bincount(cells[0],weights=W[0],minlength=n_cells+4)
    for k,obs in enumerate(score["observations"],start=1):
        require(obs["tick"]==k,"Nonsequential observation tick")
        idx=np.asarray(obs["sensed_particle_indices"],dtype=int)
        require(idx.ndim==1 and np.all((idx>=0)&(idx<len(ids)))
                and len(np.unique(idx))==len(idx),"Invalid hit indices")
        require(np.array_equal(ids[idx],np.asarray(obs["sensed_trajectory_ids"],dtype=ids.dtype)),
                "Hit ID mismatch")
        require(np.all(cells[k,idx]<n_cells),"Nonsearchable particle was sensed")
        W[k]=W[k-1]
        close(W[k].sum(),obs["mass_before"],"Pre-observation mass mismatch",tol)
        W[k,idx]*=1-q
        close(W[k].sum(),obs["mass_after"],"Post-observation mass mismatch",tol)
        close(W[k-1].sum()-W[k].sum(),obs["detected_mass"],"Detected mass mismatch",tol)
        M[k]=np.bincount(cells[k],weights=W[k],minlength=n_cells+4)
    S=W.sum(axis=1)
    close(M.sum(axis=1),S,"Grid plus special mass does not equal S",tol)
    close(S,score["survival"],"Survival differs from archived route",tol)
    close(W[-1],score["final_weights"],"Terminal weights differ",tol)
    require(np.all(np.diff(S)<=tol) and np.all(S>=-tol) and np.all(S<=1+tol),
            "Invalid probability sequence")
    close(S[1:].sum(),score["J"],"J mismatch",tol)
    close(1-S[-1],score["pd_final"],"Pd mismatch",tol)
    return W,M,S


def prefix_at(segments,t,tol=1e-8):
    """Clip the saved continuous path at physical time t, not waypoint index.

    For a terminal partial edge, actual_end_xy and end_time_s define the
    flown/planned-in-horizon portion; target_xy is deliberately not used.
    """
    require(len(segments)>0 and np.isfinite(t)
            and -tol<=t<=float(segments[-1]["end_time_s"])+tol,
            "Time outside archived horizon")
    require(abs(float(segments[0]["start_time_s"]))<=tol,"Missing initial segment")
    points=[np.asarray(segments[0]["start_xy"],float)]
    t=max(0.0,float(t))
    for s in segments:
        a,b=np.asarray(s["start_xy"],float),np.asarray(s["actual_end_xy"],float)
        begin,end=float(s["start_time_s"]),float(s["end_time_s"])
        require(end>begin and a.shape==b.shape==(2,) and np.isfinite(a).all()
                and np.isfinite(b).all(),"Invalid actual segment")
        close(points[-1],a,"Disconnected saved segment prefix",tol)
        if t<=begin+tol:
            break
        if t>=end-tol:
            points.append(b)
            if t<=end+tol:
                break
        else:
            points.append(a+(t-begin)/(end-begin)*(b-a))
            break
    return np.asarray(points)


def footprint_corners(position,heading,d):
    """Heading-oriented geometric proxy at exactly one observation event."""
    p,e=np.asarray(position,float),np.asarray(heading,float)
    require(p.shape==e.shape==(2,) and np.isfinite(p).all() and d>0,"Invalid footprint")
    close(np.linalg.norm(e),1.0,"Heading is not unit length")
    perpendicular=np.array([-e[1],e[0]])
    return np.array([p+d/2*(u*e+v*perpendicular)
                     for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
