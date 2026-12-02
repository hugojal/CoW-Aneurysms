# H1 volume mesh

## 02/12/2026 stricter quality follow-up

`H1_volume-mesh_fluent-meshing-3layers_prism-repair_20261202.msh.h5` uses the same zoned STL. Fluent Meshing 2026 R1 used `--layers 3 --curv 24 --first 0.04 --rate 1.2 --min 0.25 --max 0.65 --volume-max 0.40 --growth 1.2 --improve-oq 0.16 --report-quality`. It retained **485,142 cells** and reached minimum orthogonal quality **0.160436** and maximum volume-cell skewness **0.839564**.

**02/12/2026 mesh quality rerun.** The same zoned STL and right MCA outlets were used for `H1_volume-mesh_fluent-meshing-3layers_mesh-quality_20261202.msh.h5`. Fluent Meshing 2026 R1 used `--layers 3 --min 0.25 --max 0.65 --volume-max 0.40 --growth 1.2 --curv 24 --first 0.04 --improve-oq 0.12 --report-quality`. Prism growth was 1.2. The mesh contains **485,142 cells**, with minimum orthogonal quality **0.12853347**, maximum volume-cell skewness **0.87146653**, and maximum Fluent aspect ratio **29.64825**. The first refinement trial changed the 0.30 mm surface minimum to 0.25 mm alone and produced 254,308 cells, so the accepted refinement also capped the volume cell length.

**16/11/2026 (round-4 reference): right MCA split restored.** Same chain on the new surface, with a smaller minimum size (`watertight_mesh.py --layers 3 --min 0.3 --max 1.2 --curv 24 --first 0.04`) because the second right M2 outlet is only 0.98 mm wide: 247,266 cells, minimum orthogonal quality 0.110, maximum aspect ratio 37.5, tetrahedra. The notes below are of the 16/11 mesh without the right split (superseded, in `archive/superseded/H1/2_volume-mesh/`).

Made on 16/11/2026 from the smooth tube rebuild of the surface (`../1_surface/NOTES.md`, docs/10 I-19), with the round-4 chain:
1. `tools/volume-mesh/gmsh_mesh.py H1 <surface> H1_volume-mesh_gmsh-poly-ready_tube-rebuild_20261115 --local-repair`: no self-intersections, 53,356 faces, 3.059 mL, minimum triangle quality 0.17 (`_report.json`; the `.bdf` is not used and was deleted).
2. `tools/fluent-meshing/make_zoned_stl.py` -> `H1_volume-mesh_zones_tube-rebuild_20261115.stl`: 10 named openings, areas within 0.5-4.5 % of the openings JSON.
3. `tools/fluent-meshing/watertight_mesh.py <zones.stl> <out.msh.h5> --layers 3 --min 0.45 --max 1.2 --curv 24 --first 0.04` (the 0.04 mm first layer kept from the 15/11 thr025 mesh, where 0.05 mm gave quality 0.0996).

**Result:** 177,813 cells (3 prism layers + tetrahedra), minimum orthogonal quality 0.102, maximum aspect ratio 35, surface skewness at most 0.65. Solved on tetrahedra (no polyhedra conversion), as H2. Half the cells of the thr025 mesh (375k): the surface is smoother and has no bumps to resolve; H2 has 213k.

The "Boundary Layer Control/Arguments not found" messages in the meshing log are harmless: the script then creates the scoped prism control itself ("Created Scoped Prism: uniform_1", prisms generated).

The 15/11 thr025 meshes and their notes are in `archive/superseded/H1/2_volume-mesh/`.
