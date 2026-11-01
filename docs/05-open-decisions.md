# 05 — Open decisions

Defaults are set so the project can start. Change only if the team decides otherwise. Updated 24/10/2026.

| # | Decision | Default | Basis |
|---|---|---|---|
| 1 | One patient or more | **Four anatomies (2 healthy, 2 with aneurysm), six models** (decided 19–20/10/2026). Run one model fully first, then the rest. | [06](06-geometries.md), [08](08-model-matrix-and-aneurysm-removal.md) |
| 1a | What to do with the aneurysm in the diseased models | **DECIDED 20/10/2026: three states, as in A1, A11, A12.** H1, H2 healthy; D1_R, D2_R = diseased anatomy with the aneurysm virtually removed (tests whether the future aneurysm site already shows the high-risk signature and whether the healthy models show it at the equivalent bifurcation); D1_A, D2_A = with the aneurysm, descriptive only. Supervisor (Manal Barrouhou) agreed by e-mail and asked for literature (04 §A-bis). | 04 §A-bis, [08](08-model-matrix-and-aneurysm-removal.md) |
| 1b | Blood model | **Carreau non-Newtonian** (decided 19/10/2026) | A9, A10 (03). Newtonian run kept as a comparison on one geometry. |
| 2 | Steady or pulsatile | **Steady** (cycle-averaged flow), all six models. Optional: one pulsatile run on one R model to measure the difference and obtain OSI. | A4: steady with cycle-averaged inflow gave unbiased WSS (abstract only; full text still to read) |
| 3 | Where do flow and pressure come from | **Flow: A3 (9.9 mL/s total). Pressure: 0 Pa outlets (A1, A2).** | See 03 |
| 4 | WSS thresholds | **None fixed; compare relatively** | No validated 2022+ threshold found (04 §B) |
| 5 | ICA/BA flow ratio | **Split by inlet area** | Open gap in 04 §D; revisit if a source appears |
| 6 | Include PComAs | **Yes, if segmented** | A2: model completeness changes results |
| 7 | How the R models are filled | **Script fill now** (MeshLab hole fill + fairing, `tools/aneurysm-removal/`); a Meshmixer fill can replace it later and `finish_removed.py` finishes it the same way. | 08 §4 |
| 8 | Volume mesh | **Fluent Meshing by hand**, same settings for all six, at most 500k cells, 5 prism layers. Gmsh and TetGen failed on these surfaces (21/10/2026). | [07](07-meshing-and-fluent-brief.md) |
| 9 | Git workflow | **Everyone pushes directly to `main`**, one commit per finished step of one model, message `<MODEL> <step>: ...`, `git pull --rebase` first, no force-push. (Changed 24/10/2026; earlier plan was one branch per step.) | [09](09-repo-workflow.md) |
| 10 | Inlet profile | **Uniform velocity** at each inlet (same mean velocity, 9.9 mL/s split by area) in the main runs; a developed parabolic profile is an optional sensitivity run on one model. | [03](03-parameters.md), [BC/velocity-profile.md](../BC/velocity-profile.md) |
| 11 | Fluent set-up | **Scripted** (`tools/fluent-setup/setup_steady_cow.py`, PyFluent) so all six models get identical settings; a BDF volume mesh is accepted by Fluent, but only meshes passing the quality checks of [07](07-meshing-and-fluent-brief.md) count. (31/10/2026) | [07](07-meshing-and-fluent-brief.md) |
| 12 | Mesh acceptance criteria | **OPEN (01/11/2026).** With 5 prism layers the meshes have 0.74-0.80 M cells and minimum orthogonal quality 0.0018-0.040, against the planned 500k and 0.1. Option A: accept up to the Student limit (about 1 M) and minimum orthogonal quality above 0.01 (the level at which Fluent warns), remesh D2_R. Option B: keep 500k and 0.1 with 3 layers and a coarser surface. | [10](10-simulation-log.md) I-8 |

## Known limitations of the decisions above (state them in the report)
- **Steady flow:** the steady WSS approximates the time-averaged WSS (A4) but is not equal to it (Carreau is nonlinear). We get **no OSI, relative residence time or systolic peaks**. That matters little for the initiation question (high WSS, WSS gradient, apex pressure, all available steady) and more for the descriptive A models, where flow in the sac is oscillatory. Transient initiation indices (aneurysm formation index, gradient oscillatory number) cannot be tested.
- **Outlets at 0 Pa** fix the flow split by geometry alone; real territories differ in resistance (Sci Rep 2024 resistance study), which affects the communicating arteries and the ICA terminus. A4 found the outflow strategy changed WSS little inside the aneurysm, not at the communicating arteries.
- **Different processing:** the diseased models went through the remesh recipe in `tools/surface-remesh/`; the healthy ones must go through the same recipe, or smoothing and cut positions can masquerade as a healthy-versus-diseased difference.
- **Different sources:** IntrA (modality, resolution and ages unknown) versus MRA of healthy volunteers.
- **Labels and frames:** L/R names and outlet names (ACA, MCA, PCA) are assigned by position, not by an expert; the L/R assumption is unverified.
- **Inlet split by area**, not measured; **rigid wall**; **two patients per group**, so no population-wide claim.
- **Removed aneurysm** is an estimate of the pre-aneurysm artery; the parent vessel may have remodelled.
