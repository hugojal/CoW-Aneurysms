# 10 — Simulation and incident log

What was meshed and simulated, which runs are valid, and every problem found on the way. Newest first. Started 01/11/2026. Add a line whenever a mesh or run is made, replaced or found to be wrong.

## Which runs can be used

| Round | Models | Mesh | Status | Where |
|---|---|---|---|---|
| **4 (01/11/2026), current** | D1_A, D1_R, D2_A, D2_R | Even 0.4 mm surfaces (D2: second A2 reopened, I-9; D1_A: local repair, I-11), **Fluent Meshing, 3 prism layers**, 0.45-1.2 mm; 414-433k cells written, **495-515k solved** (I-12); **parabolic inlet** (decision 10) | **Current runs, preliminary.** Converged in 80-85 iterations, exact mass balance. Minimum orthogonal quality 0.0032-0.0215, D1_R 0.100. All four below 500k as written (the counted number, docs/05 12a). No mesh-independence check; 0 Pa outlets. | `models/<ID>/3_fluent-setup/*_preliminary-round4_20261101.*`, figures `results/comparison/*_preliminary-round4_20261101.png` |
| 3 (01/11/2026) | D1_A, D1_R, D2_A, D2_R | Cleaned surface, **Fluent Meshing with 5 prism layers** (scripted), tetrahedra converted to polyhedra; 0.74-0.80 M cells; uniform inlet | **Superseded by round 4** (kept for comparison). D2 had one ACA outlet (I-9); D1_A's PCA_R_1 outlet was 17 % wall (I-11). | `models/<ID>/3_fluent-setup/*_preliminary-fluent-meshing_20261101.*`, figures `results/comparison/*_preliminary-fluent-meshing_*` |
| 2 (31/10/2026) | D1_A, D1_R, D2_A, D2_R | Cleaned surface, Gmsh tetrahedra, converted to polyhedra in Fluent; **no prism layers** | **Superseded on 01/11** (summaries kept as `*_summary_poly_20261031.json`; meshes and cases removed, in git history). Usable for flow patterns, outlet split, pressures and A vs R trends. Peak WSS and WSS gradient not reliable (no prism layers, max WSS changed by about 50 % between rounds 1 and 2). | `models/<ID>/3_fluent-setup/*_poly_20261031.*` |
| 1 (31/10/2026) | D1_A, D1_R, D2_A, D2_R | Gmsh tetrahedra from the uncleaned surfaces | **Exploratory, superseded.** Do not use. Deleted from the folders on 31/10/2026; kept in git history. | commits `88f0d3c` (D2_A), `9129cbd` (D1_A), `ce534c4` (D1_R), `b6516db` (D2_R) |

**Naming (01/11/2026):** all round-3 outputs are **preliminary** (mesh below the criteria, flow split not yet physiological; see the open diagnosis of the outlet boundary conditions). Their files were renamed from `*_fluent-meshing_20261101.*` to `*_preliminary-fluent-meshing_20261101.*` (summaries, transcripts, wall fields, `results/comparison/` figures), and the results draft became `report/CoW_Group_Preliminary_Results_Draft/`. The transcripts and summary JSONs still quote the old names inside, because that is what the scripts were run with (`--tag _fluent-meshing_20261101`). Meshes keep their names (`*_volume-mesh_fluent-meshing_20261101.msh.h5`); they are not results. To redraw the figures, pass the tag `preliminary-fluent-meshing_20261101` to the post-processing scripts.

## Incidents

### I-24 (02/12/2026): stricter mesh-quality reruns for the five remaining models

H1, H2, D1_A, D2_A and D2_R met the D1_R pilot thresholds at their existing cell counts and converged in Fluent. Their largest absolute regional mean and 99th-percentile WSS changes were 0.12% and 0.56%. The [six-model record](17-mesh-quality-sensitivity-all-models-20261202.md) links each model's results and ParaView quality map.

### I-23 (02/12/2026): D1_R prism-transition quality and local WSS sensitivity

