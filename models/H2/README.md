# H2 — healthy model, 58-year-old MRA

**02/12/2026 stricter quality follow-up.** The 479,885-cell mesh reached minimum orthogonal quality 0.160573 and maximum volume-cell skewness 0.839427. [Meshing settings](2_volume-mesh/NOTES.md) · [Converged Fluent run](3_fluent-setup/H2_fluent-setup_summary_prism-repair_20261202.json)

**02/12/2026 mesh quality rerun.** The refined model has 479,885 volume cells, minimum orthogonal quality 0.122128 and maximum volume-cell skewness 0.877872. Fluent converged in 132 iterations. [Meshing settings and artifact](2_volume-mesh/NOTES.md) · [Run summary](3_fluent-setup/H2_fluent-setup_summary_mesh-quality_20261202.json)

## Current files (16/11/2026)
| Step | File | What it is |
|---|---|---|
| segmentation | `0_input/H2_segmentation_binary_20261029.stl` | the binary segmentation surface as supplied (not modified) |
| surface-remesh | `1_surface/H2_surface-remesh_mca-split_20261116.stl` + `H2_openings_mca-split_20261116.json` (+ `_preview_` png) | CFD surface (details below) |
| | `1_surface/H2_landmarks_20261106.json` | ring hubs and inlet ends, source frame (used by `make_cfd_surface.py`) |
| volume-mesh | `2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers_mca-split_20261116.msh.h5` | Fluent mesh used for CFD |
| | `2_volume-mesh/H2_volume-mesh_gmsh-poly-ready_mca-split_20261116.stl` (+ report), `H2_volume-mesh_zones_mca-split_20261116.stl` | intermediate surfaces of the meshing chain |
| fluent-setup | `3_fluent-setup/` | round-4 steady run of 16/11 (right MCA split restored) (see below) |
| results | `4_results/` | |

**16/11/2026: right MCA bifurcation restored** (see the run section; the surface text below describes the 14/11 surface, which is in `archive/superseded/H2/1_surface/`).

**The CFD surface (14/11 version).** One closed piece, 68,090 faces, 4.59 mL. It is in the ring frame: origin at the centroid of the two ICA termini and the basilar tip, ring in the x-y plane, +z superior. The JSON gives the transform from the source frame.
- **Openings:** 3 inlets (ICA_L, ICA_R, BA) and 7 outlets (ACA_1 and ACA_2 = the two A2s, MCA_L_1, MCA_L_2, MCA_R_1, PCA_L_1, PCA_R_1), with flat caps and straight extensions (5 D for inlets, 3 D for outlets, as D1/D2).
- **Loops:** only the circle itself (both PComs, the AComm, both P1s); no other vessel touches it.

**The mesh.** 213,497 cells with 3 prism layers (0.45-1.2 mm). Minimum orthogonal quality 0.11.
- **Run it on tetrahedra, without `--poly`.** On the 12/11 mesh the polyhedra conversion lowered the quality to 0.017. This is the one set-up difference from D1/D2.

Older versions are in `archive/superseded/H2/`, with the full notes of every step (`NOTES_history.md`). They are kept for traceability only; do not use them.

## Data provenance
- **Source:** a 58-year-old time-of-flight MRA case supplied by the model owner (Natalia) on 29/10/2026, from the shared `willis/cow` folder. The files carry the prefix `topcow_mr_sano2`, which suggests the TopCoW challenge data. **Not yet verified:** the exact dataset, its licence and the citation (Natalia is checking; the paper has a placeholder).
- **Healthy control:** confirmed by the model owner (STATUS, 31/10/2026). There is no independent check, and TopCoW includes stroke-centre cohorts, so state this in the report.
- **Input:** only the binary segmentation surface was supplied; the image volume was not. The owner had already thickened the communicating arteries slightly, to join two blocks of the segmentation. That change is not quantified; mention it in the report.
- **Replaced case:** an earlier 57-year-old case was withdrawn (CoW in two blocks, very thin communicating arteries).
- **No patient identifiers** are kept in the repository.

