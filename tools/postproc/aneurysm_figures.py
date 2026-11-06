"""Figures that show where the aneurysm is, and simple comparison plots, for the report.

Usage (project venv): python tools/postproc/aneurysm_figures.py <tag> <outdir>
  reads models/<ID>/4_results/<ID>_results_wall-fields_<tag>.npz and the summary JSONs (same tag)
Writes to <outdir>:
  fig_aneurysm_location_<tag>.png  whole models, aneurysm in red (A) or the repaired wall in orange (R)
  fig_aneurysm_closeup_<tag>.png   WSS around the aneurysm, same camera for A and R, dome / repair outlined
  fig_wss_ring_<tag>.png           WSS on the ring from above, zoomed (inlet tubes cut off), neck / repair outlined
  fig_flow_split_simple_<tag>.png  share of the inflow per territory against the healthy range
  fig_region_wss_simple_<tag>.png  mean WSS around the aneurysm site, with and without the aneurysm
The aneurysm (dome) is found as the part of the A wall that is not on the R wall (further than 0.25 mm), near the
aneurysm centre of the openings JSON; the repaired patch of R is the R wall inside the dome's neck line. The camera
looks at it from the direction where the most of it is visible (tested on 26 directions).
"""
import json, sys
from pathlib import Path
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pv.OFF_SCREEN = True
REPO = Path(__file__).resolve().parents[2]
tag, outdir = sys.argv[1], Path(sys.argv[2])
outdir.mkdir(parents=True, exist_ok=True)
PAT = {"D1": dict(name="Patient 1 (D1)", site="end of the internal carotid artery (labelled left)",
                  note="hard to see: it points sideways and down, under the vessels,\nso it is hidden in views from above"),
       "D2": dict(name="Patient 2 (D2)", site="middle cerebral artery bifurcation (labelled right)", note="")}
CLIM = (0, 15)


def load(m):
    d = np.load(REPO / f"models/{m}/4_results/{m}_results_wall-fields_{tag}.npz")
    v = d["vertices"] * 1000.0
    cells = np.hstack([np.r_[(f >= 0).sum(), f[f >= 0]] for f in d["faces"]])
    s = pv.PolyData(v, cells)
    s.cell_data["WSS (Pa)"] = d["wss"]
    return s


def centre(p):
    return np.array(json.loads((REPO / f"models/{p}_A/1_surface/{p}_A_openings_20261020.json").read_text())["aneurysm_centre_mm"])


def difference(a, b, c0, r=9.0, tol=0.25):
    """Cell ids of a further than tol from surface b and within r of c0 (the dome, or the repaired patch)."""
    cc = a.cell_centers().points
    near = np.linalg.norm(cc - c0, axis=1) < r
    _, closest = b.find_closest_cell(cc[near], return_closest_point=True)
    far = np.zeros(a.n_cells, bool)
    far[np.where(near)[0]] = np.linalg.norm(cc[near] - closest, axis=1) > tol
    # keep the largest connected piece (removes slivers where the two meshes differ slightly)
    ids = np.where(far)[0]
    sub = a.extract_cells(ids)
    sub.cell_data["orig"] = ids
    return np.asarray(sub.connectivity("largest").cell_data["orig"])


def under_dome(r_surf, a_surf, dome_ids, c0, slab=1.5):
    """Rebuilt patch: R-wall cells inside the dome's neck line, seen along the neck-plane normal (as roi_metrics.py)."""
    from matplotlib.path import Path as MPath
    neck = a_surf.extract_cells(dome_ids).extract_feature_edges(boundary_edges=True, feature_edges=False,
                                                                 manifold_edges=False, non_manifold_edges=False).points
    ctr = neck.mean(0); _, _, (e1, e2, nrm) = np.linalg.svd(neck - ctr)
    poly = np.c_[(neck - ctr) @ e1, (neck - ctr) @ e2][np.argsort(np.arctan2((neck - ctr) @ e2, (neck - ctr) @ e1))]
    cc = r_surf.cell_centers().points
    near = np.where((np.linalg.norm(cc - c0, axis=1) < 12) & (np.abs((cc - ctr) @ nrm) < slab))[0]
    ids = near[MPath(poly).contains_points(np.c_[(cc[near] - ctr) @ e1, (cc[near] - ctr) @ e2])]
    sub = r_surf.extract_cells(ids); sub.cell_data["orig"] = ids
    return np.asarray(sub.connectivity("largest").cell_data["orig"])  # drop pieces of neighbouring vessels


