# Project — CFD of the Circle of Willis (CoW) bifurcations

Question: which CoW bifurcations show haemodynamic conditions (WSS, pressure, velocity, flow) associated with higher susceptibility to aneurysm formation, and which flow/geometric features go with it?
Design (agreed 20/10/2026, supervisor Manal Barrouhou): **six models, three states**: 2 healthy (H1, H2), 2 diseased with the aneurysm (D1_A, D2_A) and the same 2 with the **aneurysm virtually removed** (D1_R, D2_R). D1 = IntrA AN208, D2 = IntrA AN213. Rigid-wall, steady, Carreau-blood CFD in Ansys Fluent. Keep it simple.

## Read first (in order)
1. [docs/STATUS.md](docs/STATUS.md) — done / next. **Update at the end of every session.**
2. [docs/01-context.md](docs/01-context.md) — clinical context, objective, scope.
3. [docs/02-pipeline.md](docs/02-pipeline.md) — step-by-step pipeline with inputs, outputs, done-criteria.
4. [docs/03-parameters.md](docs/03-parameters.md) — model + boundary-condition parameters and their source/status.
5. [docs/04-literature.md](docs/04-literature.md) — verified references and claims still to verify.
6. [docs/05-open-decisions.md](docs/05-open-decisions.md) — decisions the team has not closed.
7. [docs/06-geometries.md](docs/06-geometries.md) — the four anatomies (2 healthy, 2 aneurysm), sources and licences.
8. [docs/07-meshing-and-fluent-brief.md](docs/07-meshing-and-fluent-brief.md) — self-contained brief for volume meshing (Fluent Meshing) and Fluent set-up.
9. [docs/08-model-matrix-and-aneurysm-removal.md](docs/08-model-matrix-and-aneurysm-removal.md) — **the plan**: the six models, what is compared, the aneurysm-removal method and acceptance checks.
10. [docs/09-repo-workflow.md](docs/09-repo-workflow.md) — **git rules**: everyone pushes directly to `main`; one commit per finished step of one model, message `<MODEL> <step>: ...` (e.g. `D1_A volume-mesh: ...`); `git pull --rebase` first; hooks in `.githooks/` (`git config core.hooksPath .githooks`).
11. [docs/10-simulation-log.md](docs/10-simulation-log.md) — which meshes and runs are valid, and every incident so far. **Add a line for every new mesh or run.**
12. [docs/12-bifurcation-results.md](docs/12-bifurcation-results.md) — bifurcation metrics of the diseased models and the answers to the plan questions (08 §2).
13. [docs/13-paraview-files.md](docs/13-paraview-files.md) — **opening the solved flow in ParaView** (`models/<ID>/4_results/paraview/`: volume velocity, wall WSS, seed points) and recording videos.
14. [docs/14-second-draft-review.md](docs/14-second-draft-review.md) — **the professor's comments on the second draft (24/11/2026)**, one row each with what to change and its status; the checklist for the independent evaluator.

## Folders
- `models/<ID>/` — **all model files, one folder per model, one subfolder per step**: `0_input/` (or `0_aneurysm-removal/` for R), `1_surface/`, `2_volume-mesh/`, `3_fluent-setup/`, `4_results/`. Map, file-naming rule and status table: [models/README.md](models/README.md). `<ID>` = H1, H2, D1_A, D1_R, D2_A, D2_R.
- `tools/` — scripts that make the files (`surface-remesh/`, `aneurysm-removal/`, `volume-mesh/`); install notes in [tools/README.md](tools/README.md).
- `results/comparison/` — cross-model comparison. `report/` — current versions only: the **second draft** `CoW_Second_Draft_20261123/` (submitted PDF, the copy annotated by the professor, and an earlier `main.tex`; the final source is on Overleaf), the **final report** `CoW_Final_Report_20261127/` (+ `.pdf`, `.zip`; LaTeX rebuilt from the group's final PDF on 27/11, see STATUS), the **final presentation** `CoW_Final_Presentation_20261127/` (slides 10-13 rebuilt by `tools/report/edit_final_presentation.py`), the manuscript `CoW_Manuscript_20261116/`, the Seminar 3 deck and the supervisor-update deck v2 (`CoW_Supervisor_Update_20261118/`, `build_v2.js`). Earlier versions are in `archive/superseded/report/`. Each report folder is the LaTeX source with `references.bib`, the `.pdf` is compiled, the `.zip` uploads to Overleaf. `docs/` — notes (`docs/figures/` previews). `skills/` — agent skills (read the relevant `SKILL.md` before that step). `archive/` — superseded files, do not use.
- `data/` — raw third-party data (IntrA, MRA), git-ignored, never overwrite; use `IntrA/IntrA/complete/` only. `.venv/` — local Python environment, git-ignored.

## Rules
- **Git:** push directly to `main`, one commit per model and step, message `<MODEL> <step>: ...`; `git pull --rebase` before pushing; never force-push (docs/09). `data/` and `.venv/` are not in the repo.
- Never overwrite raw data or existing case files; save new states with a date suffix (`name_YYYYMMDD`).
- Nothing from `docs/04-literature.md` marked UNVERIFIED goes into the report as a citation. Never invent references; check against the DOI/PubMed page.
- No patient identifiers: CT data stays local, describe only anonymous metadata.
- SI units in Fluent (mesh in mm → scale to m), Pa, s. Dates DD/MM/YYYY.
- Confirm with the user before irreversible Fluent actions (re-initialise, run, exit).
