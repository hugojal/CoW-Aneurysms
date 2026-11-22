"""Ranking heat map of the aneurysm sites with only the variables declared at the start of the project, one healthy model (H2).

Usage (project venv): python tools/postproc/site_ranking_declared.py <out.png> [--healthy H2]
Variables (docs/08 section 2): angle, daughter/parent diameter ratio, mean WSS in the apex region, WSS relative to the parent artery,
WSS gradient, static and total pressure and speed at the impingement point. Rank 1 = highest of the five bifurcations of the model.
Rows: D1 R at the left ICA end, D2 R at the right MCA bifurcation, and the same bifurcation in the healthy model(s) given by --healthy.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]
COL = {"D1": "#D55E00", "D2": "#0072B2", "H1": "#CC79A7", "H2": "#009E73"}
VARS = [("angle_deg", "bifurcation\nangle"), ("diameter_ratio", "daughter /\nparent\ndiameter"), ("wss_mean_pa", "WSS\n(mean)"),
        ("wss_relative", "WSS /\nparent\nartery"), ("wss_grad_p99_pa_mm", "WSS\ngradient"), ("p_imp_pa", "static\npressure"),
        ("pt_imp_pa", "total\npressure"), ("v_imp_m_s", "velocity at\nimpingement")]
FLOW = [VARS[0], VARS[1], VARS[2], VARS[3], VARS[4], ("v_imp_m_s", "velocity at\nimpingement"), ("v_imp_over_U", "jet speed /\nparent\nvelocity"), ("U_ratio", "daughter /\nparent\nvelocity")]
SHORT = {"ICA terminus L": "ICA end L (D1 site)", "MCA bifurcation R": "MCA split R (D2 site)"}

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--healthy", nargs="+", default=["H2"]); ap.add_argument("--flow-only", action="store_true", help="drop the pressures, add flow variables (supervisor 18/11/2026)")
a = ap.parse_args()
if a.flow_only: VARS = FLOW
R = json.loads((REPO / "results/comparison/velocity/site_ranking.json").read_text())
rows = []
for b, d in (("ICA terminus L", "D1_R"), ("MCA bifurcation R", "D2_R")):
    rows.append((d, b))
    for h in a.healthy: rows.append((h, b))
G = np.full((len(rows), len(VARS)), np.nan)
for i, (m, b) in enumerate(rows):
    for j, (k, _) in enumerate(VARS):
        rk = R[m][k]["ranks"].get(b)
        if rk: G[i, j] = rk
fig, ax = plt.subplots(figsize=(7.2, 0.62 * len(rows) + 1.5))
im = ax.imshow(G, cmap="cividis_r", vmin=1, vmax=5, aspect="auto")
for i in range(G.shape[0]):
    for j in range(G.shape[1]):
        if G[i, j] == G[i, j]:
            ax.text(j, i, f"{int(G[i, j])}", ha="center", va="center", fontsize=11, fontweight="bold", color="white" if G[i, j] <= 2 or G[i, j] >= 4.5 else "black")
ax.set_xticks(range(len(VARS))); ax.set_xticklabels([v for _, v in VARS], fontsize=8); ax.xaxis.tick_top()
ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{m.replace('_', ' ')}  {SHORT[b].split(' (')[0]}" for m, b in rows], fontsize=9)
for t, (m, b) in zip(ax.get_yticklabels(), rows): t.set_color(COL[m[:2]])
n_h = len(a.healthy)
ax.axhline(n_h + 0.5, color="white", lw=3); ax.spines[:].set_visible(False); ax.tick_params(length=0)
cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02); cb.set_label("rank among the 5 bifurcations of the model (1 = highest)", fontsize=8)
cb.set_ticks([1, 2, 3, 4, 5]); cb.ax.tick_params(labelsize=8)
fig.suptitle("Where the aneurysm sites rank (D1 R: left ICA end; D2 R: right MCA split) and the same bifurcation in the healthy model", fontsize=9, y=0.995)
fig.tight_layout(); fig.savefig(a.out, dpi=250, bbox_inches="tight"); print("wrote", a.out)
