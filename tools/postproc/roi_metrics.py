"""Wall metrics per bifurcation and at the aneurysm site, as planned in docs/08 section 2.

Usage (project venv): python tools/postproc/roi_metrics.py <tag> <outdir>
       one model only (no aneurysm site, e.g. H2): ... <tag> <outdir> --model H2 <MODEL_results_bifurcation-angles_*.json>
Reads, per model: the wall fields (export_wall_fields.py, <tag>) and the bifurcation JSON (bifurcation_angles.py).
For every bifurcation:
  apex      = wall point closest to the bisector of the two daughter directions, within 1.5 parent diameters of
              the centreline junction (the flow divider, where the blood hits the wall)
  ROI       = wall within 1.5 parent diameters of the apex (docs/08 rule)
  parent    = wall around the parent centreline 1-4 parent radii upstream of the junction (reference)
  daughters = wall around each daughter centreline from 1 radius to 1 radius + 3 mm downstream
  metrics   = ROI mean WSS, 99th percentile WSS (used as "peak": the single-cell maximum is mesh dependent),
              ROI mean WSS / parent mean WSS (relative WSS), 99th percentile of the WSS gradient along the wall,
              static wall pressure at the apex, mean WSS on each daughter
At the aneurysm site, also the dome (A: A wall further than 0.25 mm from the R wall) and the rebuilt patch
(R: R wall inside the dome's neck line, seen along the neck plane normal): mean and 99th percentile WSS, relative WSS,
gradient. Writes <outdir>/roi_metrics_<tag>.json and prints a summary.
"""
import json, sys
from pathlib import Path
import numpy as np
import pyvista as pv

REPO = Path(__file__).resolve().parents[2]
tag, outdir = sys.argv[1], Path(sys.argv[2])
SITE = {"D1": "ICA terminus L", "D2": "MCA bifurcation R"}


def load(m):
    d = np.load(REPO / f"models/{m}/4_results/{m}_results_wall-fields_{tag}.npz")
    v = d["vertices"] * 1000.0
    cells = np.hstack([np.r_[(f >= 0).sum(), f[f >= 0]] for f in d["faces"]])
    s = pv.PolyData(v, cells)
    s.cell_data["wss"] = d["wss"]; s.cell_data["p"] = d["pressure"]
    s = s.compute_cell_sizes(length=False, volume=False)
    # WSS gradient along the wall (Pa/mm): point values, 3D gradient, tangential part
    sp = s.cell_data_to_point_data().compute_normals(cell_normals=False, auto_orient_normals=True)
    g = sp.compute_derivative(scalars="wss").point_data["gradient"]
    n = sp.point_data["Normals"]
    gt = g - (g * n).sum(1)[:, None] * n
    sp.point_data["grad"] = np.linalg.norm(gt, axis=1)
    s.cell_data["grad"] = sp.point_data_to_cell_data().cell_data["grad"]
    return s


def stats(s, ids):
    w, a, g = s.cell_data["wss"][ids], s.cell_data["Area"][ids], s.cell_data["grad"][ids]
    if len(ids) == 0:
        return None
    o = np.argsort(w); cw = np.cumsum(a[o]) / a.sum()
    return dict(area_mm2=round(float(a.sum()), 1), wss_mean=round(float((w * a).sum() / a.sum()), 2),
                wss_p99=round(float(w[o][min(np.searchsorted(cw, 0.99), len(o) - 1)]), 2),
                grad_p99=round(float(np.percentile(g, 99)), 1))


def tube(cc, p0, d, t0, t1, r):
    """Cells whose centre lies within r of the segment p0 + t d, t in [t0, t1]."""
    t = (cc - p0) @ d
    dist = np.linalg.norm(cc - p0 - np.outer(t, d), axis=1)
    return np.where((t >= t0) & (t <= t1) & (dist <= r))[0]