## What was done (06-14/11/2026)
1. **Surface by script** (`tools/healthy-surface/make_cfd_surface.py`, 06-07/11). The D1/D2 recipe:
   - crop at 45 mm from the ring, flat perpendicular cuts at round sections, straight extensions, ring frame, 0.4 mm remesh;
   - a clean-up that breaks loops of touching vessels, removes side branches and erases and fills thin sheets and narrow gaps.

   Result: 3 inlets and 6 outlets. Two thin outlets were dropped: MCA_L_2 (1.4 mm) and a PCA_R side branch.
2. **First hand edit by the team** (Meshmixer, 12/11). It left two holes, five caps no longer flat and three narrowed outlets (MCA_R pinched to 16 % of its area). `fix_edited_surface.py` closed the holes, restored those outlet ends from the pre-edit surface and rebuilt every extension and cap.
3. **Smooth rebuild** (`smooth_rebuild.py`, 12/11). Bitten segments and ragged necks near some outlets were filled and flaps trimmed. It works on an implicit (signed-distance) surface combined with tubes along the centrelines.
4. **Second hand edit by the team** (12/11). Remeshed, and touching vessels separated by hand (narrowest gap kept: 0.48 mm).
5. **Final pass** (12/11):
   - **False A2 bridge cut** (`cut_bridge.py`): a 2.4 mm link where the two A2s touch about 25 mm from the ICA termini. The AComm, at about 14 mm, is kept.
   - **Calibre smoothed along every vessel** (`smooth_rebuild.py --sigma 0.2 --fill 0.95 --trim 1.15 --trim-add 0.15 --window 5`). The wall is held within 0.95-1.15 times the radius median-filtered over ±5 mm, and the extension radius enters the same filter, so each vessel blends into its extension. Separations stay open, caps are re-cut flat at the same planes, then a 0.4 mm remesh.
6. **Mesh** (round-4 chain):
   - `gmsh_mesh.py --local-repair`;
   - `make_zoned_stl.py` (caps within 0.1-2.3 % of the JSON);
   - `watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24`.

7. **Second left M2 restored as `outlet_MCA_L_2`** (13/11), after the 12/11 run gave only 33 % of the flow to the MCAs.
   - The branch was in the surface but closed, and its distal part was 25 % narrower than in the segmentation.
   - `restore_branch.py` rebuilt it from the segmentation: skeleton centreline, calibre = running median of the section diameter, about 2 mm. It is cut 34 mm along the path from the ICA terminus (D 1.87 mm) and has a 3 D extension.
   - Then the step-5 `smooth_rebuild.py` pass was run again and the model remeshed (step 6). Opening areas changed by -6.6 to +5.1 %.
   - The right MCA has no branch of 1.2 mm or more to restore (its side branch is about 1.0 mm).

8. **The two A2s given their own outlets** (14/11). The 2D map and a check against the segmentation (`1_surface/H2_anterior-check_20261114.png`) showed the problem:
   - Since the clean-up of 06/11, one A2 had drained into a thin anterior-inferior branch (ACA_2, 1.4 mm).
   - The other A2 ended in a 3.0 mm outlet (ACA_1) that also held the fused continuation of the first.
   - In the segmentation the two A2s touch from about 26 mm anterior of the ring centre.
   - `recut_region.py --box -6 12 -60 -25 -12 25` removed everything beyond 25 mm anterior, where the A2s are still about 1 mm apart, and gave each A2 a 3 D extension along its own direction. Then `smooth_rebuild.py` was run again (same options) and the model remeshed.
   - **New outlets:** ACA_1 3.09 mm² (D 1.98) and ACA_2 3.05 mm² (D 1.97). The thin branch is dropped. The A2 outlets are about 30 mm along the path from the ICA termini, shorter than the 45 mm recipe.
   - Other openings changed by 0-5 %.

9. **Thin vessels at the basilar tip removed** (14/11, to approach the standard CoW anatomy).
   - On both sides a vessel of about 1.4 mm leaves the basilar tip beside the P1 and runs behind it to the P2. It is probably the superior cerebellar artery, which is not part of the CoW.
   - On the right it was fused to the P2 (as in the segmentation), opening a second basilar-to-PCA channel. On the left the team had separated it into a closed stub.
   - `cut_bridge.py --allow-end` erased both vessels and a dead-end twig on the right. Then `smooth_rebuild.py` was run again (opening areas -0.4 to -6 %) and the model remeshed.
   - **Result:** basilar, two P1s, PComs at the P1/P2 junctions and P2s to the outlets, nothing else.

