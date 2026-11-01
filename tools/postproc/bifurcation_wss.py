"""Mean wall shear stress around each bifurcation found by bifurcation_angles.py (area-weighted, wall within 4 mm).

Usage (project venv): python tools/postproc/bifurcation_wss.py <tag> [--radius 4]
Reads models/<ID>/4_results/<ID>_results_wall-fields_<tag>.npz and <ID>_results_bifurcation-angles_20261101.json
and adds "wss_mean_within_4mm_pa" to every bifurcation of that JSON.
"""
import argparse, json
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(); ap.add_argument("tag"); ap.add_argument("--radius", type=float, default=4.0)
a = ap.parse_args()
for M in ("D1_A", "D1_R", "D2_A", "D2_R"):
    d = np.load(REPO / f"models/{M}/4_results/{M}_results_wall-fields_{a.tag}.npz")
    v, F, w = d["vertices"] * 1000, d["faces"], d["wss"]
    c = np.array([v[f[f >= 0]].mean(0) for f in F])
    area = np.array([0.5 * np.linalg.norm(np.cross(v[f[f >= 0]], np.roll(v[f[f >= 0]], -1, 0)).sum(0)) for f in F])
    p = REPO / f"models/{M}/4_results/{M}_results_bifurcation-angles_20261101.json"
    b = json.loads(p.read_text())
    for k, x in b["bifurcations"].items():
        s = np.linalg.norm(c - np.array(x["point_mm"]), axis=1) < a.radius
        x[f"wss_mean_within_{a.radius:g}mm_pa"] = round(float((w[s] * area[s]).sum() / area[s].sum()), 2)
    p.write_text(json.dumps(b, indent=2))
    print(M, {k: x[f"wss_mean_within_{a.radius:g}mm_pa"] for k, x in b["bifurcations"].items()})
