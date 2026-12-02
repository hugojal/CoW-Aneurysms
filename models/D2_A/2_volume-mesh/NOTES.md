# D2_A volume mesh

## 02/12/2026 stricter quality follow-up

`D2_A_volume-mesh_fluent-meshing-3layers_prism-repair_20261202.msh.h5` uses the same zoned STL. Fluent Meshing 2026 R1 used `--layers 3 --curv 24 --first 0.04 --rate 1.2 --min 0.43 --max 0.95 --stairstep-exposed-quads --improve-oq 0.16 --report-quality`. It retained **466,044 cells** and reached minimum orthogonal quality **0.157267** and maximum volume-cell skewness **0.842733**.

## 02/12/2026 mesh quality rerun

`D2_A_volume-mesh_fluent-meshing-3layers_mesh-quality_20261202.msh.h5` uses the round-4 zoned STL. Fluent Meshing 2026 R1 used `--layers 3 --min 0.43 --max 0.95 --curv 24 --first 0.04 --stairstep-exposed-quads --improve-oq 0.12 --report-quality`. Prism growth was 1.2 and tetrahedral growth was 1.3. The mesh contains **466,044 cells**, with minimum orthogonal quality **0.12001070**, maximum volume-cell skewness **0.87998930** and maximum Fluent aspect ratio **67.59644**. The 0.39 mm trial passed the cell-shape criteria but had 535,929 cells.

## 01/11/2026 round-4 reference

Current mesh: `D2_A_volume-mesh_fluent-meshing-3layers_20261101.msh.h5`: **432,785 cells as written** by Fluent Meshing, **514,543 cells as solved** (after Fluent's conversion to polyhedra, which adds cells here); minimum orthogonal quality after conversion **0.0039**.

How it was made:
1. Clean 0.4 mm surface `D2_A_volume-mesh_gmsh-poly-ready-aca2_20261101.stl`: `gmsh_mesh.py` on `../1_surface/D2_A_surface-remesh_aca2-open_20261101.stl` (second A2 reopened, docs/10 I-9).
2. `fluent-meshing/make_zoned_stl.py` with `../1_surface/D2_A_openings_aca2-open_20261101.json` -> `D2_A_volume-mesh_zones_20261101.stl` (every cap within 1-2 % of the JSON area).
3. `fluent-meshing/watertight_mesh.py --layers 3 --min 0.45 --max 1.2` (curvature 24 deg, uniform prisms, first height 0.05 mm, rate 1.2, tetrahedral fill, growth 1.3). The minimum size was raised from 0.4 to 0.45 mm to stay near 500k cells; the maximum size does not change the count (docs/10 I-12).

Superseded: round 3 (`D2_A_volume-mesh_fluent-meshing_20261101.msh.h5`, 5 prism layers, about 0.8 M cells) is kept for the round-3 comparison only.

# D2_A volume-mesh — 01/11/2026 (round 3, superseded)

Current mesh: `D2_A_volume-mesh_fluent-meshing_20261101.msh.h5` (797,075 cells: 5 prism layers on the wall plus tetrahedra; Fluent converts it to polyhedra at set-up).

How it was made (scripts in `tools/`, see [docs/10](../../../docs/10-simulation-log.md)):
1. `volume-mesh/gmsh_mesh.py` cleaned the surface of `../1_surface/` (vertices closer than 0.03 mm merged, 0.4 mm isotropic remesh): `D2_A_volume-mesh_gmsh-poly-ready_20261031.stl` (+ `_report.json`).
2. `fluent-meshing/make_zoned_stl.py` split it into the named zones (cap areas within 1-2 % of the openings JSON of D2_A).
3. `fluent-meshing/watertight_mesh.py`: Fluent Meshing 2026 R1 Watertight Geometry workflow; CFD surface mesh 0.35-1.0 mm (growth 1.2, curvature 24 deg); fluid region only; **5 prism layers, uniform, first height 0.05 mm, rate 1.2**; tetrahedral fill (growth 1.3). Poly and poly-hexcore fills are refused ("non-manifold point contact").

Quality after conversion to polyhedra: minimum orthogonal quality **0.0395**, maximum aspect ratio 113. Below the project criterion of 0.1 and above the 500k cell limit (see decision 12 in docs/05, pending); Fluent warns only below 0.01.

Superseded: the round-1 Gmsh BDF (31/10) and the round-2 BDF (`..._gmsh-poly-ready_20261031.bdf`, no prism layers) were removed on 01/11/2026; both are in git history.