D1_R was remeshed on the same zoned geometry with stair-stepped prism transitions. The 442,503-cell mesh had no cells below 0.15 orthogonal quality or above 0.85 skewness and converged in 103 Fluent iterations. The [D1_R sensitivity record](16-d1-r-mesh-quality-sensitivity-20261202.md) links the flagged-cell map and fixed-region WSS comparison.

### I-22 (02/12/2026): mesh quality repair and Fluent reruns

All six models were remeshed on the round-4 zoned geometries. A separate cap on tetrahedral cell length brought H1 and H2 near 480,000 cells. Stair-stepping exposed prism quadrilaterals removed poor transition elements in D1_A, D2_A and D2_R. The six refined meshes passed the limits of 500,000 cells, minimum orthogonal quality above 0.1 and maximum volume-cell skewness below 0.9. All six reruns converged in Fluent 2026 R1. See the [rerun record](15-mesh-quality-rerun-20261202.md) for settings, baseline and rerun measurements, and solver evidence.

### I-21 (16/11/2026): the right MCA split restored in H1 and H2
- **Problem:** neither healthy model had an MCA bifurcation on the right (one outlet), so the right MCA split of D2 (the aneurysm site) could not be compared with healthy anatomy.
- **Cause:** H1: both M2 branches are fainter than the 0.25 threshold and were dropped as disconnected pieces (they join the main piece at 0.20 / 0.15); the 30 mm crop also stopped before the fork. H2: the fork lies at about 45 mm along the path, exactly at the cut that closed the model.
- **Fix:** H1: local low threshold in `segment_mra.py` (`--low 0.20 --low-box ...`), then `restore_branch.py` for both branches; H2: old extension cut out, both daughters restored with `restore_branch.py` from the binary segmentation. Both then through `smooth_rebuild.py` as before. Second daughters are about 1 mm wide (H1 0.98, H2 0.95 mm sections).
- **Meshes** (`watertight_mesh.py --min 0.3`): H1 247,266 cells, quality 0.110; H2 262,502 cells, quality 0.120.
- **Runs:** H1 converged in 165 iterations, ACA / MCA / PCA 23.1 / 40.6 / 36.3 %; H2 in 106 iterations, 33.5 / 36.5 / 30.1 %.
- **Effect:** the right MCA now takes 19.7 % (H1) and 11.8 % (H2) of the inflow. Flow checks: H1 4 of 5 pass (ICA end L fails); H2 3 of 5 pass (ICA end R and MCA split L fail).
- The earlier H1 and H2 files are in `archive/superseded/`.

### I-20 (16/11/2026): H1 run and post-processing
- **Run:** tube-rebuild mesh (177,813 cells, tetrahedra), steady Carreau, parabolic inlets: converged in 95 iterations, mass imbalance 3e-10 kg/s. WSS mean / max 6.93 / 61.0 Pa; mean pressure 904 Pa.
- **Outlet split ACA / MCA / PCA 20.0 / 46.5 / 33.5 %.** Bifurcations: all four branch-flow checks pass; angles 104 / 116 / 114 / 109 deg (ICA L, ICA R, MCA L, basilar tip). Details: `models/H1/README.md`.
- No left PCom in H1's MRA (docs/05), so the ring is open on the left.

### I-19 (15/11/2026): H1 surface rebuilt as smooth tubes; mesh and case to redo
- **Problem:** the thr025 H1 surface changed calibre abruptly along the vessels (40 of 1,249 centreline points more than 25 % off the local median, worst 5.5x) and its extensions were not clean cylinders.
- **Fix:** `smooth_rebuild.py --fill 1 --trim 1 --trim-add 0 --window 4 --r-smooth 2 --sigma 0.2`: the surface is rebuilt from the centrelines and the smoothed radius, with cylindrical extensions and flat caps. Calibre jumps 4 (worst 1.42x), 3.065 mL, watertight, no self-intersections, same 10 openings. Details: `models/H1/1_surface/NOTES.md`.
- The 15/11 H1 volume mesh and Fluent case (made from the thr025 surface) are superseded and archived (`archive/superseded/H1/`).
- **Remeshed 16/11/2026:** `H1_volume-mesh_fluent-meshing-3layers_tube-rebuild_20261115.msh.h5`, 177,813 cells, min orthogonal quality 0.102, tetrahedra (3 prism layers, 0.04 mm first layer). Setup-only case saved (parabolic inlets, mean inlet velocity about 0.38 m/s); **not run**.

