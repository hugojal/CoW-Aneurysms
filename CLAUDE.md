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
7. [docs/06-geometries.md](docs/06-geometries.md) — the 4 geometries (2 healthy, 2 aneurysm), sources and licences.
8. [docs/07-handoff-segmentation-meshing.md](docs/07-handoff-segmentation-meshing.md) — self-contained brief for the person doing segmentation and meshing.
9. [docs/08-model-matrix-and-aneurysm-removal.md](docs/08-model-matrix-and-aneurysm-removal.md) — **the plan**: the six models, what is compared, the aneurysm-removal method and acceptance checks.
10. [docs/09-repo-workflow.md](docs/09-repo-workflow.md) — **git rules**: nobody pushes to `main`; each finished step of one model goes on a branch `<MODEL>/<step>` (e.g. `D1_A/volume-mesh`), merged after validation.

## Folders
`data/` raw data, never overwrite (`data/diseased/` = IntrA download; use `IntrA/IntrA/complete/` only; `data/healthy/` still to come) · `geometry/` all STL models, map in [geometry/README.md](geometry/README.md): `meshmixer/` (team's repaired inputs), `meshmixer_processed/` (D1_A, D2_A), `aneurysm_removal/` (D1_R, D2_R; Meshmixer inbox `final_meshmixer/`), `healthy/` (H1, H2), `_superseded/` · `mesh/<ID>/` · `sim/<ID>/` Fluent cases · `results/<ID>/` and `results/comparison/` · `report/` · `skills/` agent skills (read the relevant SKILL.md before that step). `<ID>` = H1, H2, D1_A, D1_R, D2_A, D2_R.

## Rules
- **Git:** never push to `main`; work on a branch `<MODEL>/<step>` (docs/09). `data/` and `.venv/` are not in the repo.
- Never overwrite raw data or existing case files; save new states with a date suffix (`name_YYYYMMDD`).
- Nothing from `docs/04-literature.md` marked UNVERIFIED goes into the report as a citation. Never invent references; check against the DOI/PubMed page.
- No patient identifiers: CT data stays local, describe only anonymous metadata.
- SI units in Fluent (mesh in mm → scale to m), Pa, s. Dates DD/MM/YYYY.
- Confirm with the user before irreversible Fluent actions (re-initialise, run, exit).
