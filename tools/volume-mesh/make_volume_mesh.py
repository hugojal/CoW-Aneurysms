"""Tetrahedral volume mesh for Fluent from named zone STLs (fTetWild via pytetwild).

Gmsh could not be used: the 85k-triangle wall cannot be parametrised, and TetGen rejects the surface
(self-intersections). fTetWild tolerates both, but re-approximates the surface by a small epsilon.

Usage (project venv):
  python make_volume_mesh.py ZONES_DIR MODEL_ID OUT_DIR [--edge 0.5] [--eps 0.04]

ZONES_DIR holds inlet_*.stl, outlet_*.stl, wall.stl (mm). Writes in OUT_DIR:
  <ID>_<date>.bdf         Nastran, imported in Fluent (File > Import > NASTRAN > Bulkdata)
  <ID>_<date>_report.json zone tag -> name, counts, quality, surface deviation, volume
Boundary triangles are assigned to the zone whose STL is closest; PID = zone tag, fluid PID = 100.
Tetrahedra only: no prism layers (add inflation in Fluent Meshing if wanted).
"""
import argparse, glob, json, os, datetime
import numpy as np, trimesh, pytetwild

ap = argparse.ArgumentParser()
ap.add_argument("zones"); ap.add_argument("model"); ap.add_argument("out")
ap.add_argument("--edge", type=float, default=0.5, help="target edge length, mm")
ap.add_argument("--eps", type=float, default=0.04, help="surface tolerance, mm")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
base = os.path.join(a.out, f"{a.model}_{datetime.date.today():%Y%m%d}")

files = sorted(glob.glob(os.path.join(a.zones, "*.stl")))
names = [os.path.splitext(os.path.basename(f))[0] for f in files]
zmesh = {n: trimesh.load(f) for n, f in zip(names, files)}
whole = trimesh.util.concatenate(list(zmesh.values()))
whole.merge_vertices()
bb = float(np.ptp(whole.vertices, axis=0).max())

V, T = pytetwild.tetrahedralize(whole.vertices, whole.faces, edge_length_fac=a.edge / bb,
                                epsilon=a.eps / bb, optimize=True)
V = np.asarray(V); T = np.asarray(T)

# positive orientation
d = V[T[:, 1:]] - V[T[:, [0]]]
vol6 = np.einsum("ij,ij->i", d[:, 0], np.cross(d[:, 1], d[:, 2]))
neg = vol6 < 0
T[neg] = T[neg][:, [0, 2, 1, 3]]
vol = np.abs(vol6) / 6

# boundary faces = triangles used by one tet only
F = np.concatenate([T[:, [1, 2, 3]], T[:, [0, 3, 2]], T[:, [0, 1, 3]], T[:, [0, 2, 1]]])
key = np.sort(F, axis=1)
_, idx, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
B = F[idx[cnt == 1]]

# zone of each boundary triangle: nearest zone surface to its centroid
cen = V[B].mean(axis=1)
dist = np.stack([trimesh.proximity.closest_point(zmesh[n], cen)[1] for n in names])
zone = dist.argmin(axis=0) + 1
bd = dist.min(axis=0)

# quality: radius ratio, 1 for a regular tetrahedron
E = np.stack([np.linalg.norm(V[T[:, i]] - V[T[:, j]], axis=1) for i, j in [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]], axis=1)
def area(i, j, k):
    return 0.5 * np.linalg.norm(np.cross(V[T[:, j]] - V[T[:, i]], V[T[:, k]] - V[T[:, i]]), axis=1)
S = area(0, 1, 2) + area(0, 1, 3) + area(0, 2, 3) + area(1, 2, 3)
ratio = (3 * vol / S) / E.max(axis=1) * np.sqrt(24)

with open(base + ".bdf", "w") as f:
    f.write("$ %s, units mm, tetrahedra only; PID 100 fluid, PID 1..n boundary zones (see report.json)\n" % a.model)
    f.write("BEGIN BULK\n")
    for i, p in enumerate(V, 1):
        f.write("GRID    %8d        %16.9E%16.9E\n*       %16.9E\n" % (i, p[0], p[1], p[2]))
    eid = 1
    for t in T + 1:
        f.write("CTETRA  %8d%8d%8d%8d%8d%8d\n" % (eid, 100, t[0], t[1], t[2], t[3])); eid += 1
    for z, tri in zip(zone, B + 1):
        f.write("CTRIA3  %8d%8d%8d%8d%8d\n" % (eid, z, tri[0], tri[1], tri[2])); eid += 1
    for z in range(1, len(names) + 1):
        f.write("PSHELL  %8d%8d%8s\n" % (z, 1, "0.001"))
    f.write("PSOLID  %8d%8d\n" % (100, 1))
    f.write("MAT1    %8d%8s\nENDDATA\n" % (1, "1.0"))

dev = trimesh.proximity.closest_point(whole, V[np.unique(B)])[1]
rep = {"model": a.model, "units": "mm", "n_nodes": int(len(V)), "n_tets": int(len(T)), "n_boundary_tris": int(len(B)),
       "zone_pid": {str(i): n for i, n in enumerate(names, 1)} | {"100": "fluid"},
       "tris_per_zone": {n: int((zone == i).sum()) for i, n in enumerate(names, 1)},
       "volume_mL": float(vol.sum() / 1000), "input_volume_mL": float(whole.volume / 1000),
       "tet_shape_ratio_min": float(ratio.min()), "tet_shape_ratio_p1": float(np.percentile(ratio, 1)),
       "tet_volume_min_mm3": float(vol.min()), "edge_mean_mm": float(E.mean()),
       "surface_dev_mm_mean": float(dev.mean()), "surface_dev_mm_max": float(dev.max()),
       "boundary_to_zone_dist_max_mm": float(bd.max()), "edge_target_mm": a.edge, "eps_mm": a.eps}
json.dump(rep, open(base + "_report.json", "w"), indent=2)
print(json.dumps(rep, indent=2))