### I-18 (15/11/2026): H1 replacement surface and first volume-mesh candidates

The first MRA surface attempt found only two outlets and stalled during cleanup (I-13 update). A second candidate used threshold 0.25 and a 30 mm crop, exposing 3 inlets and 7 outlets. The final surface is watertight, one component, and has no boundary/non-manifold edges or self-intersections; the ten boundary zones are named in the zoned STL. Full settings and QC are in `models/H1/1_surface/NOTES.md`. This differs from the standard 45 mm crop; keep it marked as a candidate and disclose the processing deviation.

Fluent Meshing produced a 375,262-cell mesh with minimum orthogonal quality 0.112684 and maximum volume-cell skewness 0.887316 using 3 prism layers (first height 0.04 mm); it meets the 500k, >0.1 and <0.9 criteria. The 0.05 mm first-height attempt had OQ 0.099602 and is retained as superseded. Surface max skewness is 0.7854. Fluent solver `mesh.check()` passed; max aspect ratio is 59.3389. The steady Carreau case with parabolic inflows and 0 Pa outlets was saved in setup-only mode; there was no initialization or solver iteration. See `models/H1/2_volume-mesh/NOTES.md` and `models/H1/3_fluent-setup/NOTES.md`.

### I-17 (14/11/2026): H2's superior cerebellar arteries (probably) removed, remeshed and run again
- **Problem:** on both sides a thin vessel (about 1.4 mm) leaves the basilar tip beside the P1 and runs to the P2.
  - On the right it was fused to the P2, as in the segmentation, opening a second basilar-to-PCA channel. On the left the team had separated it into a closed stub.
  - `bifurcation_angles.py` took the fused vessel for a P1 (P1s 3.6 / 1.9 mm, angle 155 deg), and almost no flow went through the "P1s".
- **Fix:** removed on both sides to approach the standard CoW (`cut_bridge.py --allow-end`), then `smooth_rebuild.py` and a remesh: 213,497 cells, quality 0.11.
- **Run:** converged in 104 iterations. ACA / MCA / PCA 31.3 / 40.7 / 28.0 %.
- **Basilar tip:** now a P1 split of 127 deg (P1s 2.6 / 2.9 mm), 56 / 44 % of the basilar flow, check passed, mean WSS 3.9 Pa (was 2.4). The left ICA end now passes the flow check too.
- The earlier 14/11 files were moved to `archive/superseded/H2/`.

### I-16 (14/11/2026): H2's two A2s fused into one outlet, split, remeshed and run again
- **Found with the 2D CoW map** (no separate AComm in H2) and checked against the segmentation (`models/H2/1_surface/H2_anterior-check_20261114.png`):
  - Since the clean-up of 06/11, one A2 had drained into a thin anterior-inferior branch (ACA_2, 1.4 mm).
  - The other A2 ended in a 3.0 mm outlet (ACA_1) that also held the fused continuation of the first.
- **Fix:** `tools/healthy-surface/recut_region.py` cut both A2s 25 mm anterior of the ring centre, where they are still apart, each with its own 3 D extension. Then `smooth_rebuild.py` was run and the model remeshed: 226,073 cells, quality 0.11.
- **Run:** converged in 107 iterations. Outlet split ACA / MCA / PCA 31.5 / 40.4 / 28.1 %; the two A2s take 15.8 and 15.7 %.
- **Effect:** the ICA-end angles changed by 9-16 deg; the WSS at the bifurcations changed by less than 1 Pa.
- The 13/11 files were moved to `archive/superseded/H2/`.

