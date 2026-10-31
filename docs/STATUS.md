# STATUS

Last update: 31/10/2026 (exploratory Fluent runs of all four diseased models, Fluent set-up scripts, BC note in the docs). Per-model status table: [models/README.md](../models/README.md).

## Where we are
Six models (H1, H2, D1_A, D1_R, D2_A, D2_R; D1 = IntrA AN208, D2 = IntrA AN213; plan in [08](08-model-matrix-and-aneurysm-removal.md)).

| Step | D1_A | D1_R | D2_A | D2_R | H1 | H2 |
|---|---|---|---|---|---|---|
| surface-clean | done | – | done | – | todo | 58 y candidate; connectivity checks pending |
| aneurysm-removal | – | script fill | – | script fill | – | – |
| surface-remesh (CFD-ready surface) | **done** | **done** | **done** | **done** | todo | 58 y candidates; uncapped and unvalidated |
| volume-mesh | candidate (Gmsh, fails quality) | candidate (Gmsh, fails quality) | candidate (Gmsh, fails quality) | candidate (Gmsh, fails quality) | todo | todo |
| fluent-setup | **exploratory run** | **exploratory run** | **exploratory run** | **exploratory run** | todo | todo |
| results | todo | todo | todo | todo | todo | todo |

**Next step: volume meshes of the four diseased models, by hand in Fluent Meshing**, recipe in [07](07-meshing-and-fluent-brief.md). D2_A now has a Gmsh BDF candidate (31/10/2026); its quality and Fluent zone compatibility are unvalidated, so the volume-mesh step remains open. Inlet velocities: 0.241 m/s (D1) and 0.249 m/s (D2). H2 has the 58-year-old binary surface and candidate centerline/remesh/cut files. Its communicating arteries were slightly thickened by the owner to connect two blocks; connectivity and geometric effect need validation. The cut STL is uncapped and not CFD-ready. Confirm its source and healthy-control eligibility, then apply the shared ring frame, openings/zones and surface checks. H1 still needs its surface recipe.

## Decisions taken (details in [05](05-open-decisions.md))
- Six models in three states; blood is Carreau; steady, laminar, rigid wall, 9.9 mL/s split by inlet area, 0 Pa outlets; WSS compared relatively (no fixed thresholds). Known limitations (steady flow gives no OSI, 0 Pa outlets, different processing and sources) are listed in 05.
- R models are the script fills for now; a Meshmixer fill may replace them.
- Volume mesh by hand in Fluent Meshing: Gmsh and TetGen failed on the 85k-triangle surfaces and fTetWild is slow and alters the surface (tested 21/10/2026 on D1_A). The fTetWild script is kept in `tools/volume-mesh/` as an unvalidated fallback.
- Git: everyone pushes directly to `main`, one commit per finished step of one model, message `<MODEL> <step>: ...` ([09](09-repo-workflow.md)).

## History
- 31/10/2026: Gmsh meshes of D2_R, D1_A, D1_R (D1 surfaces had 4 self-intersecting faces each, repaired in MeshLab) and exploratory Fluent runs of all four diseased models (summaries in each `3_fluent-setup/`). Common results: mass imbalance below 1e-7 kg/s, WSS area average 4.0-4.8 Pa, maximum 27-34 Pa, but minimum orthogonal quality 5e-4 to 9e-4 (D1: aspect ratio 3300), no prism layers, continuity 1.9e-5 to 3.4e-5: **not usable for the comparison yet**. A first look: A vs R WSS maxima differ (D2: 34.3 vs 26.7 Pa; D1: 29.9 vs 31.9 Pa) but this is within what the mesh can change. First Fluent run, D2_A (exploratory, Gmsh mesh): `tools/fluent-setup/setup_steady_cow.py` imports the BDF, names the 12 openings from the openings JSON, sets Carreau, 9.9 mL/s split by area (0.2497 m/s), 0 Pa outlets, steady laminar; 2,500 iterations; mass imbalance 2.5e-10 kg/s; WSS average 4.0 Pa, maximum 34.3 Pa; continuity 1.5e-5. Mesh min orthogonal quality 5.9e-5, no prism layers, so not accepted (`models/D2_A/3_fluent-setup/NOTES.md`). Also: reference authors in `BC/velocity-profile.md` corrected, H2 case is 58 y (healthy control confirmed by the owner, dataset citation pending), `.gitattributes` forces LF.
- 31/10/2026: D2_A Gmsh BDF volume-mesh candidate added with source `.geo`; node/element counts recorded, but project acceptance checks remain pending.
- 18/10/2026: scaffold, literature redone with a 2022–2026 limit (PubMed and full texts), parameters in [03](03-parameters.md).
- 19/10/2026: Carreau blood (A9); four-geometry plan; IntrA inspected (only `complete/` usable; 103 whole trees); AN208 and AN213 extracted.
- 20/10/2026: D1_A and D2_A cropped, cut, aligned (ring frame) and remeshed at 0.4 mm. Correction: AN208's aneurysm is on the ICA terminus, not the AComA. Supervisor (Manal Barrouhou) agreed with the approach and asked for supporting literature (A1, A11, A12, A13 in 04 §A-bis); plan changed to six models; script fills of both necks made (0.033 and 0.094 mL removed).
- 21/10/2026: volume-meshing tests; project environment `.venv` created; repository workflow written.
- 25–26/10/2026: first-draft paper written in LaTeX (`report/CoW_Group_First_Draft/`), commit hooks added (`.githooks/`), H2 candidate surface received.

