"""Figures for the current runs: WSS maps of every model and bar charts comparing the models.

Usage (project venv): python tools/postproc/plot_results.py <tag> <outdir>
  tag     run tag in the file names, e.g. preliminary-fluent-meshing_20261101
  reads   models/<ID>/4_results/<ID>_results_wall-fields_<tag>.npz (export_wall_fields.py)
          models/<ID>/3_fluent-setup/<ID>_fluent-setup_summary_<tag>.json (report_case.py)
"""
import json, sys
from pathlib import Path
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]
MODELS = ["D1_A", "D1_R", "D2_A", "D2_R"]
tag, outdir = sys.argv[1], Path(sys.argv[2])
outdir.mkdir(parents=True, exist_ok=True)
pv.OFF_SCREEN = True


def load(m):
    d = np.load(REPO / f"models/{m}/4_results/{m}_results_wall-fields_{tag}.npz")
    F = d["faces"]
    cells = np.hstack([np.r_[(f >= 0).sum(), f[f >= 0]] for f in F])
    mesh = pv.PolyData(d["vertices"] * 1000.0, cells)
    mesh.cell_data["WSS (Pa)"] = d["wss"]
    mesh.cell_data["p (Pa)"] = d["pressure"]
    return mesh


# 1. WSS maps, top view (superior, looking down -z) for every model, same colour range
meshes = {m: load(m) for m in MODELS if (REPO / f"models/{m}/4_results/{m}_results_wall-fields_{tag}.npz").exists()}
for field, clim, fname in (("WSS (Pa)", (0, 15), "wss"), ("p (Pa)", None, "pressure")):
    p = pv.Plotter(shape=(2, 2), window_size=(1600, 1400), border=False)
    for k, (m, mesh) in enumerate(meshes.items()):
        p.subplot(k // 2, k % 2)
        p.add_mesh(mesh, scalars=field, cmap="viridis" if fname == "wss" else "coolwarm", clim=clim,
                   scalar_bar_args={"title": field, "vertical": True, "fmt": "%.0f"})
        p.add_text(m, font_size=14)
        p.view_xy()
    p.screenshot(str(outdir / f"fig_{fname}_maps_{tag}.png"))
    p.close()

# 2. bar charts from the summaries
rows = {}
for m in MODELS:
    f = REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_summary_{tag}.json"
    if f.exists():
        rows[m] = json.loads(f.read_text())
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
names = list(rows)
x = np.arange(len(names))
ax[0].bar(x, [rows[m]["wall_shear_stress_pa"]["area_avg"] for m in names], color="#4C72B0")
ax[0].set_title("Wall-averaged WSS (Pa)")
ax[1].bar(x, [rows[m]["wall_shear_stress_pa"]["facet_max"] for m in names], color="#DD8452")
ax[1].set_title("Maximum WSS (Pa)")
groups = ["aca", "mca_l", "mca_r", "pca_l", "pca_r"]
w = 0.8 / len(groups)
for j, g in enumerate(groups):
    vals = []
    for m in names:
        fl = rows[m]["mass_flow_kg_s"]
        tin = sum(v for k, v in fl.items() if k.startswith("inlet"))
        vals.append(-sum(v for k, v in fl.items() if k.startswith("outlet_" + g)) / tin * 100)
    ax[2].bar(x + (j - 2) * w, vals, w, label=g.upper().replace("_", " "))
ax[2].set_title("Outlet flow split (% of inflow)")
ax[2].legend(fontsize=7, ncol=3)
for a in ax:
    a.set_xticks(x)
    a.set_xticklabels(names)
fig.tight_layout()
fig.savefig(outdir / f"fig_summary_bars_{tag}.png", dpi=200)
print("FIGURES", sorted(p.name for p in outdir.glob(f"fig_*{tag}.png")))

# 3. aneurysm region: close-up of A vs R and WSS inside a 6 mm sphere around the aneurysm centre
roi = {}
for pair, src in (("D1", "D1_A"), ("D2", "D2_A")):
    ctr = np.array(json.load(open(REPO / f"models/{src}/1_surface/{src}_openings_20261020.json"))["aneurysm_centre_mm"])
    p = pv.Plotter(shape=(1, 2), window_size=(1600, 750), border=False)
    for k, st in enumerate(("A", "R")):
        m = f"{pair}_{st}"
        if m not in meshes:
            continue
        mesh = meshes[m].compute_cell_sizes(length=False, volume=False)
        cc = mesh.cell_centers().points
        inside = np.linalg.norm(cc - ctr, axis=1) < 6.0
        area = mesh.cell_data["Area"][inside]; wss = mesh.cell_data["WSS (Pa)"][inside]
        roi[m] = {"area_mm2": float(area.sum()), "wss_mean_pa": float((wss * area).sum() / area.sum()),
                  "wss_p99_pa": float(np.percentile(wss, 99)), "wss_max_pa": float(wss.max())}
        clip = mesh.clip_box(bounds=(ctr[0] - 9, ctr[0] + 9, ctr[1] - 9, ctr[1] + 9, ctr[2] - 9, ctr[2] + 9), invert=False)
        p.subplot(0, k)
        p.add_mesh(clip, scalars="WSS (Pa)", cmap="viridis", clim=(0, 15), scalar_bar_args={"title": "WSS (Pa)", "fmt": "%.0f"})
        p.add_text(f"{m} (aneurysm region)", font_size=12)
        p.camera_position = [tuple(ctr + np.array([0, 0, 40])), tuple(ctr), (0, 1, 0)]
    p.screenshot(str(outdir / f"fig_aneurysm_region_{pair}_{tag}.png"))
    p.close()
(outdir / f"roi_aneurysm_region_{tag}.json").write_text(json.dumps(roi, indent=2))
print("ROI", json.dumps(roi))
