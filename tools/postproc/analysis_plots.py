"""Extra analysis for the preliminary report: WSS distributions, wall-area fractions, mesh-round comparison.

Usage (project venv): python tools/postproc/analysis_plots.py <tag> <outdir>
Reads the wall-field .npz files of the current run (export_wall_fields.py) and the summary JSONs of the three
mesh rounds. Writes figures and analysis_<tag>.json to <outdir>.
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]
MODELS = ["D1_A", "D1_R", "D2_A", "D2_R"]
COL = {"D1_A": "#1f77b4", "D1_R": "#6baed6", "D2_A": "#d62728", "D2_R": "#fc9272"}
tag, outdir = sys.argv[1], Path(sys.argv[2])
outdir.mkdir(parents=True, exist_ok=True)


def face_areas(v, F):
    a = np.zeros(len(F))
    for i, f in enumerate(F):
        f = f[f >= 0]
        p = v[f]
        c = p.mean(0)
        a[i] = 0.5 * np.linalg.norm(np.cross(p - c, np.roll(p, -1, 0) - c), axis=1).sum() if False else \
            0.5 * np.linalg.norm(np.sum(np.cross(p, np.roll(p, -1, 0)), axis=0))
    return a * 1e6  # mm2


stats = {}
data = {}
for m in MODELS:
    d = np.load(REPO / f"models/{m}/4_results/{m}_results_wall-fields_{tag}.npz")
    a = face_areas(d["vertices"], d["faces"])
    w = d["wss"]
    o = np.argsort(w)
    cw = np.cumsum(a[o]) / a.sum()
    data[m] = (w[o], cw)
    q = lambda frac: float(w[o][np.searchsorted(cw, frac)])
    stats[m] = {
        "wall_area_mm2": float(a.sum()),
        "wss_area_mean_pa": float((w * a).sum() / a.sum()),
        "wss_median_pa": q(0.5), "wss_p95_pa": q(0.95), "wss_p99_pa": q(0.99), "wss_max_pa": float(w.max()),
        "area_frac_below_1pa": float(a[w < 1].sum() / a.sum()),
        "area_frac_above_7pa": float(a[w > 7].sum() / a.sum()),
        "area_frac_above_15pa": float(a[w > 15].sum() / a.sum()),
        "pressure_area_mean_pa": float((d["pressure"] * a).sum() / a.sum()),
    }

# 1. cumulative WSS distribution (area-weighted)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
for m in MODELS:
    w, cw = data[m]
    ls = "-" if m.endswith("A") else "--"
    ax[0].plot(w, cw * 100, ls, color=COL[m], label=m)
ax[0].set_xlim(0, 30); ax[0].set_xlabel("WSS (Pa)"); ax[0].set_ylabel("% of wall area below")
ax[0].axvline(1, color="grey", lw=0.6); ax[0].axvline(7, color="grey", lw=0.6)
ax[0].legend(); ax[0].set_title("Area-weighted cumulative WSS distribution")
x = np.arange(len(MODELS))
for j, (k, lab) in enumerate((("area_frac_below_1pa", "< 1 Pa"), ("area_frac_above_7pa", "> 7 Pa"), ("area_frac_above_15pa", "> 15 Pa"))):
    ax[1].bar(x + (j - 1) * 0.27, [stats[m][k] * 100 for m in MODELS], 0.27, label=lab)
ax[1].set_xticks(x); ax[1].set_xticklabels(MODELS); ax[1].set_ylabel("% of wall area")
ax[1].legend(); ax[1].set_title("Wall area in WSS bands")
fig.tight_layout(); fig.savefig(outdir / f"fig_wss_distribution_{tag}.png", dpi=200)

# 2. mesh rounds: mean and max WSS
rounds = {
    "R1 Gmsh tets": {"D1_A": (4.78, 29.9), "D1_R": (4.82, 31.9), "D2_A": (4.00, 34.3), "D2_R": (4.01, 26.7)},
}
r2 = {}
for m in MODELS:
    j = json.loads((REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_summary_poly_20261031.json").read_text())
    r2[m] = (j["wall_shear_stress_pa"]["area_avg"], j["wall_shear_stress_pa"]["facet_max"])
rounds["R2 cleaned, poly, no prisms"] = r2
r3 = {}
for m in MODELS:
    j = json.loads((REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_summary_{tag}.json").read_text())
    r3[m] = (j["wall_shear_stress_pa"]["area_avg"], j["wall_shear_stress_pa"]["facet_max"])
rounds["R3 Fluent Meshing, 5 prisms"] = r3
fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
for j, (rn, vals) in enumerate(rounds.items()):
    ax[0].bar(x + (j - 1) * 0.27, [vals[m][0] for m in MODELS], 0.27, label=rn)
    ax[1].bar(x + (j - 1) * 0.27, [vals[m][1] for m in MODELS], 0.27, label=rn)
for a_, t in zip(ax, ("Wall-averaged WSS (Pa)", "Maximum WSS, single cell (Pa)")):
    a_.set_xticks(x); a_.set_xticklabels(MODELS); a_.set_title(t)
ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(outdir / f"fig_mesh_rounds_{tag}.png", dpi=200)

(outdir / f"analysis_{tag}.json").write_text(json.dumps({"stats": stats, "rounds": rounds}, indent=2))
print(json.dumps(stats, indent=1))
