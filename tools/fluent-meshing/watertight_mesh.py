"""Fluent Meshing, Watertight Geometry workflow, scripted with PyFluent (Fluent 2026 R1, ansys-fluent-core 0.43).

Input: a multi-solid STL whose solids are the zones (`make_zoned_stl.py`), in mm.
Steps: import (mesh format, mm) -> local sizing (none) -> CFD surface mesh (min 0.35, max 1.0 mm, growth 1.2,
curvature normal angle 24 deg) -> describe geometry (fluid only) -> update boundaries (types from the zone names)
-> update regions -> 5 prism layers on the walls (uniform, first height 0.05 mm, rate 1.2) -> tetrahedral fill
(growth 1.3) -> write .msh.h5. Poly and poly-hexcore fills stop on a "non-manifold point contact" in these
geometries, so tetrahedra are used and Fluent converts them to polyhedra later (setup_steady_cow.py --poly).

Usage: python tools/fluent-meshing/watertight_mesh.py <zones.stl> <out.msh.h5>
Notes on the PyFluent API (it took a while to find): set arguments with `task.<arg>.set_state(value)`, run with
`task.execute()`; the import needs `file_format = "Mesh"`, `mesh_file_name`, `mesh_unit`; the boundary layer is
only applied when added with `add_boundary_layers.add_child_and_update(defer_update=False)`.
"""
import sys
from pathlib import Path
import ansys.fluent.core as pf

stl, out = str(Path(sys.argv[1]).resolve()), Path(sys.argv[2]).resolve()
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
run(w.create_surface_mesh, cfd_surface_mesh_controls__min_size=0.35, cfd_surface_mesh_controls__max_size=1.0,
    cfd_surface_mesh_controls__growth_rate=1.2, cfd_surface_mesh_controls__curvature_normal_angle=24.0)
run(w.describe_geometry, setup_type="The geometry consists of only fluid regions with no voids")
run(w.update_boundaries)
run(w.update_regions)
bl = w.add_boundary_layers
bl.face_scope.set_state({"grow_on": "only-walls", "regions_type": "fluid-regions"})
bl.local_prism_preferences.ignore_boundary_layers.set_state(False)
bl.number_of_layers.set_state(5)
bl.offset_method_type.set_state("uniform")
bl.first_height.set_state(0.05)
bl.rate.set_state(1.2)
bl.add_child_and_update(defer_update=False)
run(w.create_volume_mesh_wtm, volume_fill="tetrahedral", volume_fill_controls__growth_rate=1.3)
if out.exists():
    out.unlink()
m.tui.file.write_mesh(str(out))
print("WROTE", out)
m.exit()