def under_dome(r_surf, a_surf, dome_ids, c0, slab=1.5):
    """Rebuilt patch: R-wall cells inside the neck line of the dome (the dome's edge on the A wall), seen along the
    normal of the plane fitted to the neck line, and within `slab` mm of that plane."""
    dome = a_surf.extract_cells(dome_ids)
    neck = dome.extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False,
                                      non_manifold_edges=False).points
    ctr = neck.mean(0); _, _, vt = np.linalg.svd(neck - ctr); e1, e2, nrm = vt
    ang = np.arctan2((neck - ctr) @ e2, (neck - ctr) @ e1)
    poly = np.c_[(neck - ctr) @ e1, (neck - ctr) @ e2][np.argsort(ang)]
    from matplotlib.path import Path as MPath
    cc = r_surf.cell_centers().points
    near = np.where((np.linalg.norm(cc - c0, axis=1) < 12) & (np.abs((cc - ctr) @ nrm) < slab))[0]
    inside = MPath(poly).contains_points(np.c_[(cc[near] - ctr) @ e1, (cc[near] - ctr) @ e2])
    ids = near[inside]
    sub = r_surf.extract_cells(ids); sub.cell_data["orig"] = ids
    return np.asarray(sub.connectivity("largest").cell_data["orig"])  # drop pieces of neighbouring vessels


def difference(a, b, c0, r=9.0, tol=0.25):
    cc = a.cell_centers().points
    near = np.where(np.linalg.norm(cc - c0, axis=1) < r)[0]
    _, cp = b.find_closest_cell(cc[near], return_closest_point=True)
    ids = near[np.linalg.norm(cc[near] - cp, axis=1) > tol]
    sub = a.extract_cells(ids)
    sub.cell_data["orig"] = ids
    return np.asarray(sub.connectivity("largest").cell_data["orig"])  # largest connected piece only


def bifurcation_rois(s, b):
    """ROI metrics of every bifurcation in the bifurcation JSON b, on the wall fields s."""
    cc = s.cell_centers().points
    res = {}
    for name, x in b["bifurcations"].items():
        J = np.array(x["point_mm"]); dirs = x["directions"]
        names = [k for k in dirs if k != "parent_back"]
        d1, d2 = np.array(dirs[names[0]]), np.array(dirs[names[1]]); par = np.array(dirs["parent_back"])
        bis = d1 + d2; bis /= np.linalg.norm(bis)
        D = x["diameters_mm"]["parent"]; r = D / 2
        # apex: the wall point closest to the bisector line within 1.5 parent diameters of the junction
        # (a ray along the bisector can slip between the daughters and hit a far wall)
        q = J + np.outer(np.linspace(0, 1.5 * D, 31), bis)
        _, cp = s.find_closest_cell(q, return_closest_point=True)
        apex = cp[np.argmin(np.linalg.norm(cp - q, axis=1))]
        roi = np.where(np.linalg.norm(cc - apex, axis=1) <= 1.5 * D)[0]
        parent = tube(cc, J, par, 1 * r, 4 * r, 1.4 * r)
        st = stats(s, roi); sp_ = stats(s, parent)
        k = np.argmin(np.linalg.norm(cc - apex, axis=1))
        dau = {}
        for nm_, dv in ((names[0], d1), (names[1], d2)):
            rd = x["diameters_mm"][nm_] / 2
            dau[nm_] = stats(s, tube(cc, J, dv, rd + r * 0.5, rd + r * 0.5 + 3.0, 1.4 * rd))
        res[name] = dict(apex_mm=[round(float(v), 2) for v in apex], roi=st, parent=sp_,
                         relative_wss=round(st["wss_mean"] / sp_["wss_mean"], 2) if sp_ else None,
                         apex_static_pressure_pa=round(float(s.cell_data["p"][k]), 1),
                         daughters_wss_mean={kk: (vv["wss_mean"] if vv else None) for kk, vv in dau.items()},
                         daughter_angles_to_parent_deg=x["daughter_angles_to_parent_deg"],
                         smaller_angle_daughter=x["smaller_angle_daughter"],
                         bifurcation_angle_deg=x["bifurcation_angle_deg"])
    return res


