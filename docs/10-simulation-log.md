# 10 — Simulation and incident log

What was meshed and simulated, which runs are valid, and every problem found on the way. Newest first. Started 01/11/2026. Add a line whenever a mesh or run is made, replaced or found to be wrong.

## Which runs can be used

| Round | Models | Mesh | Status | Where |
|---|---|---|---|---|
| **3 (01/11/2026), current** | D1_A, D1_R, D2_A, D2_R | Cleaned surface, **Fluent Meshing with 5 prism layers** (scripted), tetrahedra converted to polyhedra; 0.74-0.80 M cells | **Current runs.** Converged, exact mass balance. Mesh below the 0.1 quality criterion (0.0018-0.040) and above 500k cells (decision 12 in [05](05-open-decisions.md) pending); no mesh-independence check. | `models/<ID>/3_fluent-setup/*_preliminary-fluent-meshing_20261101.*`, figures `results/comparison/` |
| 2 (31/10/2026) | D1_A, D1_R, D2_A, D2_R | Cleaned surface, Gmsh tetrahedra, converted to polyhedra in Fluent; **no prism layers** | **Superseded on 01/11** (summaries kept as `*_summary_poly_20261031.json`; meshes and cases removed, in git history). Usable for flow patterns, outlet split, pressures and A vs R trends. Peak WSS and WSS gradient not reliable (no prism layers, max WSS changed by about 50 % between rounds 1 and 2). | `models/<ID>/3_fluent-setup/*_poly_20261031.*` |
| 1 (31/10/2026) | D1_A, D1_R, D2_A, D2_R | Gmsh tetrahedra from the uncleaned surfaces | **Exploratory, superseded.** Do not use. Deleted from the folders on 31/10/2026; kept in git history. | commits `88f0d3c` (D2_A), `9129cbd` (D1_A), `ce534c4` (D1_R), `b6516db` (D2_R) |

**Naming (01/11/2026):** all round-3 outputs are **preliminary** (mesh below the criteria, flow split not yet physiological; see the open diagnosis of the outlet boundary conditions). Their files were renamed from `*_fluent-meshing_20261101.*` to `*_preliminary-fluent-meshing_20261101.*` (summaries, transcripts, wall fields, `results/comparison/` figures), and the results draft became `report/CoW_Group_Preliminary_Results_Draft/`. The transcripts and summary JSONs still quote the old names inside, because that is what the scripts were run with (`--tag _fluent-meshing_20261101`). Meshes keep their names (`*_volume-mesh_fluent-meshing_20261101.msh.h5`); they are not results. To redraw the figures, pass the tag `preliminary-fluent-meshing_20261101` to the post-processing scripts.

## Incidents

### Mesh variants for decision 12 (01/11/2026)
Keeping 0.1 / 500k (decision 12), four 3-layer variants of D2_A were tested with `tools/fluent-meshing/watertight_mesh.py` and `check_mesh.py` (minimum orthogonal quality as tetrahedra / after polyhedra): A uniform 0.05 mm, surface 0.4-1.2 mm: 509,594 cells, 0.011 / **0.090** (best); B smooth-transition: 493,620, 0.0006 / 0.040; C first 0.06 mm, rate 1.3, surface 0.5-1.2: 360,816, 0.0018 / 0.040; D curvature 30 deg: 446,864, 0.0038 / 0.044. None reaches 0.1; coarser settings made the worst cells worse, so they come from local features. Question to the supervisor in the preliminary report.

### I-8 (01/11/2026): round-3 mesh quality below the criterion
- Minimum orthogonal quality after polyhedra conversion: D1_A 0.019, D1_R 0.035, D2_A 0.040, **D2_R 0.0018** (aspect ratio 1,217; Fluent itself warns below 0.01). The worst cells sit where prism layers meet in narrow gaps and sharp junctions. Cell counts 0.74-0.80 M (project limit 500k, Student limit about 1 M).
- Effect: all four runs still converge (continuity below 1e-5 in about 100 iterations, exact mass balance), but local values near the worst cells are doubtful, and D2_R needs a better mesh before its numbers are final.
- Open: decide the acceptance criteria (decision 12) and remesh D2_R.

### I-7 (01/11/2026): poly fill refused, prism layers only after an API workaround
- Fluent Meshing refused poly and poly-hexcore fills: one "non-manifold point contact" in each geometry (vessels touching at a point). Tetrahedral fill is used, then Fluent converts it to polyhedra.
- The prism layers were silently skipped until the boundary-layer task was added with `add_child_and_update(defer_update=False)` (see `tools/fluent-meshing/watertight_mesh.py`). This replaces incident I-6, which is now resolved.

