# D1_R volume mesh

## 02/12/2026 prism-transition repair

`D1_R_volume-mesh_fluent-meshing-3layers_prism-repair_20261202.msh.h5` uses the same zoned STL. Fluent Meshing 2026 R1 used `--layers 3 --min 0.43 --max 0.95 --curv 24 --first 0.04 --stairstep-exposed-quads --improve-oq 0.16 --report-quality`. Prism growth was 1.2 and tetrahedral growth was 1.3. The repair gave **442,503 cells**, minimum orthogonal quality **0.157846**, maximum volume-cell skewness **0.842154** and maximum Fluent aspect ratio **55.5912**. The baseline had 507 cells below 0.15 orthogonal quality and 506 above 0.85 skewness. The repaired mesh had zero at both thresholds.

## 02/12/2026 mesh quality rerun

`D1_R_volume-mesh_fluent-meshing-3layers_mesh-quality_20261202.msh.h5` uses the round-4 zoned STL. Fluent Meshing 2026 R1 used `--layers 3 --min 0.45 --max 1.2 --curv 24 --first 0.04 --improve-oq 0.12 --report-quality`. Prism growth was 1.2 and tetrahedral growth was 1.3. The mesh contains **416,838 cells**, with minimum orthogonal quality **0.10641502**, maximum volume-cell skewness **0.89358498** and maximum Fluent aspect ratio **59.57426**. The project limit for minimum orthogonal quality is 0.1. The requested improvement target was 0.12.

## 01/11/2026 round-4 reference

Current mesh: `D1_R_volume-mesh_fluent-meshing-3layers_20261101.msh.h5`: **413,693 cells as written** by Fluent Meshing, **495,030 cells as solved** (after Fluent's conversion to polyhedra, which adds cells here); minimum orthogonal quality after conversion **0.1001**.

How it was made:
1. Clean 0.4 mm surface `D1_R_volume-mesh_gmsh-poly-ready_20261031.stl`: the clean-up of 31/10 (`gmsh_mesh.py --repair`; caps checked, all within 1-2 % of the JSON).
2. `fluent-meshing/make_zoned_stl.py` with `../../D1_A/1_surface/D1_A_openings_20261020.json` -> `D1_R_volume-mesh_zones_20261101.stl` (every cap within 1-2 % of the JSON area).
3. `fluent-meshing/watertight_mesh.py --layers 3 --min 0.45 --max 1.2` (curvature 24 deg, uniform prisms, first height 0.05 mm, rate 1.2, tetrahedral fill, growth 1.3). The minimum size was raised from 0.4 to 0.45 mm to stay near 500k cells; the maximum size does not change the count (docs/10 I-12).

Superseded: round 3 (`D1_R_volume-mesh_fluent-meshing_20261101.msh.h5`, 5 prism layers, about 0.8 M cells) is kept for the round-3 comparison only.

# D1_R volume-mesh — 01/11/2026 (round 3, superseded)

Current mesh: `D1_R_volume-mesh_fluent-meshing_20261101.msh.h5` (737,695 cells: 5 prism layers on the wall plus tetrahedra; Fluent converts it to polyhedra at set-up).

How it was made (scripts in `tools/`, see [docs/10](../../../docs/10-simulation-log.md)):
1. `volume-mesh/gmsh_mesh.py` cleaned the surface of `../1_surface/` (vertices closer than 0.03 mm merged, pymeshfix for self-intersections, 0.4 mm isotropic remesh): `D1_R_volume-mesh_gmsh-poly-ready_20261031.stl` (+ `_report.json`).
2. `fluent-meshing/make_zoned_stl.py` split it into the named zones (cap areas within 1-2 % of the openings JSON of D1_A).
3. `fluent-meshing/watertight_mesh.py`: Fluent Meshing 2026 R1 Watertight Geometry workflow; CFD surface mesh 0.35-1.0 mm (growth 1.2, curvature 24 deg); fluid region only; **5 prism layers, uniform, first height 0.05 mm, rate 1.2**; tetrahedral fill (growth 1.3). Poly and poly-hexcore fills are refused ("non-manifold point contact").

Quality after conversion to polyhedra: minimum orthogonal quality **0.0353**, maximum aspect ratio 223. Below the project criterion of 0.1 and above the 500k cell limit (see decision 12 in docs/05, pending); Fluent warns only below 0.01.

Superseded: the round-1 Gmsh BDF (31/10) and the round-2 BDF (`..._gmsh-poly-ready_20261031.bdf`, no prism layers) were removed on 01/11/2026; both are in git history.

