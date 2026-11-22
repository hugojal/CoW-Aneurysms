"""Flow inside the aneurysm sac: velocity vectors on a cut plane, pathlines that enter the sac, pathlines seeded inside it.

Usage (mcp venv: pyvista, scipy): python tools/postproc/flow_sac_detail.py [tag]
Needs results/comparison/flow/volume/<M>.case for D1_A, D1_R, D2_A, D2_R and streamlines_<M>.npz (flow_paths.py).
Cut plane: through the sac centroid, containing the mean parent-artery flow direction at the neck and the neck-to-sac axis.
Vectors: node velocity of the mesh nodes within a thin slab of the plane, projected on the plane (one arrow per 0.3 mm cell),
colour = full speed. Pathlines of the second column are the inlet-seeded paths that visit the sac, projected on the same plane.
Third column: paths seeded at random sac nodes and traced forward and backward (own IDW tracer, as flow_paths.py).
Writes results/comparison/flow/fig_flow_sac_detail_<tag>.png (+ _vectors_ and _3d_ variants if possible).
"""
import sys
from pathlib import Path
import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

REPO = Path(__file__).resolve().parents[2]
D = REPO / "results/comparison/flow"; VOL = D / "volume"
tag = sys.argv[1] if len(sys.argv) > 1 else "20261117"
INL = {"ICA_R": "#EE6677", "ICA_L": "#4477AA", "BA": "#228833"}
COLM = {"D1": "#D55E00", "D2": "#0072B2"}


def load(m):
    g = pv.get_reader(str(VOL / f"{m}.case")).read().combine()
    return np.asarray(g.points, float), np.asarray(g.point_data["Velocity"], float)


def inl_key(n):
    n = n.upper()
    return "BA" if n.split("_")[-1] == "BA" or n.endswith("_BA") else ("ICA_R" if "ICA_R" in n else "ICA_L")


class Field:
    def __init__(self, P, V):
        self.t = cKDTree(P); self.V = V

    def vel(self, x, k=8):
        d, i = self.t.query(x, k=k); w = 1.0 / np.maximum(d, 1e-7) ** 2
        return (self.V[i] * w[..., None]).sum(1) / w.sum(1)[:, None], d[:, 0]


def trace(F, x0, sign, ds, nmax, leave, stay):
    """Trace from x0 along sign*velocity; stop on leaving the fluid or after nmax steps; stay(x) False also stops."""
    x = x0.copy(); alive = np.ones(len(x), bool); out = [x.copy()]; spd = [np.zeros(len(x))]
    for _ in range(nmax):
        idx = np.flatnonzero(alive)
        if not len(idx): break
        v1, d0 = F.vel(x[idx]); s1 = np.linalg.norm(v1, axis=1); e1 = sign * v1 / np.maximum(s1, 1e-12)[:, None]
        v2, _ = F.vel(x[idx] + 0.5 * ds * e1); s2 = np.linalg.norm(v2, axis=1); e2 = sign * v2 / np.maximum(s2, 1e-12)[:, None]
        xn = x[idx] + ds * e2
        x[idx] = xn; sp = np.zeros(len(x)); sp[idx] = 0.5 * (s1 + s2); spd.append(sp)
        alive[idx[(d0 > leave) | (s1 < 1e-5) | ~stay(xn)]] = False
        out.append(x.copy())
    return np.stack(out, 1), np.stack(spd, 1)


