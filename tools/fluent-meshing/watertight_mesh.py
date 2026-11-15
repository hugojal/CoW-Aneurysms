"""Fluent Meshing, Watertight Geometry workflow, scripted with PyFluent (Fluent 2026 R1, ansys-fluent-core 0.43).

Input: a multi-solid STL whose solids are the zones (`make_zoned_stl.py`), in mm.
Steps: import (mesh format, mm) -> local sizing (none) -> CFD surface mesh -> describe geometry (fluid only)
-> update boundaries (types from the zone names) -> update regions -> prism layers on the walls -> tetrahedral fill
-> write .msh.h5. Poly and poly-hexcore fills stop on a "non-manifold point contact" in these geometries, so
tetrahedra are used and Fluent converts them to polyhedra later (setup_steady_cow.py --poly).

Usage: python tools/fluent-meshing/watertight_mesh.py <zones.stl> <out.msh.h5> [--layers 3] [--min 0.4] [--max 1.2]
       [--curv 24] [--first 0.05] [--rate 1.2] [--bl uniform|smooth-transition] [--growth 1.3]
Notes on the PyFluent API: set arguments with `task.<arg>.set_state(value)`, run with `task.execute()`; the import
needs `file_format = "Mesh"`, `mesh_file_name`, `mesh_unit`; the boundary layer is only applied when added with
`add_boundary_layers.add_child_and_update(defer_update=False)`.
"""
import argparse
from pathlib import Path
import ansys.fluent.core as pf

ap = argparse.ArgumentParser()
ap.add_argument("stl"); ap.add_argument("out")
ap.add_argument("--layers", type=int, default=5)
ap.add_argument("--min", type=float, default=0.35)
ap.add_argument("--max", type=float, default=1.0)
ap.add_argument("--curv", type=float, default=24.0)
ap.add_argument("--first", type=float, default=0.05)
ap.add_argument("--rate", type=float, default=1.2)
ap.add_argument("--bl", default="uniform")
ap.add_argument("--growth", type=float, default=1.3)
ap.add_argument("--keep-open", action="store_true", help="skip the explicit Fluent shutdown after writing the mesh")
a = ap.parse_args()
stl, out = str(Path(a.stl).resolve()), Path(a.out).resolve()

m = pf.launch_fluent(mode="meshing", dimension=3, precision="double", processor_count=4, ui_mode="no_gui")
w = m.watertight()


def run(task, **kw):
    for k, v in kw.items():
        node = task
        for part in k.split("__"):
            node = getattr(node, part)
        node.set_state(v)
    task.execute()


w.import_geometry.file_format.set_state("Mesh")
run(w.import_geometry, mesh_file_name=stl, mesh_unit="mm")
run(w.add_local_sizing_wtm)
run(w.create_surface_mesh, cfd_surface_mesh_controls__min_size=a.min, cfd_surface_mesh_controls__max_size=a.max,
    cfd_surface_mesh_controls__growth_rate=1.2, cfd_surface_mesh_controls__curvature_normal_angle=a.curv)
run(w.describe_geometry, setup_type="The geometry consists of only fluid regions with no voids")
run(w.update_boundaries)
run(w.update_regions)
bl = w.add_boundary_layers
bl.face_scope.set_state({"grow_on": "only-walls", "regions_type": "fluid-regions"})
bl.local_prism_preferences.ignore_boundary_layers.set_state(False)
bl.number_of_layers.set_state(a.layers)
bl.offset_method_type.set_state(a.bl)
if a.bl == "uniform":
    bl.first_height.set_state(a.first)
bl.rate.set_state(a.rate)
bl.add_child_and_update(defer_update=False)
run(w.create_volume_mesh_wtm, volume_fill="tetrahedral", volume_fill_controls__growth_rate=a.growth)
if out.exists():
    out.unlink()
m.tui.file.write_mesh(str(out))
print("WROTE", out, vars(a))
if not a.keep_open:
    m.exit()
