# D1_R

**02/12/2026 prism-transition repair.** The follow-up mesh has 442,503 cells, minimum orthogonal quality 0.157846 and maximum volume-cell skewness 0.842154. Fluent converged in 103 iterations. [Meshing settings](2_volume-mesh/NOTES.md) · [Run summary](3_fluent-setup/D1_R_fluent-setup_summary_prism-repair_20261202.json)

**02/12/2026 mesh quality rerun.** The new mesh has 416,838 volume cells, minimum orthogonal quality 0.106415 and maximum volume-cell skewness 0.893585. Fluent converged in 97 iterations. [Meshing settings and artifact](2_volume-mesh/NOTES.md) · [Run summary](3_fluent-setup/D1_R_fluent-setup_summary_mesh-quality_20261202.json)

IntrA AN208 with the aneurysm virtually removed. State **R** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: same mean velocity at every inlet (9.9 mL/s split by inlet area), parabolic profile from round 4 ([docs/03](../../docs/03-parameters.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| aneurysm-removal | `D1_R aneurysm-removal:` | script fill done 20/10/2026 | `0_aneurysm-removal/` (dome selection, hole model, neck markers, raw fill) |
| surface-remesh | `D1_R surface-remesh:` | **done 20/10/2026** (from the script fill) | `1_surface/D1_R_surface-remesh_script-fill_20261020.stl`, `D1_R_zones_script-fill_20261020/` |
| volume-mesh | `D1_R volume-mesh:` | **round 4 (01/11/2026)**: Fluent Meshing, 3 prism layers, 413,693 cells written / 495,030 solved, min orthogonal quality 0.1001 after polyhedra | `2_volume-mesh/D1_R_volume-mesh_fluent-meshing-3layers_20261101.msh.h5`, `NOTES.md` |
| fluent-setup | `D1_R fluent-setup:` | **round 4 run 01/11/2026, preliminary** (parabolic inlet, converged, exact mass balance) | `3_fluent-setup/` summary JSON, transcript, `NOTES.md` (case file git-ignored) |
| results | `D1_R results:` | wall fields exported, figures in `results/comparison/`; site metrics todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