if len(sys.argv) > 3 and sys.argv[3] == "--model":
    # one model only (e.g. the healthy H2): python roi_metrics.py <tag> <outdir> --model H2 <bifurcation-angles.json>
    m, bj = sys.argv[4], Path(sys.argv[5])
    res = bifurcation_rois(load(m), json.loads(bj.read_text()))
    (outdir / f"roi_metrics_{m}_{tag}.json").write_text(json.dumps({m: {"bifurcations": res}}, indent=2))
    for k, v in res.items():
        print(f"{m} {k:20s} WSS mean {v['roi']['wss_mean']:.2f} p99 {v['roi']['wss_p99']:.1f} rel {v['relative_wss']} "
              f"grad p99 {v['roi']['grad_p99']:.1f} p apex {v['apex_static_pressure_pa']:.0f} daughters {v['daughters_wss_mean']}")
    sys.exit(0)

S = {m: load(m) for m in ("D1_A", "D1_R", "D2_A", "D2_R")}
out = {}
for m, s in S.items():
    b = json.loads((REPO / f"models/{m}/4_results/{m}_results_bifurcation-angles_20261101.json").read_text())
    out[m] = {"bifurcations": bifurcation_rois(s, b)}
# aneurysm site: dome (A) and rebuilt patch (R), relative to the parent of the site bifurcation
for pat in ("D1", "D2"):
    c0 = np.array(json.loads((REPO / f"models/{pat}_A/1_surface/{pat}_A_openings_20261020.json").read_text())["aneurysm_centre_mm"])
    dome = difference(S[f"{pat}_A"], S[f"{pat}_R"], c0)
    patch = under_dome(S[f"{pat}_R"], S[f"{pat}_A"], dome, c0)
    for st_, ids in (("A", dome), ("R", patch)):
        m = f"{pat}_{st_}"; q = stats(S[m], ids)
        ref = out[m]["bifurcations"][SITE[pat]]["parent"]["wss_mean"]
        q["relative_wss"] = round(q["wss_mean"] / ref, 2)
        out[m]["aneurysm_site"] = dict(bifurcation=SITE[pat], region="dome" if st_ == "A" else "rebuilt patch", **q)
(outdir / f"roi_metrics_{tag}.json").write_text(json.dumps(out, indent=2))

for m in out:
    print(f"\n{m}  (ROI = 1.5 parent diameters around the apex)")
    print(f"  {'bifurcation':20s} {'WSS mean':>8s} {'p99':>6s} {'rel':>5s} {'grad p99':>8s} {'p apex':>7s}  daughters mean WSS (smaller-angle *)")
    for k, v in out[m]["bifurcations"].items():
        dw = ", ".join(f"{kk}{'*' if kk == v['smaller_angle_daughter'] else ''} {vv}" for kk, vv in v["daughters_wss_mean"].items())
        print(f"  {k:20s} {v['roi']['wss_mean']:8.2f} {v['roi']['wss_p99']:6.1f} {v['relative_wss']:5.2f} {v['roi']['grad_p99']:8.1f} {v['apex_static_pressure_pa']:7.0f}  {dw}")
    a = out[m]["aneurysm_site"]
    print(f"  site {a['region']}: WSS mean {a['wss_mean']}, p99 {a['wss_p99']}, relative {a['relative_wss']}, grad p99 {a['grad_p99']}, area {a['area_mm2']} mm2")

# ranking chart (R models): mean WSS and 99th-percentile WSS gradient of every bifurcation ROI and of the rebuilt patch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axs = plt.subplots(2, 2, figsize=(10, 6))
for i, pat in enumerate(("D1", "D2")):
    o = out[f"{pat}_R"]
    names = list(o["bifurcations"]) + ["rebuilt patch"]
    for j, (key, lab) in enumerate((("wss_mean", "mean WSS (Pa)"), ("grad_p99", "WSS gradient, 99th pct (Pa/mm)"))):
        vals = [o["bifurcations"][n]["roi"][key] for n in names[:-1]] + [o["aneurysm_site"][key]]
        cols = ["#c44e52" if n in ("rebuilt patch", SITE[pat]) else "#8c8c8c" for n in names]
        ax = axs[i, j]; ax.barh(names, vals, color=cols); ax.invert_yaxis(); ax.set_xlabel(lab)
        ax.set_title(f"{pat}_R (red = aneurysm site)", fontsize=9)
fig.tight_layout(); fig.savefig(outdir / f"fig_site_ranking_{tag}.png", dpi=200)
