# D2_R

**02/12/2026 stricter quality follow-up.** The 448,317-cell mesh reached minimum orthogonal quality 0.152801 and maximum volume-cell skewness 0.847199. [Meshing settings](2_volume-mesh/NOTES.md) · [Converged Fluent run](3_fluent-setup/D2_R_fluent-setup_summary_prism-repair_20261202.json)

**02/12/2026 mesh quality rerun.** The new mesh has 448,317 volume cells, minimum orthogonal quality 0.120005 and maximum volume-cell skewness 0.879995. Fluent converged in 99 iterations. [Meshing settings and artifact](2_volume-mesh/NOTES.md) · [Run summary](3_fluent-setup/D2_R_fluent-setup_summary_mesh-quality_20261202.json)

IntrA AN213 with the aneurysm virtually removed. State **R** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: same mean velocity at every inlet (9.9 mL/s split by inlet area), parabolic profile from round 4 ([docs/03](../../docs/03-parameters.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| aneurysm-removal | `D2_R aneurysm-removal:` | script fill done 20/10/2026 | `0_aneurysm-removal/` (dome selection, hole model, neck markers, raw fill) |
| surface-remesh | `D2_R surface-remesh:` | **done 20/10/2026** (from the script fill); second A2 reopened 01/11/2026 | `1_surface/D2_R_surface-remesh_script-fill_20261020.stl`, `D2_R_zones_script-fill_20261020/`, `*_aca2-open_20261101.*` |
| volume-mesh | `D2_R volume-mesh:` | **round 4 (01/11/2026)**: Fluent Meshing, 3 prism layers, 420,176 cells written / 506,608 solved, min orthogonal quality 0.0032 after polyhedra | `2_volume-mesh/D2_R_volume-mesh_fluent-meshing-3layers_20261101.msh.h5`, `NOTES.md` |
| fluent-setup | `D2_R fluent-setup:` | **round 4 run 01/11/2026, preliminary** (parabolic inlet, converged, exact mass balance) | `3_fluent-setup/` summary JSON, transcript, `NOTES.md` (case file git-ignored) |
| results | `D2_R results:` | wall fields exported, figures in `results/comparison/`; site metrics todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
