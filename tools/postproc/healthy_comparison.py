"""Figures comparing the healthy model with the diseased models (A and R), for the preliminary report.

Usage (project venv): python tools/postproc/healthy_comparison.py <outdir> [--dtag preliminary-round4_20261101]
                      [--htag preliminary-round4_20261113] [--hdate 20261113]
Reads
  D models: models/<ID>/3_fluent-setup/<ID>_fluent-setup_summary_<dtag>.json, wall fields (<dtag>),
            results/comparison/roi_metrics_<dtag>.json
  H1, H2:   the same files with <h1tag> / <htag>, results/comparison/roi_metrics_<ID>_<tag>.json
Writes to <outdir>
  fig_flow_split_all_<hdate>.png      share of the outflow to ACA / MCA / PCA, six models, healthy range shaded
  fig_wss_ring_compare_<hdate>.png    WSS on the ring from above, D1_R, D2_R, H1, H2, same colour scale
  fig_bifurcation_compare_<hdate>.png angle, mean WSS on the apex region and WSS / parent at the five main
                                      bifurcations, D1_R, D2_R, H2 (aneurysm sites starred)
Regions and metrics are those of roi_metrics.py (apex region = wall within 1.5 parent diameters of the apex).
"""
import argparse, json
from pathlib import Path
import numpy as np, pyvista as pv, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pv.OFF_SCREEN = True
REPO = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(); ap.add_argument("outdir")
ap.add_argument("--dtag", default="preliminary-round4_20261101"); ap.add_argument("--htag", default="preliminary-round4_20261113")
ap.add_argument("--hdate", default="20261113")
ap.add_argument("--h1tag", default="preliminary-round4_tube-rebuild_20261116")
a = ap.parse_args(); out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
TAG = {"D1_A": a.dtag, "D1_R": a.dtag, "D2_A": a.dtag, "D2_R": a.dtag, "H1": a.h1tag, "H2": a.htag}
COL = {"D1_R": "#c44e52", "D2_R": "#4c72b0", "H1": "#8e5ea8", "H2": "#55a868"}
SITE = {"D1_R": "ICA terminus L", "D2_R": "MCA bifurcation R"}
HEALTHY = {"ACA": (24, 28), "MCA": (50, 52), "PCA": (22, 24)}