**Geometry changes to state in the report:**
- crop and extensions as in D1/D2;
- the owner's thickening of the communicating arteries;
- the two dropped thin outlets;
- the A2 bridge removed;
- the calibre smoothed (lumen within -5 / +15 % of the local median radius);
- MCA_L_2 rebuilt from the segmentation (13/11);
- the A2s cut 25 mm anterior of the ring centre, before they fuse in the segmentation, each with its own outlet; the thin anterior-inferior branch dropped (14/11);
- the thin vessels beside the P1s (probably the superior cerebellar arteries) removed (14/11).

## Fluent set-up (round 4, same as D1/D2 except no polyhedra)
From the repo root, with the Python that has PyFluent (mcp/.venv). One Fluent session at a time (Student licence).

```bash
python tools/fluent-setup/setup_steady_cow.py H2 models/H2/2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers_sca-removed_20261114.msh.h5 models/H2/1_surface/H2_openings_sca-removed_20261114.json models/H2/3_fluent-setup --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_sca-removed_20261114
```

The model is steady, laminar, Carreau, rigid wall. The inflow is 9.9 mL/s split by inlet area, with parabolic profiles; outlets are at 0 Pa.

## Run (16/11/2026, preliminary; right MCA bifurcation restored)
- **Why the right split was missing:** the M1 forks at about 45 mm along the path (source frame (-40.2, -32.7, 21.0)), exactly where the 45 mm cut closed the model with a straight extension. Daughters in the binary segmentation: an anterior one of about 1.7 mm and a lateral-posterior one of about 1.3 mm (the early branch at 33 mm, 0.7-1.1 mm, is not used). Only the binary surface exists (no image), so nothing was re-segmented.
- **Fix:** the old extension was cut out (cylinder from the old cut plane to beyond the cap); `restore_branch.py` restored both daughters (`--name outlet_MCA_R_1 --start -36.3 -10.5 -0.3 --cut -41.0 -0.2 11.2`, D 1.34 mm; `--name outlet_MCA_R_2 ... --cut -42.6 -8.4 11.6`, D 0.95 mm); then `smooth_rebuild.py --sigma 0.2 --fill 0.95 --trim 1.15 --trim-add 0.15 --window 5` as on 14/11. 3 inlets, 8 outlets; watertight, one piece, no self-intersections.
- **Run:** 262,502 cells (min size 0.3 mm), minimum orthogonal quality 0.120; converged in 106 iterations, mass imbalance 5e-10 kg/s. Inflow by area: BA 19 %, ICA_L 37 %, ICA_R 44 %.
- **Wall:** WSS mean / maximum 4.45 / 53.4 Pa; mean static pressure 737 Pa.
- **Outlet split ACA / MCA / PCA: 33.5 / 36.5 / 30.1 %.** Per outlet (%): ACA_1 17.6, ACA_2 15.8, MCA_L_1 10.4, MCA_L_2 14.3, MCA_R_1 8.0, MCA_R_2 3.8, PCA_L 12.9, PCA_R 17.2. The right MCA now takes 11.8 % (it took 17.6 % through one 1.9 mm outlet): with 0 Pa outlets the flow follows the outlet size, and the two daughters are 1.3 and 0.95 mm. The MCA share is further below healthy (about 50 %): limitation of docs/05 decision 15.
- Files: `3_fluent-setup/H2_fluent-setup_summary_preliminary-round4_mca-split_20261116.json`, `4_results/H2_results_*_mca-split_20261116*`, `results/comparison/roi_metrics_H2_preliminary-round4_mca-split_20261116.json`, `results/comparison/fig_centrelines_H2_mca-split_20261116.png`.