def best_direction(surf, target, c0, dist=60):
    """Camera direction (unit vector from c0 to the camera) where most of the target is visible."""
    dirs = [np.array(v, float) for v in
            [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]]
    best, score = None, -1
    for dv in dirs:
        dv /= np.linalg.norm(dv)
        p = pv.Plotter(window_size=(300, 300), off_screen=True)
        p.add_mesh(surf, color="white", lighting=False)
        p.add_mesh(target, color="red", lighting=False)
        p.camera.position = c0 + dist * dv; p.camera.focal_point = c0; p.camera.up = (0, 0, 1) if abs(dv[2]) < 0.9 else (0, 1, 0)
        img = p.screenshot(return_img=True); p.close()
        n = int(((img[..., 0] > 200) & (img[..., 1] < 60) & (img[..., 2] < 60)).sum())
        if n > score:
            best, score = dv, n
    return best


def place(p, c0, dv, dist):
    p.camera.position = c0 + dist * dv
    p.camera.focal_point = c0
    p.camera.up = (0, 0, 1) if abs(dv[2]) < 0.9 else (0, 1, 0)


def arrow_to(c0, dv, length=14.0):
    side = np.cross(dv, (0, 0, 1)) if abs(dv[2]) < 0.9 else np.cross(dv, (0, 1, 0))
    side /= np.linalg.norm(side)
    start = c0 + (0.55 * dv + 0.85 * side) * length
    return pv.Arrow(start=start, direction=(c0 - start), scale=np.linalg.norm(c0 - start) * 0.85, tip_length=0.25,
                    tip_radius=0.12, shaft_radius=0.04), start


models = {m: load(m) for m in ("D1_A", "D1_R", "D2_A", "D2_R")}
info = {}
for pat in ("D1", "D2"):
    c0 = centre(pat)
    dome_ids = difference(models[f"{pat}_A"], models[f"{pat}_R"], c0)
    patch_ids = under_dome(models[f"{pat}_R"], models[f"{pat}_A"], dome_ids, c0)
    dome = models[f"{pat}_A"].extract_cells(dome_ids)
    patch = models[f"{pat}_R"].extract_cells(patch_ids)
    focus = dome.cell_centers().points.mean(0)
    dv = best_direction(models[f"{pat}_A"], dome, focus)
    info[pat] = dict(dome=dome, patch=patch, focus=focus, dv=dv, dome_ids=dome_ids, patch_ids=patch_ids)
    print(pat, "dome cells", dome.n_cells, "patch cells", patch.n_cells, "view", np.round(dv, 2))

# 1. where is the aneurysm (whole models)
W = 900
p = pv.Plotter(shape=(2, 2), window_size=(2 * W, 2 * W), off_screen=True, border=False)
for i, pat in enumerate(("D1", "D2")):
    I = info[pat]
    for j, st in enumerate(("A", "R")):
        p.subplot(i, j)
        m = models[f"{pat}_{st}"]
        ids = I["dome_ids"] if st == "A" else I["patch_ids"]
        rest = m.extract_cells(np.setdiff1d(np.arange(m.n_cells), ids))
        p.add_mesh(rest, color="lightgrey", smooth_shading=True)
        if st == "A":
            p.add_mesh(I["dome"], color="red")
        else:
            p.add_mesh(I["patch"], color="orange")
        up = (0, 0, 1) if abs(I["dv"][2]) < 0.9 else (0, 1, 0)
        p.view_vector(I["dv"], viewup=up); p.reset_camera(); p.camera.zoom(1.15)
        p.add_text(f"{pat}_{st}", font_size=16, position="upper_left")
p.screenshot(str(outdir / f"fig_aneurysm_location_{tag}.png")); p.close()

# 2. close-ups of WSS, same camera for A and R
p = pv.Plotter(shape=(2, 2), window_size=(2 * W, 2 * W), off_screen=True, border=False)
for i, pat in enumerate(("D1", "D2")):
    I = info[pat]
    for j, st in enumerate(("A", "R")):
        p.subplot(i, j)
        m = models[f"{pat}_{st}"]
        near = m.extract_cells(np.where(np.linalg.norm(m.cell_centers().points - I["focus"], axis=1) < 12)[0])
        p.add_mesh(near, scalars="WSS (Pa)", cmap="viridis", clim=CLIM, show_scalar_bar=(i == 1 and j == 1),
                   scalar_bar_args=dict(title="Wall shear stress (Pa)", n_labels=4, fmt="%.0f"))
        edge_src = I["dome"] if st == "A" else I["patch"]
        p.add_mesh(edge_src.extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False),
                   color="red" if st == "A" else "orange", line_width=6)
        place(p, I["focus"], I["dv"], 45 if pat == "D1" else 30)
        p.add_text(f"{pat}_{st}", font_size=16, position="upper_left")