def summary(m):
    return json.loads((REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_summary_{TAG[m]}.json").read_text())


# 1. flow split
fig, ax = plt.subplots(figsize=(8.2, 3.4))
names = ["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"]
tc = {"ACA": "#4c72b0", "MCA": "#dd8452", "PCA": "#55a868"}
w = 0.13
for k, t in enumerate(("ACA", "MCA", "PCA")):
    lo, hi = HEALTHY[t]
    ax.axhspan(lo, hi, xmin=k / 3 + 0.02, xmax=(k + 1) / 3 - 0.02, color=tc[t], alpha=0.18, lw=0)
    for i, m in enumerate(names):
        s = summary(m)["mass_flow_kg_s"]
        tot = sum(v for kk, v in s.items() if kk.startswith("inlet"))
        share = 100 * sum(-v for kk, v in s.items() if kk.startswith(f"outlet_{t.lower()}")) / tot
        x = k + (i - 2.5) * w
        ax.bar(x, share, w * 0.9, color=tc[t], alpha=min(0.45 + 0.1 * i, 1.0), edgecolor="black", lw=0.4,
               hatch="//" if m[0] == "H" else None)
        ax.text(x, share + 0.8, f"{share:.0f}", ha="center", va="bottom", fontsize=6)
        ax.text(x, 1, m.replace("_", "\n"), ha="center", va="bottom", fontsize=5.5)
ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["Front of the brain\n(ACA)", "Side of the brain\n(MCA)", "Back of the brain\n(PCA)"])
ax.set_ylabel("Share of the blood flow (%)"); ax.set_ylim(0, 72)
ax.set_title("Where the blood goes (hatched = healthy H1, H2). Shaded band = healthy range", fontsize=9)
fig.tight_layout(); fig.savefig(out / f"fig_flow_split_all_{a.hdate}.png", dpi=200); plt.close(fig)


# 2. WSS on the ring
def load(m):
    d = np.load(REPO / f"models/{m}/4_results/{m}_results_wall-fields_{TAG[m]}.npz")
    f = d["faces"]; cells = np.hstack([np.r_[(r >= 0).sum(), r[r >= 0]] for r in f])
    s = pv.PolyData(d["vertices"] * 1000.0, cells); s.cell_data["WSS (Pa)"] = d["wss"]; return s


W = 900
p = pv.Plotter(shape=(1, 4), window_size=(4 * W, W), off_screen=True, border=False)
for j, m in enumerate(("D1_R", "D2_R", "H1", "H2")):
    p.subplot(0, j); s = load(m)
    ring = s.extract_cells(np.where(np.linalg.norm(s.cell_centers().points[:, :2], axis=1) < 48)[0])
    ring = ring.extract_cells(np.where(ring.cell_centers().points[:, 2] > -25)[0])
    p.add_mesh(ring, scalars="WSS (Pa)", cmap="viridis", clim=(0, 15), show_scalar_bar=(j == 3),
               scalar_bar_args=dict(title="Wall shear stress (Pa)", n_labels=4, fmt="%.0f"))
    p.view_xy(); p.reset_camera(); p.camera.zoom(1.2)
    p.add_text({"D1_R": "D1_R (aneurysm removed)", "D2_R": "D2_R (aneurysm removed)", "H1": "H1 (healthy)", "H2": "H2 (healthy)"}[m],
               font_size=14, position="upper_left")
p.screenshot(str(out / f"fig_wss_ring_compare_{a.hdate}.png")); p.close()

# 3. bifurcations
D = json.loads((REPO / f"results/comparison/roi_metrics_{a.dtag}.json").read_text())
BIF = {m: D[m]["bifurcations"] for m in ("D1_R", "D2_R")}
for m, tg in (("H1", a.h1tag), ("H2", a.htag)):
    BIF[m] = json.loads((REPO / f"results/comparison/roi_metrics_{m}_{tg}.json").read_text())[m]["bifurcations"]
ORDER = ["ICA terminus L", "ICA terminus R", "MCA bifurcation L", "MCA bifurcation R", "Basilar tip"]
LAB = ["ICA end L", "ICA end R", "MCA split L", "MCA split R", "Basilar tip"]
PANELS = [("Angle between daughters (deg)", lambda b: b.get("bifurcation_angle_deg")),
          ("Mean WSS, apex region (Pa)", lambda b: b["roi"]["wss_mean"]),
          ("WSS / parent artery", lambda b: b.get("relative_wss"))]
fig, axs = plt.subplots(1, 3, figsize=(12, 3.3))
for ax, (title, get) in zip(axs, PANELS):
    for i, m in enumerate(("D1_R", "D2_R", "H1", "H2")):
        for k, n in enumerate(ORDER):
            x = k + (i - 1.5) * 0.2
            b = BIF[m].get(n)
            v = get(b) if b and "roi" in b else None
            if v is None:
                ax.text(x, 0, "n/a", ha="center", va="bottom", fontsize=5.5, rotation=90); continue
            ax.bar(x, v, 0.19, color=COL[m], label=m if k == 0 else None, edgecolor="black", lw=0.3)
            if SITE.get(m) == n: ax.text(x, v, "*", ha="center", va="bottom", fontsize=14, fontweight="bold")
    ax.set_xticks(range(5)); ax.set_xticklabels(LAB, rotation=30, ha="right", fontsize=8); ax.set_title(title, fontsize=9)
    if title.startswith("WSS /"): ax.axhline(1, color="grey", lw=0.6, ls="--")
axs[1].set_ylim(0, 16); axs[1].legend(fontsize=6.5, loc="upper center", ncol=4, columnspacing=0.8, handlelength=1.2)
fig.suptitle("Main bifurcations without aneurysms (D1_R, D2_R) and healthy (H1, H2). * = where the aneurysm grew; "
             "n/a = not in the model", fontsize=9)
fig.tight_layout(); fig.savefig(out / f"fig_bifurcation_compare_{a.hdate}.png", dpi=200); plt.close(fig)
print("written to", out)