### I-15 (13/11/2026): H2 second left M2 restored, remeshed and run again
- **Problem:** the 12/11 run sent 33 % of the flow to the MCAs (D1/D2 52-63 %, healthy about 50 %). The second left M2 had been closed when the surface was made, and its distal part was 25 % narrower than in the segmentation.
- **Fix:**
  - `tools/healthy-surface/restore_branch.py` rebuilt the branch from the segmentation (centreline, running-median calibre of about 2 mm). It is opened as `outlet_MCA_L_2` (D 1.87 mm, 34 mm from the ICA terminus) with a 3 D extension.
  - Then the 12/11 `smooth_rebuild.py` pass was run again; opening areas changed by -6.6 to +5.1 %.
  - The right MCA has no branch of 1.2 mm or more (its side branch is about 1.0 mm).
- **Surface:** `models/H2/1_surface/H2_surface-remesh_20261113.stl`, 7 outlets.
- **Mesh:** `H2_volume-mesh_fluent-meshing-3layers_20261113.msh.h5`, 234,980 cells on tetrahedra, minimum orthogonal quality 0.113, maximum aspect ratio 30.
- **Run:** round-4 set-up, tag `_preliminary-round4_20261113`, converged in 104 iterations. Results in the round-4 table below. The 12/11 surface, mesh and results are in `archive/superseded/H2/`.
- **Branch-flow sampling:**
  - The first `sample_bifurcations.py` session hung: the solver exited abnormally a minute after start and Python kept waiting.
  - The second crashed in Fluent (Scheme garbage-collection error) after three of the four bifurcations.
  - `sample_bifurcations.py --only` now resumes bifurcation by bifurcation and saves after each one. The basilar tip and the right ICA end were sampled in fresh sessions.
  - If a session hangs, Fluent's `winkill.exe <pid>` stops the leftover `cx2610.exe` when Task Manager cannot.

### I-14 (12/11/2026): H2 hand edits made CFD-ready, new mesh
- **What the team's hand edits left:** holes, caps no longer flat, an outlet pinched to 16 % of its area (MCA_R), bitten ends, and a false bridge between the two A2s distal to the AComm.
- **Scripts that fixed them** (`tools/healthy-surface/`):
  - `fix_edited_surface.py`: holes, flat caps, pinched outlets.
  - `smooth_rebuild.py`: implicit rebuild; calibre median-filtered over ±5 mm and held within 0.95-1.15 r; extensions blended in; flat caps.
  - `cut_bridge.py`: the A2 bridge.
- **Surface:** `models/H2/1_surface/H2_surface-remesh_20261112.stl` (renamed from `_cfd_` when the H2 folder was cleaned; superseded on 13/11 and moved to `archive/superseded/H2/`, I-15).
- **Mesh** (`H2_volume-mesh_fluent-meshing-3layers_20261112.msh.h5`): 240,649 tetrahedra, minimum orthogonal quality 0.104, maximum aspect ratio 31.
  - The polyhedra conversion lowers the quality to 0.017 (438,775 cells), so H2 is run on tetrahedra, unlike D1/D2.
- **Not run yet.**

### I-13 (06-07/11/2026): healthy models, H2 made CFD-ready by script, H1 not usable
- **H1** (68 y), from the bundle `models/H1/1_surface/cow_meshing_candidate_20261106/`:
  - **Stub centrelines.** The supplied centreline and cut scripts gave 2 of 9 centrelines, so the cut left the basilar closed and few outlets.
  - **Ribbons.** Most vessels in the input surface are one-voxel ribbons. With the D1/D2 recipe the crop keeps one outlet only.
  - **Not usable by script:** it needs a new segmentation or a replacement healthy case.
