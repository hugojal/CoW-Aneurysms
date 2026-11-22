"""Figures of the streamline analysis (run flow_paths.py first).

Usage (mcp venv): python tools/postproc/flow_paths_figures.py [tag]
 fig_flow_paths_<tag>.png      streamlines of the six models, top view (anterior up), coloured by the inlet they come from;
                               streamlines that pass the neck patch (the parent artery next to the sac, same nodes in A and R) are drawn dark.
 fig_flow_territories_<tag>.png  where each inlet's flow goes: share of each inlet that ends in each arterial territory, per model.
 fig_flow_sac_<tag>.png        sac feeding, A against R: flux fraction visiting, time spent in the region, mean speed in it.
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

REPO = Path(__file__).resolve().parents[2]
D = REPO / "results/comparison/flow"
tag = sys.argv[1] if len(sys.argv) > 1 else "20261117"
J = json.loads((D / "flow_paths.json").read_text())
MODELS = [m for m in ("D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2") if m in J]
INL = {"ICA_R": "#EE6677", "ICA_L": "#4477AA", "BA": "#228833"}
COLM = {"D1": "#D55E00", "D2": "#0072B2", "H1": "#CC79A7", "H2": "#009E73"}


def inl_key(n):
    n = n.upper()
    return "BA" if "BA" in n.split("_")[-1] or n.endswith("_BA") else ("ICA_R" if "ICA_R" in n else "ICA_L")


def terr(n):
    n = n.upper().replace("OUTLET_", "")
    p = n.split("_")
    return p[0] if p[0] == "ACA" else f"{p[0]} {p[1]}"


# ---- fig 1: streamlines top view
fig, axes = plt.subplots(3, 2, figsize=(7.2, 9.2))
rng = np.random.default_rng(3)
allp = {}
for m in MODELS:
    z = np.load(D / f"streamlines_{m}.npz", allow_pickle=True); allp[m] = z
lim = None
for ax, m in zip(axes.ravel(order="C"), MODELS):
    z = allp[m]; path = z["path"] * 1e3; inl = z["inlet"]; names = [str(s) for s in z["inlet_names"]]; reg = z["inreg"]
    reg = reg[:, -1] if reg.ndim > 1 else reg
    n = len(path); sel = rng.choice(n, min(n, 900), replace=False)
    for dark in (False, True):
        segs = []; cols = []
        for i in sel:
            if bool(reg[i]) != dark: continue
            p = path[i]; ok = np.isfinite(p).all(1)
            # drop the repeated final point (finished seeds keep their last position)
            q = p[ok]; keep = np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]; q = q[keep]
            if len(q) < 2: continue
            segs.append(np.c_[q[:, 0], -q[:, 1]])
            cols.append(INL[inl_key(names[inl[i]])])
        if segs:
            ax.add_collection(LineCollection(segs, colors=cols if not dark else "k", linewidths=0.35 if not dark else 0.6, alpha=0.45 if not dark else 0.9))
    allxy = np.concatenate([np.c_[path[i][:, 0], -path[i][:, 1]] for i in sel[:200]])
    ax.set_xlim(np.nanmin(allxy[:, 0]) - 2, np.nanmax(allxy[:, 0]) + 2); ax.set_ylim(np.nanmin(allxy[:, 1]) - 2, np.nanmax(allxy[:, 1]) + 2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(m.replace("_", " ") + ("  (aneurysm)" if m.endswith("A") else ""), fontsize=9, color=COLM[m[:2]], fontweight="bold")
h = [plt.Line2D([0], [0], color=c, lw=2) for c in INL.values()] + [plt.Line2D([0], [0], color="k", lw=2)]
fig.legend(h, ["from right ICA", "from left ICA", "from basilar artery", "visits the neck patch (same stretch of the parent artery in A and R)"], loc="lower center", ncol=2, fontsize=8, frameon=False)
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(D / f"fig_flow_paths_{tag}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- fig 2: territories
T = ["ACA", "MCA R", "MCA L", "PCA R", "PCA L"]
fig, axes = plt.subplots(1, len(MODELS), figsize=(7.2, 2.7), sharey=True)
for ax, m in zip(axes, MODELS):
    r = J[m]; names = r["outlets"]
    mat = {k: np.zeros(len(T) + 1) for k in INL}
    for iname, v in r["per_inlet"].items():
        k = inl_key(iname)
        for j, o in enumerate(names):
            t = terr(o); mat[k][T.index(t) if t in T else len(T)] += v["fraction_to_outlet"][j] * v["inlet_flux_share"]
    bottom = np.zeros(len(T) + 1)
    for k, c in INL.items():
        ax.bar(range(len(T) + 1), mat[k], bottom=bottom, color=c, width=0.8); bottom += mat[k]
    ax.set_xticks(range(len(T) + 1)); ax.set_xticklabels(T + ["other"], rotation=60, ha="right", fontsize=7)
    ax.set_title(m.replace("_", " "), fontsize=8, color=COLM[m[:2]], fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False); ax.tick_params(labelsize=7)
axes[0].set_ylabel("share of the total flow", fontsize=8); axes[0].set_ylim(0, 0.42)
fig.legend(h[:3], ["from right ICA", "from left ICA", "from basilar"], loc="upper center", ncol=3, fontsize=7, frameon=False, bbox_to_anchor=(0.5, 1.07))
fig.tight_layout(); fig.savefig(D / f"fig_flow_territories_{tag}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

# ---- fig 3: sac feeding (A) and the neck patch with and without the aneurysm
met = [("flux_fraction_visiting", "share of the flow\nreaching the patch (%)", 100), ("flux_weighted_time_ms", "flow-weighted time\nin the patch (ms)", 1),
       ("mean_speed_in_region_m_s", "mean speed in the\npatch (mm/s)", 1000)]
fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.3))
for ax, (k, lab, f) in zip(axes[:3], met):
    for i, (A, Rm) in enumerate([("D1_A", "D1_R"), ("D2_A", "D2_R")]):
        if A not in J or "regions" not in J[A] or "regions" not in J.get(Rm, {}): continue
        va, vr = J[A]["regions"]["neck"][k] * f, J[Rm]["regions"]["neck"][k] * f; c = COLM[A[:2]]
        ax.bar(i * 3, va, color="white", edgecolor=c, hatch="//", width=1); ax.bar(i * 3 + 1, vr, color=c, width=1)
    ax.set_xticks([0.5, 3.5]); ax.set_xticklabels(["D1", "D2"], fontsize=8); ax.set_ylabel(lab, fontsize=7); ax.tick_params(labelsize=7); ax.spines[["top", "right"]].set_visible(False)
ax = axes[3]
for i, A in enumerate(["D1_A", "D2_A"]):
    if A in J and "regions" in J[A]:
        s = J[A]["regions"]["sac"]; ax.bar(i * 3, s["flux_fraction_visiting"] * 100, color=COLM[A[:2]], width=1)
ax.set_xticks([0, 3]); ax.set_xticklabels(["D1 sac", "D2 sac"], fontsize=8); ax.set_ylabel("share of the flow\nentering the sac (%)", fontsize=7); ax.tick_params(labelsize=7); ax.spines[["top", "right"]].set_visible(False)
fig.legend([plt.Rectangle((0, 0), 1, 1, fc="white", ec="k", hatch="//"), plt.Rectangle((0, 0), 1, 1, fc="0.5")], ["with aneurysm", "aneurysm removed"],
           loc="upper center", ncol=2, fontsize=7, frameon=False, bbox_to_anchor=(0.4, 1.08))
fig.tight_layout(); fig.savefig(D / f"fig_flow_sac_{tag}.png", dpi=220, bbox_inches="tight"); plt.close(fig)
print("wrote figures", tag)
