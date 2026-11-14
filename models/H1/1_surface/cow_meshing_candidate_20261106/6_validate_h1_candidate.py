"""Print topology and centerline preflight checks for the supplied H1 candidates.

Run with the project environment:
  python 6_validate_h1_candidate.py

Exit code 1 means the cut/centerlines must not be used for a CFD mesh.
"""
import json
import math
from pathlib import Path

import pyvista as pv


HERE = Path(__file__).resolve().parent


def mesh_stats(path):
    mesh = pv.read(path).triangulate().clean(tolerance=0.0)
    connected = mesh.connectivity()
    ids = connected.cell_data.get("RegionId")
    components = len(set(ids.tolist())) if ids is not None else 1
    boundary_edges = int(mesh.n_open_edges)
    nonmanifold_edges = int(mesh.extract_feature_edges(
        feature_edges=False, manifold_edges=False, boundary_edges=False,
        non_manifold_edges=True,
    ).n_cells)
    return {
        "file": path.name,
        "points": int(mesh.n_points),
        "triangles": int(mesh.n_cells),
        "boundary_edges": boundary_edges,
        "nonmanifold_edges": nonmanifold_edges,
        "closed_manifold": boundary_edges == 0 and nonmanifold_edges == 0,
        "components": int(components),
    }


def centerline_stats(path):
    data = pv.read(path)
    rows = []
    for i in range(data.n_cells):
        cell = data.get_cell(i)
        points = cell.points
        length = sum(math.dist(points[j], points[j + 1]) for j in range(len(points) - 1))
        endpoint_distance = math.dist(points[0], points[-1]) if len(points) > 1 else 0.0
        rows.append({
            "path": i + 1,
            "points": int(len(points)),
            "length_mm": round(length, 4),
            "endpoint_distance_mm": round(endpoint_distance, 4),
            "valid": length >= 5.0 and endpoint_distance >= 5.0,
        })
    return rows


remesh_path = HERE / "2_remeshed_regenerated_candidate.vtp"
cut_path = HERE / "3_cut_open_regenerated_candidate.stl"
centerline_path = HERE / "1_centerlines_regenerated_candidate.vtp"
if not remesh_path.exists():
    remesh_path = HERE / "2_remeshed.vtp"
if not cut_path.exists():
    cut_path = HERE / "3_cut_open.stl"
if not centerline_path.exists():
    centerline_path = HERE / "1_centerlines.vtp"

remesh = mesh_stats(remesh_path)
cut = mesh_stats(cut_path)
paths = centerline_stats(centerline_path)
result = {
    "remeshed_surface": remesh,
    "cut_surface": cut,
    "centerline_file": centerline_path.name,
    "centerline_paths": paths,
    "centerline_path_count": len(paths),
    "invalid_centerline_paths": sum(not p["valid"] for p in paths),
    "pass": remesh["closed_manifold"]
            and cut["boundary_edges"] > 0 and cut["nonmanifold_edges"] == 0
            and all(p["valid"] for p in paths),
}
print(json.dumps(result, indent=2))
if not result["pass"]:
    raise SystemExit(1)
