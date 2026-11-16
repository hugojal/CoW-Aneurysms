# H1 volume mesh — current: `H1_volume-mesh_fluent-meshing-3layers_tube-rebuild_mca-split_20261116.msh.h5`

**16/11/2026 (current): right MCA split restored.** Same chain on the new surface, with a smaller minimum size (`watertight_mesh.py --layers 3 --min 0.3 --max 1.2 --curv 24 --first 0.04`) because the second right M2 outlet is only 0.98 mm wide: 247,266 cells, minimum orthogonal quality 0.110, maximum aspect ratio 37.5, tetrahedra. The notes below are of the 16/11 mesh without the right split (superseded, in `archive/superseded/H1/2_volume-mesh/`).

Made on 16/11/2026 from the smooth tube rebuild of the surface (`../1_surface/NOTES.md`, docs/10 I-19), with the round-4 chain:
1. `tools/volume-mesh/gmsh_mesh.py H1 <surface> H1_volume-mesh_gmsh-poly-ready_tube-rebuild_20261115 --local-repair`: no self-intersections, 53,356 faces, 3.059 mL, minimum triangle quality 0.17 (`_report.json`; the `.bdf` is not used and was deleted).
2. `tools/fluent-meshing/make_zoned_stl.py` -> `H1_volume-mesh_zones_tube-rebuild_20261115.stl`: 10 named openings, areas within 0.5-4.5 % of the openings JSON.
3. `tools/fluent-meshing/watertight_mesh.py <zones.stl> <out.msh.h5> --layers 3 --min 0.45 --max 1.2 --curv 24 --first 0.04` (the 0.04 mm first layer kept from the 15/11 thr025 mesh, where 0.05 mm gave quality 0.0996).

**Result:** 177,813 cells (3 prism layers + tetrahedra), minimum orthogonal quality 0.102, maximum aspect ratio 35, surface skewness at most 0.65. Solved on tetrahedra (no polyhedra conversion), as H2. Half the cells of the thr025 mesh (375k): the surface is smoother and has no bumps to resolve; H2 has 213k.

The "Boundary Layer Control/Arguments not found" messages in the meshing log are harmless: the script then creates the scoped prism control itself ("Created Scoped Prism: uniform_1", prisms generated).

The 15/11 thr025 meshes and their notes are in `archive/superseded/H1/2_volume-mesh/`.
