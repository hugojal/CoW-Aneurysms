# D2_R volume-mesh — 01/11/2026 (round 3, Fluent Meshing with prism layers)

Current mesh: `D2_R_volume-mesh_fluent-meshing_20261101.msh.h5` (741,156 cells: 5 prism layers on the wall plus tetrahedra; Fluent converts it to polyhedra at set-up).

How it was made (scripts in `tools/`, see [docs/10](../../../docs/10-simulation-log.md)):
1. `volume-mesh/gmsh_mesh.py` cleaned the surface of `../1_surface/` (vertices closer than 0.03 mm merged, 0.4 mm isotropic remesh): `D2_R_volume-mesh_gmsh-poly-ready_20261031.stl` (+ `_report.json`).
2. `fluent-meshing/make_zoned_stl.py` split it into the named zones (cap areas within 1-2 % of the openings JSON of D2_A).
3. `fluent-meshing/watertight_mesh.py`: Fluent Meshing 2026 R1 Watertight Geometry workflow; CFD surface mesh 0.35-1.0 mm (growth 1.2, curvature 24 deg); fluid region only; **5 prism layers, uniform, first height 0.05 mm, rate 1.2**; tetrahedral fill (growth 1.3). Poly and poly-hexcore fills are refused ("non-manifold point contact").

Quality after conversion to polyhedra: minimum orthogonal quality **0.0018**, maximum aspect ratio 1217. Below the project criterion of 0.1 and above the 500k cell limit (see decision 12 in docs/05, pending); Fluent warns only below 0.01 - **this mesh is below 0.01**, see docs/10 I-8.

Superseded: the round-1 Gmsh BDF (31/10) and the round-2 BDF (`..._gmsh-poly-ready_20261031.bdf`, no prism layers) were removed on 01/11/2026; both are in git history.
