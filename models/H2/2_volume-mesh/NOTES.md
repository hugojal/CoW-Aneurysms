# H2 volume mesh

## 02/12/2026 stricter quality follow-up

`H2_volume-mesh_fluent-meshing-3layers_prism-repair_20261202.msh.h5` uses the same zoned STL. Fluent Meshing 2026 R1 used `--layers 3 --curv 24 --first 0.04 --rate 1.2 --min 0.25 --max 0.70 --volume-max 0.48 --growth 1.2 --improve-oq 0.16 --report-quality`. It retained **479,885 cells** and reached minimum orthogonal quality **0.160573** and maximum volume-cell skewness **0.839427**.

**02/12/2026 mesh quality rerun.** The same zoned STL and right MCA outlets were used for `H2_volume-mesh_fluent-meshing-3layers_mesh-quality_20261202.msh.h5`. Fluent Meshing 2026 R1 used `--layers 3 --min 0.25 --max 0.70 --volume-max 0.48 --growth 1.2 --curv 24 --first 0.04 --improve-oq 0.12 --report-quality`. Prism growth was 1.2. The mesh contains **479,885 cells**, with minimum orthogonal quality **0.12212775**, maximum volume-cell skewness **0.87787225**, and maximum Fluent aspect ratio **27.47211**. The baseline for this comparison is the right-MCA-split mesh of 16/11/2026 (262,502 cells), documented in [simulation incident I-21](../../../docs/10-simulation-log.md#i-21-16112026-the-right-mca-split-restored-in-h1-and-h2).

## Earlier meshes

**14/11/2026 (later)**, from `../1_surface/H2_surface-remesh_sca-removed_20261114.stl`, same chain:
- Caps within 0.1-1.8 % of the JSON.
- **Fluent Meshing:** 213,497 cells, minimum orthogonal quality 0.11. Run on tetrahedra.

## 14/11/2026, A2s split (superseded the same day)

**14/11/2026**, from `../1_surface/H2_surface-remesh_20261114.stl` (A2s split), same chain:
- Gmsh: no self-intersections; minimum triangle quality 0.32.
- Caps within 0.2-1.7 % of the JSON.
- **Fluent Meshing:** 226,073 cells, minimum orthogonal quality 0.11. Run on tetrahedra.
- The 13/11 mesh is in `archive/superseded/H2/2_volume-mesh/`.

## 13/11/2026 mesh (superseded)

From `../1_surface/H2_surface-remesh_20261113.stl` (with MCA_L_2 restored), same chain and settings as on 12/11:
1. `tools/volume-mesh/gmsh_mesh.py H2 <surface> <out> --local-repair` gave `H2_volume-mesh_gmsh-poly-ready_20261113.stl`.
   - No self-intersections before or after; minimum triangle quality 0.52; 4.73 mL.
   - The Gmsh `.bdf` was deleted.
2. `tools/fluent-meshing/make_zoned_stl.py` gave `H2_volume-mesh_zones_20261113.stl`, with 3 inlets and 7 outlets. Caps are within 0.1-1.9 % of the JSON areas.
3. `tools/fluent-meshing/watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24` (uniform prisms, first height 0.05 mm, rate 1.2).

**Result** (`tools/fluent-meshing/check_mesh.py --no-poly`): 234,980 cells, minimum orthogonal quality 0.113, maximum aspect ratio 30. Run it on tetrahedra (no `--poly`), as on 12/11.

The 12/11 mesh (no MCA_L_2) and earlier ones are in `archive/superseded/H2/2_volume-mesh/` (notes in `NOTES_history.md`).
