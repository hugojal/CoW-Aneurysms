"""Sac centre and viewing frame of D1_A and D2_A for the ParaView close-ups (pv_flow_figures.py).

Usage (mcp venv): python tools/postproc/sac_frame.py  -> results/comparison/flow/sac_frame.json
sac = A nodes more than 0.8 mm from every R node; e1 = mean velocity of the parent-artery nodes within 1.5 mm of the sac;
e2 = neck-to-sac axis made normal to e1 (points to the dome); n = e1 x e2 (the camera looks along n, so the sac is seen side-on).
Also the outlet/inlet centres (m) of every model, for the inlet seeds.
"""
import json
from pathlib import Path
import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[2]; VOL = REPO / "results/comparison/flow/volume"
OPEN = {"D1_A": "D1_A/1_surface/D1_A_openings_20261020.json", "D1_R": "D1_A/1_surface/D1_A_openings_20261020.json",
        "D2_A": "D2_A/1_surface/D2_A_openings_aca2-open_20261101.json", "D2_R": "D2_R/1_surface/D2_R_openings_aca2-open_20261101.json",
        "H1": "H1/1_surface/H1_openings_tube-rebuild_mca-split_20261116.json", "H2": "H2/1_surface/H2_openings_mca-split_20261116.json"}


def load(m):
    g = pv.get_reader(str(VOL / f"{m}.case")).read().combine()
    return np.asarray(g.points, float), np.asarray(g.point_data["Velocity"], float)


out = {"inlets": {}, "sac": {}}
for m, f in OPEN.items():
    ops = json.loads((REPO / "models" / f).read_text())["openings"]
    out["inlets"][m] = [{"name": o["name"], "seed_centre_m": ((np.array(o["centre_mm"]) - 1.0 * np.array(o["outward_normal"])) * 1e-3).tolist(),
                         "radius_m": o["equivalent_diameter_mm"] * 0.5e-3} for o in ops if o["type"] == "inlet"]
for m in ("D1_A", "D2_A"):
    P, V = load(m); Pr, _ = load(m.replace("_A", "_R"))
    d, _ = cKDTree(Pr).query(P); sac = P[d > 0.8e-3]; c = sac.mean(0)
    nk = np.flatnonzero(cKDTree(sac).query(P)[0] < 1.5e-3); nk = nk[d[nk] <= 0.8e-3]
    e1 = V[nk].mean(0); e1 /= np.linalg.norm(e1)
    a = c - P[nk].mean(0); e2 = a - (a @ e1) * e1; e2 /= np.linalg.norm(e2); n = np.cross(e1, e2)
    rad = float(np.linalg.norm(sac - c, axis=1).max())
    out["sac"][m] = {"centre_m": c.tolist(), "neck_centre_m": P[nk].mean(0).tolist(), "e1_flow": e1.tolist(), "e2_dome": e2.tolist(), "normal": n.tolist(), "radius_m": rad}
    print(m, "radius mm", round(rad * 1e3, 2))
(REPO / "results/comparison/flow/sac_frame.json").write_text(json.dumps(out, indent=1)); print("ok")