- 29/10/2026: H2 replacement files added from the supplied willis/cow folder: a binary segmentation surface, centerlines, adaptive remesh candidate and uncapped cut candidate; scripts are now repository-relative. The 57-year-old case was removed from the current tree because its CoW was split into two blocks with extremely thin communicating arteries. The 58-year-old case has slightly thickened communicating arteries per the model owner; validate connectivity and quantify this change. The cut candidate is not CFD-ready. Its filenames use topcow_mr_sano2, so source dataset and healthy-control eligibility remain open. Earlier 57-year-old commits remain in Git history.
- 22–24/10/2026: project pushed to github.com/hugojal/CoW-Aneurysms (PR 1 merged). Repository reorganised by model and step (`models/<ID>/<step folder>/`, `tools/`, `archive/`), files renamed `<MODEL>_<step>_<variant>_<date>`, docs and scripts updated to the new paths (`finish_removed.py` re-tested: reproduces D1_R, 82,476 faces, 5.058 mL).

## Open
- **Next: proper volume meshes** (Fluent Meshing, 5 prism layers, orthogonal quality above 0.1) for D2_A, D1_A, D1_R, D2_R, then rerun `tools/fluent-setup/setup_steady_cow.py` and `report_case.py` on each; compare with the exploratory runs to see how mesh dependent WSS is. Continuity target 1e-5 needs more iterations or a better mesh.
- Inlet profile: runs use uniform velocity; decide whether to add a parabolic-profile sensitivity run (`BC/velocity-profile.md`).
- H2 dataset citation (Natalia is checking); the paper has a placeholder.
- Hooks in `.githooks/` enforce commit-message format, 50 MB limit and no raw data; each person must run `git config core.hooksPath .githooks` once.
- H2 source/health eligibility remains open: supplied filenames use topcow_mr_sano2; confirm the dataset and whether it qualifies as a healthy control. Verify the communicating arteries are connected and quantify the owner-reported thickening. The cut mesh needs caps, the common ring frame, named zones and openings JSON.
- WSS gradient computation (probably the ParaView surface gradient); ROI size rule is 1.5 parent diameters (08 §2).
- H1 (68 y) still needs its surface files. H2 now uses the provisional 58-year-old case; the previous 57-year-old geometry was withdrawn for disconnected blocks and very thin communicating arteries.
- ICA/BA flow ratio from 2022+ literature (04 §D), optional.
- First-draft paper (`report/CoW_Group_First_Draft*`, 26/10/2026): done; update the models table and status wording when volume meshes exist. Reference list verified against PubMed 25/10/2026 except IntrA (pages) and Bullitt 2005 (confirm it is the paper the CASILab data page asks to cite).
- Abstract-only papers (A4–A6, A8) need their full text read before they are cited in the report.
- The seminar deck (`report/MOS_Seminar_2_Circle_of_Willis_v3.pptx`) slide 11 still words the steady-flow limitation as "no OSI or time-averaged WSS"; see 05 for the corrected wording.

## Notes
- Brief said Meng 2014 was in *Stroke*; it is in *AJNR*. WSS thresholds dropped (unconfirmed).
- `/deep-research` is not available here; a project version is in `skills/deep-research/`.
- Methodology presentation was on 21/10/2026.