models = ["D1_A", "D2_A"]
fig, axes = plt.subplots(2, 3, figsize=(7.4, 5.2))
rng = np.random.default_rng(5)
for row, m in enumerate(models):
    r = m.replace("_A", "_R")
    P, V = load(m); Pr, _ = load(r); F = Field(P, V)
    d, _ = cKDTree(Pr).query(P); sac = P[d > 0.8e-3]; c = sac.mean(0)
    ks = cKDTree(sac); nk_idx = np.flatnonzero(ks.query(P)[0] < 1.5e-3); nk_idx = nk_idx[d[nk_idx] <= 0.8e-3]   # parent-artery nodes next to the sac
    ncen = P[nk_idx].mean(0); upar = V[nk_idx].mean(0); e1 = upar / np.linalg.norm(upar)
    ax_ = c - ncen; e2 = ax_ - (ax_ @ e1) * e1
    if np.linalg.norm(e2) < 1e-4 * 0 + 1e-9: e2 = np.cross(e1, [0, 0, 1])
    e2 /= np.linalg.norm(e2); n = np.cross(e1, e2)
    rad = np.linalg.norm(sac - c, axis=1).max(); W = rad + 1.6e-3
    proj = lambda X: np.c_[(X - c) @ e1, (X - c) @ e2] * 1e3
    nn = cKDTree(P).query(P[::20], k=2)[0][:, 1]; leave = 2.5 * float(np.percentile(nn, 99))
    inside = lambda X: (np.abs((X - c) @ e1) < W * 2) & (np.abs((X - c) @ e2) < W * 2) & (np.abs((X - c) @ n) < W * 2)
    # --- slab vectors
    q = P - c; u, v, w = q @ e1, q @ e2, q @ n
    slab = (np.abs(w) < 0.25e-3) & (np.abs(u) < W * 1.6) & (np.abs(v) < W * 1.6)
    ii = np.flatnonzero(slab); cell = np.floor(np.c_[u[ii], v[ii]] / 0.3e-3).astype(int)
    _, first = np.unique(cell, axis=0, return_index=True); ii = ii[first]
    sp = np.linalg.norm(V[ii], axis=1); vp = np.c_[V[ii] @ e1, V[ii] @ e2]; nrm = np.maximum(np.linalg.norm(vp, axis=1), 1e-12)
    ax = axes[row, 0]
    outline = np.flatnonzero(np.abs(w) < 0.15e-3)
    xy = proj(P[outline]); ax.scatter(xy[:, 0], xy[:, 1], s=0.3, c="0.8", lw=0)
    qv = ax.quiver(u[ii] * 1e3, v[ii] * 1e3, vp[:, 0] / nrm, vp[:, 1] / nrm, sp * 100, cmap="viridis", pivot="mid", scale=28, width=0.004,
                   clim=(0, np.percentile(sp, 98) * 100))
    cb = fig.colorbar(qv, ax=ax, fraction=0.045, pad=0.01); cb.set_label("speed (cm/s)", fontsize=6.5); cb.ax.tick_params(labelsize=6)
    # --- inlet paths that visit the sac
    z = np.load(D / f"streamlines_{m}.npz", allow_pickle=True); path = z["path"].astype(float)
    vis = z["inreg"][:, 0]; names = [str(s) for s in z["inlet_names"]]; inl = z["inlet"]
    ax = axes[row, 1]; ax.scatter(xy[:, 0], xy[:, 1], s=0.3, c="0.88", lw=0)
    segs = []; cols = []
    for i in np.flatnonzero(vis)[:: max(1, int(vis.sum() / 120))]:
        p = path[i]; p = p[np.isfinite(p).all(1)]
        if len(p) < 2: continue
        k = inside(p)
        if k.sum() < 2: continue
        a = proj(p); idx = np.flatnonzero(k)
        for sgm in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
            if len(sgm) > 1: segs.append(a[sgm]); cols.append(INL[inl_key(names[inl[i]])])
    ax.add_collection(LineCollection(segs, colors=cols, linewidths=0.7, alpha=0.8))
    # --- paths seeded inside the sac
    ax = axes[row, 2]; ax.scatter(xy[:, 0], xy[:, 1], s=0.3, c="0.88", lw=0)
    sd = sac[rng.choice(len(sac), min(220, len(sac)), replace=False)]
    sd = sd[np.linalg.norm(F.vel(sd)[0], axis=1) > 1e-5]
    stay = lambda X: inside(X)
    pf, sf = trace(F, sd, +1, 0.04e-3, 2500, leave, stay); pb, sb = trace(F, sd, -1, 0.04e-3, 2500, leave, stay)
    segs = []; cs = []
    for pp, ss in ((pf, sf), (pb, sb)):
        for i in range(len(pp)):
            a = proj(pp[i]); s_ = 0.5 * (ss[i][1:] + ss[i][:-1]) * 100
            segs.append(np.stack([a[:-1], a[1:]], 1)); cs.append(s_)
    segs = np.concatenate(segs); cs = np.concatenate(cs); ok = np.abs(segs).max(axis=(1, 2)) < W * 1e3 * 2
    lc = LineCollection(segs[ok], array=cs[ok], cmap="viridis", linewidths=0.6, alpha=0.9); lc.set_clim(0, np.percentile(cs[ok], 98))
    axes[row, 2].add_collection(lc)
    cb = fig.colorbar(lc, ax=axes[row, 2], fraction=0.045, pad=0.01); cb.set_label("speed (cm/s)", fontsize=6.5); cb.ax.tick_params(labelsize=6)
    sp_ = proj(sac); lo = sp_.min(0) - 2.2; hi = sp_.max(0) + 2.2; mid = (lo + hi) / 2; h = (hi - lo).max() / 2; lo = mid - h; hi = mid + h
    for j in range(3):
        a = axes[row, j]; a.set_xlim(lo[0], hi[0]); a.set_ylim(lo[1], hi[1]); a.set_aspect("equal"); a.axis("off")
    axes[row, 0].text(-0.02, 0.5, m.replace("_", " "), transform=axes[row, 0].transAxes, rotation=90, ha="right", va="center", fontsize=9, fontweight="bold", color=COLM[m[:2]])
    print(m, "sac nodes", len(sac), "radius mm", round(rad * 1e3, 2), "vis paths", int(vis.sum()), "slab arrows", len(ii), flush=True)
for j, t in enumerate(["velocity vectors on the cut plane\n(arrow direction in plane, colour = speed)", "pathlines that enter the sac\n(coloured by inlet; same plane, projected)",
                       "pathlines seeded inside the sac\n(forward and backward, projected)"]):
    axes[0, j].set_title(t, fontsize=7.5)
fig.legend([plt.Line2D([0], [0], color=c, lw=2) for c in INL.values()], ["from right ICA", "from left ICA", "from basilar"], loc="lower center", ncol=3, fontsize=7, frameon=False)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(D / f"fig_flow_sac_detail_{tag}.png", dpi=220, bbox_inches="tight")
print("wrote", D / f"fig_flow_sac_detail_{tag}.png")
