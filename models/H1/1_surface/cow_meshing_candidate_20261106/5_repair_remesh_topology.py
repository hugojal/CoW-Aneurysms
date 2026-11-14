"""Test MeshFix on the H1 remeshed surface without changing source files.

Run with the project environment (requirements.txt):
  python 5_repair_remesh_topology.py

MeshFix can make this surface topologically closed while deleting real geometry.
The output is therefore named rejected; inspect the geometric-deviation report
and do not use it as a CFD input if the deviation exceeds 1 mm.
"""
import json
from pathlib import Path

import numpy as np
import pyvista as pv
import vtk
from pymeshfix import MeshFix


HERE = Path(__file__).resolve().parent
INPUT = HERE / "2_remeshed.vtp"
OUTPUT = HERE / "H1_surface-remesh_meshfix_test_rejected_20261114.stl"
REPORT = HERE / "H1_surface-remesh_meshfix_test_rejected_20261114.json"
if OUTPUT.exists() or REPORT.exists():
    raise FileExistsError("MeshFix test output already exists; choose new dated output names before rerunning.")


def quality(mesh):
    cleaned = mesh.triangulate().clean(tolerance=0.0)
    connected = cleaned.connectivity()
    region_ids = connected.cell_data.get("RegionId")
    components = int(np.unique(region_ids).size) if region_ids is not None else 1
    return {
        "points": int(cleaned.n_points),
        "triangles": int(cleaned.n_cells),
        "boundary_edges": int(cleaned.n_open_edges),
        "is_manifold": bool(cleaned.is_manifold),
        "components": components,
        "volume_mm3": float(abs(cleaned.volume)),
    }, cleaned


source = pv.read(INPUT)
before, source = quality(source)
fix = MeshFix(source, verbose=True)
fix.repair(joincomp=False, remove_smallest_components=False)
repaired = pv.PolyData(fix.points, fix.faces.reshape(-1, 4)[:, 1:])
after, repaired = quality(repaired)

def deviation_stats(reference, target):
    distance = vtk.vtkImplicitPolyDataDistance()
    distance.SetInput(repaired if target == "repaired" else source)
    values = np.fromiter(
        (abs(distance.EvaluateFunction(point)) for point in reference.points),
        dtype=float,
        count=reference.n_points,
    )
    return {
        "p95_mm": float(np.percentile(values, 95)),
        "p99_mm": float(np.percentile(values, 99)),
        "max_mm": float(values.max()),
        "points_over_0_5mm": int(np.count_nonzero(values > 0.5)),
    }

source_to_repaired = deviation_stats(source, "repaired")
repaired_to_source = deviation_stats(repaired, "source")
geometry_pass = max(source_to_repaired["max_mm"], repaired_to_source["max_mm"]) <= 1.0

if after["boundary_edges"] != 0 or not after["is_manifold"] or after["components"] != 1:
    raise RuntimeError(f"Topology repair did not pass: {after}")

repaired.save(OUTPUT, binary=True)
report = {
    "model": "H1",
    "input": INPUT.name,
    "output": OUTPUT.name,
    "method": "PyMeshFix MeshFix.repair(joincomp=False, remove_smallest_components=False)",
    "before": before,
    "after": after,
    "source_to_repaired_deviation": source_to_repaired,
    "repaired_to_source_deviation": repaired_to_source,
    "volume_change_percent": 100.0 * (after["volume_mm3"] / before["volume_mm3"] - 1.0),
    "geometry_deviation_limit_mm": 1.0,
    "geometry_pass": geometry_pass,
    "status": "REJECTED: topology repair deletes/removes geometry beyond the 1 mm acceptance limit" if not geometry_pass else "topology check passed only; branch ends remain closed and need new validated cuts",
}
REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
if not geometry_pass:
    raise SystemExit(2)
