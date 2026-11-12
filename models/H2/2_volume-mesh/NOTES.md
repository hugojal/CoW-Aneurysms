# H2 volume mesh — current: `H2_volume-mesh_fluent-meshing-3layers_20261112.msh.h5`

From `../1_surface/H2_surface-remesh_20261112.stl`:
1. `tools/volume-mesh/gmsh_mesh.py H2 <surface> <out> --local-repair` gave `H2_volume-mesh_gmsh-poly-ready_20261112.stl`: no self-intersections, minimum triangle quality 0.26, 4.72 mL. The Gmsh `.bdf` was deleted.
2. `tools/fluent-meshing/make_zoned_stl.py` gave `H2_volume-mesh_zones_20261112.stl`; caps within 0.1-2.3 % of the JSON areas.
3. `tools/fluent-meshing/watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24` (uniform prisms, first height 0.05 mm, rate 1.2).

**Result:**
- **As tetrahedra:** 240,649 cells, minimum orthogonal quality 0.104, maximum aspect ratio 31.
- **After the polyhedra conversion:** 438,775 cells, minimum quality 0.017, maximum aspect ratio 84. So H2 runs on tetrahedra (no `--poly`).

Earlier H2 meshes (quality 0.0087 and 0.056 after polyhedra) are in `archive/superseded/H2/2_volume-mesh/`.
