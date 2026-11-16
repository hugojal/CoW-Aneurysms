# STATUS

Last update: 16/11/2026 (final 5-page report `report/CoW_Final_Report_20261116.pdf` (two columns, 4 figures, 3 tables, references on page 6; figures by `tools/postproc/final_report_figures.py`). Earlier on 16/11/2026 (publication-style manuscript with the velocity analysis of all six models: `report/CoW_Manuscript_20261116.pdf` (cross-sections every vessel `tools/fluent-setup/sample_sections.py`, `tools/postproc/velocity_analysis.py`, `publication_figures.py`, `make_tables.py`; one colour family per variable on the 2D maps; pre-submission checklist inside). Earlier on 16/11/2026 (the right MCA bifurcation restored in H1 and H2 (docs/10 I-21): both rerun (H1 165 it., ACA/MCA/PCA 23.1/40.6/36.3 %; H2 106 it., 33.5/36.5/30.1 %); D2's MCA split R is not unusual next to the healthy right splits; figures, report and deck redone. Earlier on 16/11/2026 (H1 added to the flat map and the healthy comparison figures (`tools/postproc/cow_map.py`, `healthy_comparison.py`); new preliminary report `report/CoW_Group_Preliminary_Report_20261116.pdf` with both healthy models; Seminar 3 deck updated (same file). Earlier on 16/11/2026 (H1 solved on the tube-rebuild mesh: converged in 95 iterations, ACA / MCA / PCA 20.0 / 46.5 / 33.5 %, all four branch-flow checks pass (docs/10 I-20, `models/H1/README.md`). Earlier on 16/11/2026 (H1 surface rebuilt as smooth tubes (calibre jumps removed, docs/10 I-19), remeshed: 177,813 cells, min OQ 0.102; setup-only case saved, not run). Earlier: 15/11/2026 (Seminar 3 deck: `report/MOS_Seminar_3_Circle_of_Willis_20261115.pptx`, 18 slides, built from the Seminar 2 deck with the final methods and the preliminary results. H1 MRA replacement has a validated candidate CFD surface: 3 inlets, 7 outlets; threshold 0.25, 30 mm crop. Fluent volume mesh meets the cell-count, OQ and skewness thresholds; setup-only case saved, no simulation run. Details in [H1 notes](../models/H1/1_surface/NOTES.md) and incident I-18). Earlier: 15/11/2026 (first H1 MRA surface attempt: 3 inlets, 2 outlet candidates; cleanup exceeded 2,200 CPU seconds and was stopped. A 5,000-face ray batch reached about 21 GB RAM and was stopped). 14/11/2026 (new preliminary report with the final H2 run and the 2D CoW maps: `report/CoW_Group_Preliminary_Report_20261114.pdf`. H2: superior cerebellar arteries (probably) removed, basilar tip now a real P1 split, rerun: ACA / MCA / PCA 31.3 / 40.7 / 28.0 %, docs/10 I-17; 2D CoW map `tools/postproc/cow_map.py`; H2's fused A2 outlet split into two, rerun: ACA / MCA / PCA 31.5 / 40.4 / 28.1 %, docs/10 I-16). Earlier: 13/11/2026 (new preliminary report with the healthy comparison: `report/CoW_Group_Preliminary_Report_20261113.pdf`, figures by `tools/postproc/healthy_comparison.py`. H2: the second left M2 restored, remeshed and run again. MCA share 33 to 43 %, left MCA bifurcation now in the model). Earlier: 12/11/2026 (H2 cleaned up and run). Earlier: 07/11/2026 (H2 CFD-ready surface by script; H1 new segmentation from the MRA). Earlier: 01/11/2026 (round 4: flow diagnosis, D2's second A2 reopened, parabolic inlet, all four remeshed with 3 prism layers at about 0.5 M cells; results preliminary). Simulation and incident log: [10](10-simulation-log.md). Per-model status table: [models/README.md](../models/README.md).

## Where we are
Six models (H1, H2, D1_A, D1_R, D2_A, D2_R; D1 = IntrA AN208, D2 = IntrA AN213; plan in [08](08-model-matrix-and-aneurysm-removal.md)).

| Step | D1_A | D1_R | D2_A | D2_R | H1 | H2 |
|---|---|---|---|---|---|---|
| surface-clean | done | – | done | – | candidate validated from MRA | done by script (clean-up in `tools/healthy-surface/`) |
| aneurysm-removal | – | script fill | – | script fill | – | – |
| surface-remesh (CFD-ready surface) | **done** | **done** | **done** | **done** | candidate: 3 inlets, 7 outlets; threshold/crop deviation documented | **done** (07/11, 3 inlets, 6 outlets) |
| volume-mesh | round 4 (3 prisms, 496k solved) | round 4 (495k, quality 0.100) | round 4 (515k solved) | round 4 (507k solved) | **validated:** 375k cells, min OQ 0.113, max skewness 0.887 | **done** (294k written, 429k solved, quality 0.056) |
| fluent-setup | **round 4, preliminary** | **round 4, preliminary** | **round 4, preliminary** | **round 4, preliminary** | **configured and saved** (no initialization/iterations) | todo |
| results | figures, whole-wall and aneurysm-region values | same | same | same | todo | todo |

**Next steps:** (1) review the non-standard 30 mm H1 crop and healthy anatomy, then run the saved case when the group is ready; (2) supervisor questions in the latest preliminary report; (3) mesh-independence check on one model; (4) per-bifurcation metrics. Current runs, figures and incidents: [10](10-simulation-log.md); comparison with the literature: [11](11-results-vs-literature.md).

## Decisions taken (details in [05](05-open-decisions.md))
- Six models in three states; blood is Carreau; steady, laminar, rigid wall, 9.9 mL/s split by inlet area with a parabolic profile (from round 4), 0 Pa outlets; WSS compared relatively (no fixed thresholds). Known limitations (steady flow gives no OSI, 0 Pa outlets, different processing and sources) are listed in 05.
- R models are the script fills for now; a Meshmixer fill may replace them.
- Volume mesh by hand in Fluent Meshing: Gmsh and TetGen failed on the 85k-triangle surfaces and fTetWild is slow and alters the surface (tested 21/10/2026 on D1_A). The fTetWild script is kept in `tools/volume-mesh/` as an unvalidated fallback.
- Git: everyone pushes directly to `main`, one commit per finished step of one model, message `<MODEL> <step>: ...` ([09](09-repo-workflow.md)).

## History
- 13/11/2026: **H2 MCA_L_2 restored, remeshed and run again** (docs/10 I-15).
  - **Surface:** the second left M2 was rebuilt from the segmentation with `tools/healthy-surface/restore_branch.py` and opened as `outlet_MCA_L_2` (D 1.87 mm), giving 7 outlets.
  - **Mesh:** 234,980 cells, quality 0.113.
  - **Run:** converged in 104 iterations. **Outlet split ACA / MCA / PCA 27.9 / 42.6 / 29.5 %** (was 33 / 33 / 34 %).
  - **New bifurcation:** the left MCA bifurcation is now in the model (84 deg, mean WSS 6.5 Pa, 1.46 x parent).
  - **Decided (Hugo, 13/11):** the low MCA share (about 50 % healthy) is reported as a limitation, with 0 Pa outlets kept (docs/05 decision 15). It comes from the segmentation: the right MCA has no branch of 1.2 mm or more to restore.
  - The 12/11 surface, mesh and results were moved to `archive/superseded/H2/`.
- 12/11/2026 (evening): **H2 folder cleaned and H2 run.**
  - **Cleanup:** current files renamed `*_20261112` without variant; everything superseded moved to `archive/superseded/H2/`. Provenance and processing history in `models/H2/README.md`.
  - **Run:** round-4 set-up on tetrahedra; converged in 106 iterations; WSS mean / max 4.69 / 56.3 Pa.
  - **Bifurcation metrics** with the same tools: ICA ends L / R 5.3 / 7.2 Pa, basilar tip 2.5 Pa (docs/12).
  - **Open:** the outlet split is ACA / MCA / PCA 33 / 33 / 34 %. H2 lacks MCA outlets (one 2 mm outlet per side), so its MCA territory is under-perfused. Restore the MCA branches before comparing flows (docs/10).
- 12/11/2026 (later): **H2 second hand edit made CFD-ready**. The A2 bridge distal to the AComm was cut and the calibre smoothed along every vessel (`smooth_rebuild.py --window 5 --fill 0.95 --trim 1.15`); separations kept. Surface `models/H2/1_surface/H2_surface-remesh_20261112.stl`. Mesh `models/H2/2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers_20261112.msh.h5`. Superseded H2 files were moved to `archive/superseded/H2/`: 240,649 tetrahedra, minimum orthogonal quality 0.104. Run it **without** `--poly` (the conversion gives 0.017). docs/10 I-14.
- 12/11/2026: **H2 hand edit fixed**. The team's hand edit of the clean H2 surface had 2 holes, 5 caps no longer flat and 3 narrowed outlets (MCA_R pinched to 16 % of its area). `tools/healthy-surface/fix_edited_surface.py` closed the holes, restored those outlet ends from the pre-edit surface, rebuilt the 9 extensions with flat caps and cleaned thin walls and self-intersections while keeping the thin PCom. Result: `models/H2/1_surface/H2_surface-remesh_edited-fixed_20261112.stl` + openings JSON; watertight, edits kept. Then rebuilt smooth (`smooth_rebuild.py`: bites and necks filled, flaps trimmed, flat caps): **`H2_surface-remesh_edited-smooth_20261112.stl`** + openings JSON is the current H2 surface; not meshed yet (models/H2/1_surface/NOTES.md).
- 06-07/11/2026: **H2 made CFD-ready by script** with the D1/D2 recipe plus a clean-up, all in `tools/healthy-surface/`. The recipe is: crop at 45 mm, flat cuts, extensions, ring frame. The clean-up:
  - breaks loops of touching vessels outside the ring;
  - removes side branches with no outlet;
  - erases and fills thin sheets and narrow gaps;
  - smooths the vessel-to-extension joints.

  The mesh is `models/H2/2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers-clean_20261106.msh.h5` with the openings JSON `models/H2/1_surface/H2_openings_clean_20261106.json`. **Not solved yet: peers can test it with `tools/fluent-setup/setup_steady_cow.py --poly --profile parabolic`.** The legacy H1 geometry labelled 68 years is from the same participant as IXI072, per owner confirmation; it gave one outlet with the same recipe because most vessels were one-voxel ribbons. See `models/H1/1_surface/NOTES.md` and docs/10 I-13.
- 06/11/2026: bifurcation metrics of the four diseased models (apex ROI, relative WSS, WSS gradient, daughters, rebuilt patch, impingement velocity and pressure, daughter flows): [12](12-bifurcation-results.md). D2's aneurysm site is the hotspot of its model before the aneurysm; D1's is not. Healthy models reviewed: H1 has no files; H2 is a TopCoW-named case (stroke-centre cohort, so maybe not a healthy control), cut with only 2 outlet cuts (distal twigs closed), 319 non-manifold edges, one communicating artery below 1 mm diameter over about 38 mm; not CFD-ready.
- 01/11/2026 (late): bifurcation angles, diameters and WSS per bifurcation extracted for the four models (docs/10); convergence and inlet-profile diagnostics; preliminary report reorganised by objectives O1-O4.
- 01/11/2026 (evening): **round 4.** Flow-split diagnosis (docs/10 I-10): D2's second A2 had been closed by the surface pipeline (reopened, `tools/surface-remesh/reopen_branch.py`); D1's basilar inlet is 2.0 mm (cut just below the tip, kept; split by area kept); 0 Pa outlets; the inlet profile does not change the split. Parabolic inlet profile added (`setup_steady_cow.py --profile parabolic`, files in `BC/profiles/`). D1_A's PCA_R_1 cap had been dented by pymeshfix (I-11, fixed with `--local-repair`). All four remeshed with 3 prism layers (I-12) and rerun: D2 split now close to healthy (ACA 21 %), region WSS A → R +15 % (D1) and +21 % (D2) as before. Round-3 result files renamed `*_preliminary-*`. The 500k limit counts the mesh as written (all four 414-433k).
- 01/11/2026: **round 3**: Fluent Meshing scripted (`tools/fluent-meshing/`), 5 prism layers, 0.74-0.80 M cells, all four diseased models converged; wall fields exported and plotted (`tools/postproc/`, `results/comparison/`); literature comparison (docs/11, new refs A14-A20); results report. Round-2 meshes and cases removed (in git history); Fluent case files are now git-ignored (about 60 MB each).
- 31/10/2026: **meshes and runs of the four diseased models.** The first Gmsh meshes had minimum orthogonal quality 5e-5 to 9e-4 because of a few sliver triangles in our surfaces (D1: two vertices 0.0005 mm apart; D1 surfaces also had 13 self-intersecting faces). Fix: `tools/volume-mesh/gmsh_mesh.py` (merge micro-edges, pymeshfix for D1, 0.4 mm remesh, Gmsh) plus polyhedra conversion in Fluent (`setup_steady_cow.py --poly`): minimum orthogonal quality 0.11-0.16, aspect ratio below 50, all runs converge in 77-86 iterations (continuity below 1e-5), mass imbalance below 3e-8 kg/s, inflow exactly 9.9 mL/s. Candidate results (WSS area average / maximum, Pa): D2_A 5.2 / 53.6, D2_R 5.2 / 44.4, D1_A 6.5 / 46.1, D1_R 6.5 / 44.6: the maximum is lower after aneurysm removal in both, the average does not change. **Still candidates:** no prism layers (near-wall WSS under-resolved, maxima mesh dependent), skewness not read, no mesh-independence check. The first tetrahedral runs were deleted (reproducible with the scripts). Also: reference authors in `BC/velocity-profile.md` corrected, H2 is 58 y (healthy control confirmed by the owner, dataset citation pending), `.gitattributes` forces LF.
- 18/10/2026: scaffold, literature redone with a 2022–2026 limit (PubMed and full texts), parameters in [03](03-parameters.md).
- 19/10/2026: Carreau blood (A9); four-geometry plan; IntrA inspected (only `complete/` usable; 103 whole trees); AN208 and AN213 extracted.
- 20/10/2026: D1_A and D2_A cropped, cut, aligned (ring frame) and remeshed at 0.4 mm. Correction: AN208's aneurysm is on the ICA terminus, not the AComA. Supervisor (Manal Barrouhou) agreed with the approach and asked for supporting literature (A1, A11, A12, A13 in 04 §A-bis); plan changed to six models; script fills of both necks made (0.033 and 0.094 mL removed).
- 21/10/2026: volume-meshing tests; project environment `.venv` created; repository workflow written.
- 25–26/10/2026: first-draft paper written in LaTeX (`report/CoW_Group_First_Draft/`), commit hooks added (`.githooks/`), H2 candidate surface received.

- 29/10/2026: H2 replacement files added from the supplied willis/cow folder: a binary segmentation surface, centerlines, adaptive remesh candidate and uncapped cut candidate; scripts are now repository-relative. The 57-year-old case was removed from the current tree because its CoW was split into two blocks with extremely thin communicating arteries. The 58-year-old case has slightly thickened communicating arteries per the model owner; validate connectivity and quantify this change. The cut candidate is not CFD-ready. Its filenames use topcow_mr_sano2, so source dataset and healthy-control eligibility remain open. Earlier 57-year-old commits remain in Git history.
- 22–24/10/2026: project pushed to github.com/hugojal/CoW-Aneurysms (PR 1 merged). Repository reorganised by model and step (`models/<ID>/<step folder>/`, `tools/`, `archive/`), files renamed `<MODEL>_<step>_<variant>_<date>`, docs and scripts updated to the new paths (`finish_removed.py` re-tested: reproduces D1_R, 82,476 faces, 5.058 mL).

## Open
- Mesh-independence check on one model and the per-bifurcation metrics in ParaView (WSS gradient, relative WSS, apex pressure and velocity).
- H2 dataset citation (Natalia is checking); the paper has a placeholder.
- Hooks in `.githooks/` enforce commit-message format, 50 MB limit and no raw data; each person must run `git config core.hooksPath .githooks` once.
- H2 source/health eligibility remains open: supplied filenames use topcow_mr_sano2; confirm the dataset and whether it qualifies as a healthy control. Verify the communicating arteries are connected and quantify the owner-reported thickening. The cut mesh needs caps, the common ring frame, named zones and openings JSON.
- WSS gradient computation (probably the ParaView surface gradient); ROI size rule is 1.5 parent diameters (08 §2).
- H1 (legacy STL labelled 68 y): confirmed to be the same participant as IXI072. The supplied surface (06/11) is not usable by script (ribbon vessels, one outlet after cropping). H2 uses the provisional 58-year-old case (the 57-year-old geometry was withdrawn) and has a CFD-ready mesh since 07/11; first run and check pending.
- ICA/BA flow ratio from 2022+ literature (04 §D), optional.
- First-draft paper (`report/CoW_Group_First_Draft*`, 26/10/2026): done; update the models table and status wording when volume meshes exist. Reference list verified against PubMed 25/10/2026 except IntrA (pages) and Bullitt 2005 (confirm it is the paper the CASILab data page asks to cite).
- Abstract-only papers (A4–A6, A8) need their full text read before they are cited in the report.
- The seminar deck (`report/MOS_Seminar_2_Circle_of_Willis_v3.pptx`) slide 11 still words the steady-flow limitation as "no OSI or time-averaged WSS"; see 05 for the corrected wording.

## Notes
- Brief said Meng 2014 was in *Stroke*; it is in *AJNR*. WSS thresholds dropped (unconfirmed).
- `/deep-research` is not available here; a project version is in `skills/deep-research/`.
- Methodology presentation was on 21/10/2026.







