# H2 volume-mesh — 06/11/2026 (branch `healthy/cfd-ready`, round-4 recipe of D2_A)

Mesh: `H2_volume-mesh_fluent-meshing-3layers_20261106.msh.h5`.
- Cells: **327,133 as written**, 510,863 as solved (after the polyhedra conversion).
- Minimum orthogonal quality: 2.4e-5 as tetrahedra, **0.0087 after the polyhedra conversion**. That is below Fluent's warning level of 0.01 and below D1/D2 (0.02); maximum aspect ratio 346.

How it was made:
1. `volume-mesh/gmsh_mesh.py H2 ../1_surface/H2_surface-remesh_20261106.stl ... --local-repair` gave `H2_volume-mesh_gmsh-poly-ready_20261106.stl` (+ `_report.json`).
   - 11 self-intersecting faces refilled, none left; volume -0.3 %.
   - 58 triangles have quality below 0.1 (minimum 0.006).
   - The Gmsh `.bdf` was deleted (not used).
2. `fluent-meshing/make_zoned_stl.py` with `../1_surface/H2_openings_20261106.json` gave `H2_volume-mesh_zones_20261106.stl`. Every cap is within 1-4 % of the JSON area.
3. `fluent-meshing/watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24` (uniform prisms, first height 0.05 mm, rate 1.2). The prisms were generated; the "Boundary Layer Control/Arguments" messages in the log come from the first attempt, which the script retries.

The low-quality cells are probably at the 31 small holes closed flat (sharp rim between a flat patch and a thin vessel) or at the merged right-MCA loop; not located yet. Possible fixes:
- remove those short stubs before capping, instead of closing them flat;
- or check where the worst cells are in Fluent.
