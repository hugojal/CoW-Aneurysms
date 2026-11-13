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

# H2 volume-mesh, cleaned surface (current) — 06/11/2026

Mesh: `H2_volume-mesh_fluent-meshing-3layers-clean_20261106.msh.h5`.
- **Cells: 294,409 as written, 429,400 as solved.** Both are under 500k.
- **Minimum orthogonal quality:** 0.012 as tetrahedra, **0.056 after the polyhedra conversion**. That is better than D1/D2 (about 0.02) but still below the 0.1 criterion; maximum aspect ratio 66.

Chain, same as above:
1. `gmsh_mesh.py --local-repair` gave `H2_volume-mesh_gmsh-poly-ready-clean_20261106.stl`: no self-intersections, all triangles of quality at least 0.24, volume 4.70 mL.
2. `make_zoned_stl.py` gave `H2_volume-mesh_zones-clean_20261106.stl`; caps within 1-4 % of the JSON.
3. `watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24`.

What made the difference, in scratchpad tests of the same chain:
- **Thin walls and narrow gaps** left at the PCA extensions and the old left-MCA stump each gave one degenerate cell after the conversion (minimum quality 0.000-0.0013).
- **Other mesh settings did not help** (minimum size 0.40 or 0.50 mm, curvature 30°): quality stayed between 0.000 and 0.011.
- **The final thin-wall and gap pass fixed it.**

Superseded: the first-version mesh above (`..._fluent-meshing-3layers_20261106.msh.h5`, quality 0.0087).

# H2 volume-mesh, CFD surface of 12/11/2026 (current)
Mesh: `H2_volume-mesh_fluent-meshing-3layers-cfd_20261112.msh.h5`, from `../1_surface/H2_surface-remesh_cfd_20261112.stl`.

Chain:
1. `gmsh_mesh.py --local-repair` gave `H2_volume-mesh_gmsh-poly-ready-cfd_20261112.stl`: no self-intersections, minimum triangle quality 0.26, 4.72 mL.
2. `make_zoned_stl.py` gave `H2_volume-mesh_zones-cfd_20261112.stl`; caps within 0.1-2.3 % of the JSON.
3. `watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24`.

Result:
- **As tetrahedra:** 240,649 cells, minimum orthogonal quality **0.104**, maximum aspect ratio 31. This is the first H2 mesh that meets the 0.1 criterion.
- **After the polyhedra conversion:** 438,775 cells, minimum orthogonal quality **0.017**, maximum aspect ratio 84. Worse, so **run it without `--poly`**.

Both are under 500k cells.

## Mesh of 12/11/2026 (superseded 13/11/2026)

From `../1_surface/H2_surface-remesh_20261112.stl`:
1. `tools/volume-mesh/gmsh_mesh.py H2 <surface> <out> --local-repair` gave `H2_volume-mesh_gmsh-poly-ready_20261112.stl`: no self-intersections, minimum triangle quality 0.26, 4.72 mL. The Gmsh `.bdf` was deleted.
2. `tools/fluent-meshing/make_zoned_stl.py` gave `H2_volume-mesh_zones_20261112.stl`; caps within 0.1-2.3 % of the JSON areas.
3. `tools/fluent-meshing/watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24` (uniform prisms, first height 0.05 mm, rate 1.2).

**Result:**
- **As tetrahedra:** 240,649 cells, minimum orthogonal quality 0.104, maximum aspect ratio 31.
- **After the polyhedra conversion:** 438,775 cells, minimum quality 0.017, maximum aspect ratio 84. So H2 runs on tetrahedra (no `--poly`).

Earlier H2 meshes (quality 0.0087 and 0.056 after polyhedra) are in `archive/superseded/H2/2_volume-mesh/`.