p.screenshot(str(outdir / f"fig_aneurysm_closeup_{tag}.png")); p.close()

# 2b. WSS on the whole ring, from above, zoomed on the ring (the long inlet tubes are cut off)
p = pv.Plotter(shape=(2, 2), window_size=(2 * W, 2 * W), off_screen=True, border=False)
for i, pat in enumerate(("D1", "D2")):
    I = info[pat]
    for j, st in enumerate(("A", "R")):
        p.subplot(i, j)
        m = models[f"{pat}_{st}"]
        ring = m.extract_cells(np.where(np.linalg.norm(m.cell_centers().points[:, :2], axis=1) < 48)[0])
        ring = ring.extract_cells(np.where(ring.cell_centers().points[:, 2] > -25)[0])
        p.add_mesh(ring, scalars="WSS (Pa)", cmap="viridis", clim=CLIM, show_scalar_bar=(i == 1 and j == 1),
                   scalar_bar_args=dict(title="Wall shear stress (Pa)", n_labels=4, fmt="%.0f"))
        edge_src = I["dome"] if st == "A" else I["patch"]
        p.add_mesh(edge_src.extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False),
                   color="red" if st == "A" else "orange", line_width=6)
        p.view_xy(); p.reset_camera(); p.camera.zoom(1.2)
        p.add_text(f"{pat}_{st}", font_size=16, position="upper_left")
p.screenshot(str(outdir / f"fig_wss_ring_{tag}.png")); p.close()

# 3. flow split against the healthy range (A14 / A3, docs/11)
HEALTHY = {"ACA": (24, 28), "MCA": (50, 52), "PCA": (22, 24)}
fig, ax = plt.subplots(figsize=(7.5, 3.4))
names = ["D1_A", "D1_R", "D2_A", "D2_R"]
col = {"ACA": "#4c72b0", "MCA": "#dd8452", "PCA": "#55a868"}
for k, t in enumerate(("ACA", "MCA", "PCA")):
    lo, hi = HEALTHY[t]
    ax.axhspan(lo, hi, xmin=k / 3 + 0.02, xmax=(k + 1) / 3 - 0.02, color=col[t], alpha=0.18, lw=0)
    for i, m in enumerate(names):
        s = json.loads((REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_summary_{tag}.json").read_text())["mass_flow_kg_s"]
        tot = sum(v for kk, v in s.items() if kk.startswith("inlet"))
        share = 100 * sum(-v for kk, v in s.items() if kk.startswith(f"outlet_{t.lower()}")) / tot
        ax.bar(k + (i - 1.5) * 0.18, share, 0.16, color=col[t], alpha=0.55 + 0.15 * i, edgecolor="black", lw=0.4)
        ax.text(k + (i - 1.5) * 0.18, 1, m.replace("_", "\n"), ha="center", va="bottom", fontsize=6)
ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["Front of the brain\n(ACA)", "Side of the brain\n(MCA)", "Back of the brain\n(PCA)"])
ax.set_ylabel("Share of the blood flow (%)")
ax.set_title("Where the blood goes. Shaded band = healthy range", fontsize=10)
fig.tight_layout(); fig.savefig(outdir / f"fig_flow_split_simple_{tag}.png", dpi=200); plt.close(fig)

# 4. WSS around the aneurysm site, A vs R
roi = json.loads((outdir / f"roi_aneurysm_region_{tag}.json").read_text())
fig, ax = plt.subplots(figsize=(4.6, 3.2))
for i, pat in enumerate(("D1", "D2")):
    a, r = roi[f"{pat}_A"]["wss_mean_pa"], roi[f"{pat}_R"]["wss_mean_pa"]
    ax.bar(i - 0.18, a, 0.34, color="#c44e52", label="with the aneurysm (A)" if i == 0 else None)
    ax.bar(i + 0.18, r, 0.34, color="#4c72b0", label="aneurysm removed (R)" if i == 0 else None)
ax.set_xticks([0, 1]); ax.set_xticklabels(["Patient 1 (D1)", "Patient 2 (D2)"])
ax.set_ylabel("Mean wall shear stress\naround the aneurysm site (Pa)")
ax.legend(fontsize=8, loc="upper right"); ax.set_ylim(0, max(v["wss_mean_pa"] for v in roi.values()) * 1.35)
ax.set_title("The wall is loaded more where the aneurysm grew\nonce the aneurysm is taken away", fontsize=9)
fig.tight_layout(); fig.savefig(outdir / f"fig_region_wss_simple_{tag}.png", dpi=200); plt.close(fig)
print("written to", outdir)