### I-6 (01/11/2026): prism layers could not be scripted (resolved the same day, see I-7)
- Fluent Meshing through PyFluent 0.43: the Watertight workflow "Import Geometry" task refused every argument set tried ("value(s) for below argument(s) are not provided" with an empty list); most meshing TUI menus are not exposed in this session type.
- Gmsh 4.15.2: the BoundaryLayer field has no 3D surface option (`FacesList` and `SurfacesList` are unknown). Surface classification of the cleaned surfaces does work (D2_A: 12 caps, 154 wall patches).
- Consequence: round 2 has no prism layers. Owner: Hugo (next attempt in Fluent Meshing, see STATUS).

### I-5 (31/10/2026): inflow 0.9 % low after polyhedra conversion
- The inlet area was measured on the tetrahedral mesh, then the conversion to polyhedra changed the cap faces slightly, so 9.81 mL/s instead of 9.9 mL/s entered.
- Fix: `setup_steady_cow.py` measures the inlet area after the conversion. All four round-2 runs were rerun; inflow is now exactly 0.010494 kg/s.

### I-4 (31/10/2026): poor volume-mesh quality, cause is our surfaces
- Round 1 meshes had minimum orthogonal quality 5.9e-5 (D2_A) to 9.3e-4 (D2_R), and D1 had an aspect ratio of 3,300. Criterion: above 0.1.
- **Cause: the CFD-ready surfaces made on 20/10/2026 (`models/<ID>/1_surface/`, surface-remesh step, Hugo)**, not the volume meshing. They contain a few sliver triangles (D2_A: 24 with quality below 0.1) and, in D1_A and D1_R, two vertices only 0.0005 mm apart. Any tetrahedral mesher that keeps the surface triangles gives near-flat cells there. Natalia's D2_A Gmsh mesh inherited this from our surface; her meshing was correct.
- Changing the Gmsh algorithm or size settings did not help (tested). Fluent "improve quality" made it worse.
- Fix (round 2): `tools/volume-mesh/gmsh_mesh.py` merges vertices closer than 0.03 mm and remeshes the surface at 0.4 mm (volume change below 0.1 %); Fluent converts the tetrahedra to polyhedra. Minimum orthogonal quality is now 0.11–0.16.
- Still open: the `1_surface/` files are unchanged; a Fluent Meshing surface remesh will replace the triangles anyway.

### I-3 (31/10/2026): self-intersecting faces in D1_A and D1_R
- Gmsh stopped with "a segment and a facet intersect". D1_A and D1_R surfaces have 4 self-intersecting faces (13 after merging the micro-edges). TetGen had rejected D1_A for the same reason on 21/10/2026.
- Cause: the surface-remesh step of 20/10/2026 (Hugo). Fix: pymeshfix in `gmsh_mesh.py --repair`; volumes unchanged within 0.1 %.

### I-2 (31/10/2026): first D2_A Fluent run lost
- 1,500 iterations ran, then the report code of `setup_steady_cow.py` crashed and Fluent exited before saving. Fix: the script now saves case and data straight after iterating. Rerun with 2,500 iterations.

### I-1 (31/10/2026): set-up script errors on the first attempts
- Fluent lower-cases zone names; the BDF cell zone is imported as **solid** (Fluent refused to run with flow boundaries next to a solid); Carreau constants and residual monitor paths differ from older PyFluent names. All fixed in `setup_steady_cow.py` before any result was kept.

## Earlier history (before Fluent)
- 21/10/2026: Gmsh, TetGen and fTetWild tested on D1_A (Gmsh could not parametrise the wall, TetGen found self-intersections, fTetWild took 10 min and altered the surface). Decision: Fluent Meshing by hand.
- 29/10/2026: H2 replaced by a 58-year-old case (Natalia); the old case had two disconnected blocks.
- 31/10/2026: Natalia's D2_A Gmsh BDF (252,746 tetrahedra) uploaded; Fluent imports it without problems. Her original notes are in commit `252add0`.

## Round 3 results (01/11/2026)
| Model | Cells | Min orth. quality | Iterations | Wall WSS mean / max (Pa) | Aneurysm-region WSS mean / p99 (Pa) | Outlet split ACA / MCA / PCA (%) |
|---|---|---|---|---|---|---|
| D1_A | 770,309 | 0.0192 | 100 | 5.59 / 85.5 | 9.5 / 32.0 | 25.3 / 62.4 / 12.2 |
| D1_R | 737,695 | 0.0353 | 99 | 5.62 / 87.9 | 10.8 / 33.3 | 25.3 / 62.4 / 12.3 |
| D2_A | 797,075 | 0.0395 | 100 | 4.49 / 75.3 | 8.2 / 30.3 | 15.1 / 57.0 / 27.9 |
| D2_R | 741,156 | 0.0018 | 99 | 4.51 / 74.1 | 9.9 / 34.3 | 14.9 / 57.2 / 27.9 |

Aneurysm region = wall within 6 mm of the aneurysm centre (includes the dome in A models). Literature comparison: [11](11-results-vs-literature.md).