- **H2** (58 y): `tools/healthy-surface/make_cfd_surface.py` applies the D1/D2 recipe with landmarks from a JSON file, plus a clean-up that replaces the manual Meshmixer erase-and-fill.
  - First version: 8 outlets. Its mesh had minimum orthogonal quality 0.0087 after polyhedra: many flat-closed stubs, ribbons, a loop of touching right-MCA branches.
  - Cleaned version: 6 outlets. Two thin outlets were dropped: MCA_L_2, 1.4 mm, and a PCA_R side branch.
  - What made the cells degenerate (quality 0.000-0.0013) was vessels pressed against an outlet extension, and thin sheets. A final pass erases and fills walls under 0.6 mm and gaps under 0.3 mm. Changing mesh sizes did not help.
  - Caps are protected; an earlier version lost 21 % of the PCA_R_1 cap.
  - **Result: 294k cells written, 429k solved, minimum orthogonal quality 0.056, maximum aspect ratio 66; all caps within 1-4 % of the JSON.**
- **Not run yet.** Peers can test it with the command in `models/H2/README.md`.

### I-12 (01/11/2026): round-4 meshing, cell count and script problems
- **Target (Hugo, 01/11/2026): every model remeshed from an even surface, below 500k cells.** The 0.4 mm isotropic surface (`gmsh_mesh.py`) runs evenly across the joint between each vessel and its straight extension; Fluent Meshing remeshes it again (0.45-1.2 mm). The extensions themselves were not changed (they follow the cut normal, as is standard).
- **Which count:** Fluent converts the tetrahedra to polyhedra before solving, and with 3 prism layers this *adds* cells (D2_A: 432,785 written, 514,543 solved). Coarser settings write fewer cells but give more polyhedra (D2_A: 311-394k written gave 521-547k solved), so the solved count could not be pushed below 500k for D2 with these settings. The maximum size does not change the count (0.4-1.2, 1.4 and 1.6 mm gave 509-510k for D1_A). Round-4 meshes: written 413,901 / 413,693 / 432,785 / 420,176, solved 496,347 / 495,030 / 514,543 / 506,608 (D1_A / D1_R / D2_A / D2_R). **Decided (Hugo, 01/11/2026): the limit counts the mesh as written**, so all four meet it (docs/05 12a).
- Script problems found on the way, all fixed: (1) Fluent does not overwrite an existing transcript, so a rerun left the old one (`setup_steady_cow.py` now deletes it first); (2) `check_mesh.py` read the count before the conversion (now also reads Fluent's size table after it); (3) stopping a background job left its Fluent session running, and two jobs then collided on the single Student licence and overwrote meshes; all round-4 meshes and runs were redone in one sequential pass afterwards.

### I-11 (01/11/2026): D1_A outlet cap dented by the self-intersection repair
- The 31/10 clean-up of D1_A (`gmsh_mesh.py --repair`, pymeshfix) dented the 1.5 mm `outlet_PCA_R_1` cap: only 1.41 of 1.70 mm² stayed in the cap plane, so about 17 % of that outlet was meshed as wall. **This applies to round 3** (and round 2) of D1_A. D1_R was not affected.
- Fix: `gmsh_mesh.py --local-repair` refills only the self-intersecting faces (4, about 41 mm from the cap, near the right MCA), fairs the patch and remeshes it. All caps within 1-2 % of the JSON; no self-intersections; volume −0.2 %.

### I-10 (01/11/2026): outlet flow split not physiological, diagnosis
Round 3 split (ACA / MCA / PCA): D1 25 / 62 / 12 %, D2 15 / 57 / 28 %; healthy about 24-28 / 50-52 / 22-24 % (docs/11). Causes found, largest first:
1. **Geometry (our processing).** D2 had only one ACA outlet because the second A2 was closed (I-9). Per vessel, D2's 15 % is about normal (about 12 % per A2).
2. **D1 basilar inlet only 2.0 mm wide**, so with the inflow split by area it takes **7.9 %** of the inflow (D2: 23.2 %; healthy about 23 %, A14 *(our arithmetic)*); ICA left / right 52 / 40 %. Measured every 1 mm along the vessel: 2.0 mm from the cap through the extension and the 6 mm of native vessel, then the tip and P1s of about 1.4 mm. **The straight extension is not the cause** (it copies the cut section). In the original IntrA surface the basilar tapers to about 2.1 mm only in the last mm below the tip, where our cut sits; further down, above the vertebral junction, it is about 3.0-3.4 mm (oblique slices). Decision 13: keep the cut; decision 5: keep the split by area.
3. **0 Pa at every outlet**: the split follows only the resistance of the vessels kept in the model (D1's MCAs take 62 %). Resistance outlets (A3) would fix it; **decided 01/11/2026 (Hugo): keep 0 Pa for now** (docs/05 decision 3).
4. **Uniform inlet profile** on 5-diameter extensions (entrance length about 17 diameters at Re about 350): affects local WSS a little, not the split. Replaced by a parabolic profile from round 4 (decision 10). **Checked on D1_A with the round-3 mesh** (only the profile changed, `*_preliminary-parabolic_20261101.*`): outlet split identical to 0.01 %, wall-averaged WSS 5.59 → 5.46 Pa (−2.2 %), maximum WSS unchanged (85.5 Pa), mean wall pressure 945 → 943 Pa; converged in 100 iterations. Same check on D1_R: WSS 5.62 → 5.50 Pa (−2.2 %), split unchanged.
Total inflow (9.9 mL/s) and mean inlet velocity (0.25 m/s) are in the healthy range and were not changed.

### I-9 (01/11/2026): D2's second A2 closed by the surface pipeline
- AN213 (D2_A and D2_R) had a single ACA outlet. The original surface has both A2s up to about 38 mm above the ring plane; stage 2 of `tools/surface-remesh/` cut the second one about 8 mm above the AComA and closed it with a flat cap, so no flow left through it. It is a full-size A2 (2.25 mm), not a twig.
- Fix: `tools/surface-remesh/reopen_branch.py` cuts it 1.25 mm below the old cap (first round section, circularity 0.957), adds a 3-diameter extension (6.75 mm) and names it `outlet_ACA_2`. D2_R is cut at exactly the same plane. New files `models/D2_A/1_surface/D2_A_surface-remesh_aca2-open_20261101.stl`, `D2_A_openings_aca2-open_20261101.json` (used for both D2 models) and `models/D2_R/1_surface/D2_R_surface-remesh_script-fill_aca2-open_20261101.stl`; volumes +0.022 mL. The old files are kept.
- D1 has both A2 outlets. The other flat patches in both models are twig bases below the 1.2 mm rule.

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

## Bifurcation angles (01/11/2026, round-4 surfaces)
`tools/postproc/bifurcation_angles.py` + `bifurcation_wss.py`, results in `models/<ID>/4_results/<ID>_results_bifurcation-angles_20261101.json`, figure `results/comparison/fig_bifurcation_angles_20261101.png`. Angle between the two daughters measured 3 mm past the junction; the range for 2-4 mm is up to about 20 deg, so only clear differences count. R models (anatomy before the aneurysm), angle / WSS within 4 mm:

| | ICA end L | ICA end R | MCA split L | MCA split R | Basilar tip |
|---|---|---|---|---|---|
| D1_R | **142 deg / 12.2 Pa** (aneurysm) | 137 / 11.2 | 102 / 12.3 | 133 / 11.6 | 75 / 3.9 |
| D2_R | 113 / 6.3 | 136 / 7.2 | 50 / 6.4 | **132 deg / 9.7 Pa** (aneurysm) | 73 / 2.1 |

D2: the aneurysm MCA split is much wider than the other MCA split and, without the aneurysm, the most loaded of the five (with the aneurysm 7.7 Pa). D1: the aneurysm ICA end does not stand out. In both patients the aneurysm points towards the larger-angle daughter (Guo et al. found mostly the smaller-angle one). Diagnostics also checked: residual histories (`fig_convergence_*`) and the inlet profiles given to Fluent follow the parabola, peak 2x the mean (`fig_inlet_profiles_*`).

## Round 4 results (01/11/2026, preliminary)
| Model | Cells written / solved | Min orth. quality | Iterations | Wall WSS mean / max (Pa) | Aneurysm-region WSS mean / p99 (Pa) | Outlet split ACA / MCA / PCA (%) |
|---|---|---|---|---|---|---|
| D1_A | 413,901 / 496,347 | 0.0215 | 85 | 5.31 / 78.7 | 9.06 / 28.3 | 25.3 / 62.7 / 12.1 |
| D1_R | 413,693 / 495,030 | **0.1001** | 84 | 5.33 / 79.1 | 10.42 / 31.8 | 25.3 / 62.7 / 12.0 |
| D2_A | 432,785 / 514,543 | 0.0039 | 81 | 4.19 / 69.9 | 7.00 / 25.1 | **21.0** / 51.7 / 27.3 |
| D2_R | 420,176 / 506,608 | 0.0032 | 80 | 4.21 / 71.8 | 8.45 / 26.6 | **20.7** / 52.1 / 27.2 |
| H2 (14/11, A2s split, SCAs removed) | 213,497 tetrahedra (no poly) | **0.11** | 104 | 4.29 / 40.7 | – | 31.3 / **40.7** / 28.0 |
| H2 (14/11, A2s split, superseded) | 226,073 tetrahedra (no poly) | 0.11 | 107 | 4.21 / 41.6 | – | 31.5 / 40.4 / 28.1 |
| H2 (13/11, superseded) | 234,980 tetrahedra (no poly) | 0.113 | 104 | 4.37 / 35.0 | – | 27.9 / 42.6 / 29.5 |
| H2 (12/11, superseded) | 240,649 tetrahedra (no poly) | 0.104 | 106 | 4.69 / 56.3 | – | 32.9 / 33.2 / 33.9 |

**H2 (run 13/11/2026, same set-up, on tetrahedra, MCA_L_2 restored, I-15):**
- Inflow split by area: BA 20 %, ICA_L 37 %, ICA_R 44 %. Mass imbalance 5e-10 kg/s. Mean wall pressure 743 Pa (990 Pa on 12/11, one more outlet at 0 Pa).
- **Outlet split ACA / MCA / PCA 27.9 / 42.6 / 29.5 %.**
  - Per outlet (%): ACA_1 20.4, ACA_2 7.5, MCA_L_1 9.7, MCA_L_2 14.3, MCA_R_1 18.6, PCA_L 11.9, PCA_R 17.6.
  - The MCA share rose from 33 % to 43 %, and the ACA share is now in the healthy range (24-28 %).
  - The MCA share is still below healthy (50-52 %) and D2 (52 %), and the PCA share is above (healthy 22-24 %).
  - **What is left is the segmentation, not the cutting:** the right MCA has a single 1.9 mm outlet and no branch of 1.2 mm or more within 45 mm, and the MCA trunks taper from 3 mm to 2 mm.
  - **Decided 13/11/2026 (Hugo): reported as a limitation**, with 0 Pa outlets kept (docs/05 decision 15 and limitations list).
- The 12/11 run (6 outlets, MCA 33 %) is superseded; its files are in `archive/superseded/H2/`.

Compared with round 3: **D2's split is now close to healthy** (ACA 15 → 21 %, MCA 57 → 52 %; healthy about 24-28 / 50-52 / 22-24 %) because the second A2 is open (I-9). D1's split hardly changes; its low PCA share comes from the 2.0 mm basilar inlet (I-10, decisions 5 and 13). Wall-averaged WSS is 5-7 % lower than in round 3 (2 % of that from the parabolic inlet, the rest from the mesh and, for D2, the extra outlet). The aneurysm-region result is unchanged in direction and size: removing the aneurysm raises the region's mean WSS by 15 % (D1) and 21 % (D2), as in round 3 (14 % and 21 %).

## Round 3 results (01/11/2026, superseded)
| Model | Cells | Min orth. quality | Iterations | Wall WSS mean / max (Pa) | Aneurysm-region WSS mean / p99 (Pa) | Outlet split ACA / MCA / PCA (%) |
|---|---|---|---|---|---|---|
| D1_A | 770,309 | 0.0192 | 100 | 5.59 / 85.5 | 9.5 / 32.0 | 25.3 / 62.4 / 12.2 |
| D1_R | 737,695 | 0.0353 | 99 | 5.62 / 87.9 | 10.8 / 33.3 | 25.3 / 62.4 / 12.3 |
| D2_A | 797,075 | 0.0395 | 100 | 4.49 / 75.3 | 8.2 / 30.3 | 15.1 / 57.0 / 27.9 |
| D2_R | 741,156 | 0.0018 | 99 | 4.51 / 74.1 | 9.9 / 34.3 | 14.9 / 57.2 / 27.9 |

Aneurysm region = wall within 6 mm of the aneurysm centre (includes the dome in A models). Literature comparison: [11](11-results-vs-literature.md).

## 17/11/2026 - streamlines of the six models (analysis only, nothing solved)
- Fluent opened the saved case and data of the six valid runs (D1_A, D1_R, D2_A, D2_R round 4 of 01/11; H1 tube-rebuild mca-split 16/11; H2 mca-split 16/11) read-only and exported the node velocity (EnSight Gold) with `tools/fluent-setup/export_volume_field.py` to `results/comparison/flow/volume/` (about 100 MB per model, do not commit).
- `tools/postproc/flow_paths.py` traces steady streamlines offline (own tracer; VTK's tracer stopped early on the polyhedral mesh). 98-99.9 % of the flux of each model reaches an outlet; the rest leaves the fluid, stagnates or runs 8000 steps. `flow_paths_figures.py` draws the figures. Outputs in `results/comparison/flow/` (flow_paths.json, fig_flow_*_20261117.png).
- ParaView renders (18/11): `tools/postproc/pv_flow_figures.py` uses ParaView's stream tracer, which works on the exported node velocity. `pv_site_video.py` animates the flow at both sites; `site_video_encode.py` encodes the videos.

## 18/11/2026 - flow reaching the aneurysm sites (analysis only, nothing solved)
- `tools/postproc/site_flow.py` uses the inlet-seeded paths of 17/11, at the ICA end L (D1 site) and the MCA split R (D2 site) in all six models.
- **Site flux:** the share of the inflow that crosses the parent artery 2.5 mm before the bifurcation point:
  - ICA end L: H1 22 %, H2 24 %, D1 46-49 %, D2 20 %;
  - MCA split R: H1 21 %, H2 7 %, D1 21-26 %, D2 23-26 %.
- **Origin:** all of it comes from the same-side ICA.
- **Into the sac:** 47 % of the D2 site flux enters the sac; 3 % at D1.
- **D1 sac location:** the sac centroid is 11 mm from the left ICA end point (docs/05 limitations).

## 27/11/2026 - which inlet feeds the aneurysm neck (analysis only, nothing solved)
- `tools/postproc/final_presentation_figures.py` uses the inlet-seeded paths of 17/11 (`streamlines_<M>.npz`, neck region = R-mesh nodes within 1.5 mm of the sac).
- **Origin:** in all four patient models every path crossing the neck segment comes from one inlet. D1_A/D1_R: left ICA, carrying 52.4 / 52.9 % of the total inflow; 13.9 / 15.6 % of its flow crosses the neck. D2_A/D2_R: right ICA, 42.6 / 42.8 %; 43.2 / 50.2 %.
- **Neck flux** as a share of the total inflow: D1 7.3 / 8.3 %, D2 18.4 / 21.4 %.
- Output: `results/comparison/final_presentation/neck_inflow.json`.
- 3D wall-WSS views at the two sites: `tools/postproc/pv_site_wss.py` -> `results/comparison/flow/site_wss/`.
