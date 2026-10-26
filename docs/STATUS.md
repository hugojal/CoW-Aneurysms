# STATUS

Last update: 25/10/2026 (H2 files brought into line with the naming rules; commit hooks added). Per-model status table: [models/README.md](../models/README.md).

## Where we are
Six models (H1, H2, D1_A, D1_R, D2_A, D2_R; D1 = IntrA AN208, D2 = IntrA AN213; plan in [08](08-model-matrix-and-aneurysm-removal.md)).

| Step | D1_A | D1_R | D2_A | D2_R | H1 | H2 |
|---|---|---|---|---|---|---|
| surface-clean | done | – | done | – | todo | provided; checks pending |
| aneurysm-removal | – | script fill | – | script fill | – | – |
| surface-remesh (CFD-ready surface) | **done** | **done** | **done** | **done** | todo | candidate; checks pending |
| volume-mesh | **next** | **next** | **next** | **next** | todo | todo |
| fluent-setup / results | todo | todo | todo | todo | todo | todo |

**Next step: volume meshes of the four diseased models, by hand in Fluent Meshing**, recipe in [07](07-meshing-and-fluent-brief.md). Inlet velocities: 0.241 m/s (D1) and 0.249 m/s (D2). H2 has candidate outputs, but still needs the shared surface recipe, ring frame, named openings/zones and validation; H1 still needs the same surface recipe (`tools/surface-remesh/README.md`) before meshing.

## Decisions taken (details in [05](05-open-decisions.md))
- Six models in three states; blood is Carreau; steady, laminar, rigid wall, 9.9 mL/s split by inlet area, 0 Pa outlets; WSS compared relatively (no fixed thresholds). Known limitations (steady flow gives no OSI, 0 Pa outlets, different processing and sources) are listed in 05.
- R models are the script fills for now; a Meshmixer fill may replace them.
- Volume mesh by hand in Fluent Meshing: Gmsh and TetGen failed on the 85k-triangle surfaces and fTetWild is slow and alters the surface (tested 21/10/2026 on D1_A). The fTetWild script is kept in `tools/volume-mesh/` as an unvalidated fallback.
- Git: everyone pushes directly to `main`, one commit per finished step of one model, message `<MODEL> <step>: ...` ([09](09-repo-workflow.md)).

## History
- 18/10/2026: scaffold, literature redone with a 2022–2026 limit (PubMed and full texts), parameters in [03](03-parameters.md).
- 19/10/2026: Carreau blood (A9); four-geometry plan; IntrA inspected (only `complete/` usable; 103 whole trees); AN208 and AN213 extracted.
- 20/10/2026: D1_A and D2_A cropped, cut, aligned (ring frame) and remeshed at 0.4 mm. Correction: AN208's aneurysm is on the ICA terminus, not the AComA. Supervisor (Manal Barrouhou) agreed with the approach and asked for supporting literature (A1, A11, A12, A13 in 04 §A-bis); plan changed to six models; script fills of both necks made (0.033 and 0.094 mL removed).
- 21/10/2026: volume-meshing tests; project environment `.venv` created; repository workflow written.
- 25–26/10/2026: first-draft paper written in LaTeX (`report/CoW_Group_First_Draft/`), commit hooks added (`.githooks/`), H2 candidate surface received.
- 22–24/10/2026: project pushed to github.com/hugojal/CoW-Aneurysms (PR 1 merged). Repository reorganised by model and step (`models/<ID>/<step folder>/`, `tools/`, `archive/`), files renamed `<MODEL>_<step>_<variant>_<date>`, docs and scripts updated to the new paths (`finish_removed.py` re-tested: reproduces D1_R, 82,476 faces, 5.058 mL).

## Open
- Hooks in `.githooks/` enforce commit-message format, 50 MB limit and no raw data; each person must run `git config core.hooksPath .githooks` once.
- H2 owner (Natalia Pérez): make `tools/H2-processing/` scripts use repo-relative paths; the H2 surface still needs caps, ring frame, named zones, openings JSON.
- WSS gradient computation (probably the ParaView surface gradient); ROI size rule is 1.5 parent diameters (08 §2).
- Healthy models: surface meshes (68 y and 57 y) exist with the team but are not in the repo; commit them as `H1 surface-clean: ...` and `H2 surface-clean: ...`.
- ICA/BA flow ratio from 2022+ literature (04 §D), optional.
- First-draft paper (`report/CoW_Group_First_Draft*`, 26/10/2026): done; update the models table and status wording when volume meshes exist. Reference list verified against PubMed 25/10/2026 except IntrA (pages) and Bullitt 2005 (confirm it is the paper the CASILab data page asks to cite).
- Abstract-only papers (A4–A6, A8) need their full text read before they are cited in the report.
- The seminar deck (`report/MOS_Seminar_2_Circle_of_Willis_v3.pptx`) slide 11 still words the steady-flow limitation as "no OSI or time-averaged WSS"; see 05 for the corrected wording.

## Notes
- Brief said Meng 2014 was in *Stroke*; it is in *AJNR*. WSS thresholds dropped (unconfirmed).
- `/deep-research` is not available here; a project version is in `skills/deep-research/`.
- Methodology presentation was on 21/10/2026.