| Bifurcation | Angle (deg) | Mean WSS (Pa) | p99 | WSS / parent | Gradient p99 (Pa/mm) | Static pressure at the apex (Pa) | Branch flow (check) |
|---|---|---|---|---|---|---|---|
| ICA end L | 143 | 5.29 | 14.6 | 1.13 | 9.6 | 656 | MCA 70 / A1 30 % (passes) |
| ICA end R | 144 | 7.36 | 24.5 | 1.09 | 27.3 | 947 | MCA 34 / A1 66 % (**fails**) |
| MCA split L | 89 | 5.87 | 15.7 | 1.11 | 18.5 | 613 | M2 32 / 68 % (**fails**) |
| **MCA split R** | 54 | 11.08 | 27.2 | 2.61 | 24.7 | 583 | M2 68 / 32 % (passes) |
| basilar tip | 120 | 3.90 | 10.2 | 1.30 | 5.8 | 764 | P1 L 59 / R 41 % (passes) |

- The relative WSS of the right split (2.61) comes from a wide, slow parent (2.28 mm, little flow) opening into two narrow daughters (1.7 and 1.6 mm after smoothing): the apex WSS rises, the parent's is low. Do not read it as a hot spot without the caveats above.
- Two branch-flow checks fail now (ICA end R, MCA split L); they passed before the right MCA lost flow (the right ICA now sends most of its flow to the ACA and the AComm). Do not use those two splits.

## Run (14/11/2026, superseded: no right MCA split)
`3_fluent-setup/H2_fluent-setup_summary_preliminary-round4_sca-removed_20261114.json` (+ transcript; case and data are not in git, regenerate with the command above).
- **Run:** converged in 104 iterations, mass imbalance 2e-10 kg/s.
- **Inflow split by area:** BA 19 %, ICA_L 37 %, ICA_R 44 %.
- **Wall:** WSS mean / maximum 4.29 / 40.7 Pa; mean static pressure 670 Pa.
- **Outlet split ACA / MCA / PCA: 31.3 / 40.7 / 28.0 %.**
  - Per outlet (%): ACA_1 15.9, ACA_2 15.4, MCA_L_1 9.6, MCA_L_2 13.5, MCA_R_1 17.6, PCA_L 12.1, PCA_R 15.9.
  - ACA is a little above healthy (24-28 %), because the A2 outlets are closer to the ring than the 45 mm recipe. MCA is below healthy (limitation, docs/05 decision 15).

**Bifurcations** (same tools as D1/D2; the right MCA bifurcation is outside the model):
- angles: `4_results/H2_results_bifurcation-angles_sca-removed_20261114.json`, figure `results/comparison/fig_centrelines_H2_sca-removed_20261114.png`;
- wall metrics: `results/comparison/roi_metrics_H2_preliminary-round4_sca-removed_20261114.json`;
- flows: `4_results/H2_results_bifurcation-flow_preliminary-round4_sca-removed_20261114.json`;
- wall fields: `4_results/H2_results_wall-fields_preliminary-round4_sca-removed_20261114.npz`.

| Bifurcation | Angle (deg) | Mean WSS (Pa) | p99 | WSS / parent | Branch flow (check) |
|---|---|---|---|---|---|
| ICA end L | 139 | 5.34 | 13.2 | 1.16 | MCA 65 / A1 35 % (passes) |
| ICA end R | 150 | 7.25 | 19.3 | 1.10 | MCA 51 / A1 49 % (fails: PCom) |
| MCA split L | 91 | 5.54 | 14.3 | 1.17 | 37 / 63 % (passes) |
| basilar tip | 127 | 3.91 | 10.7 | 1.30 | P1 L 56 / R 44 % (passes) |

**The basilar tip changed most.** It is now a real P1 split: angle 127 deg (was 155), P1s 2.6 and 2.9 mm (were 3.6 and 1.9: the fused vessel had been taken for a P1), mean WSS 3.9 Pa (was 2.4), 1.3 x the basilar. Its branch flow now passes the check. The other bifurcations changed by less than 0.3 Pa.

**Earlier runs** (12/11: 6 outlets; 13/11: fused A2 outlet; 14/11 before the SCA removal) are superseded; their files are in `archive/superseded/H2/`.
