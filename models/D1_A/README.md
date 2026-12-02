# D1_A

**02/12/2026 stricter quality follow-up.** The 468,372-cell mesh reached minimum orthogonal quality 0.160667 and maximum volume-cell skewness 0.839333. [Meshing settings](2_volume-mesh/NOTES.md) · [Converged Fluent run](3_fluent-setup/D1_A_fluent-setup_summary_prism-repair_20261202.json)

**02/12/2026 mesh quality rerun.** The new mesh has 468,372 volume cells, minimum orthogonal quality 0.113100 and maximum volume-cell skewness 0.886900. Fluent converged in 97 iterations. [Meshing settings and artifact](2_volume-mesh/NOTES.md) · [Run summary](3_fluent-setup/D1_A_fluent-setup_summary_mesh-quality_20261202.json)

IntrA AN208, aneurysm at the ICA terminus (+x side). State **A** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: same mean velocity at every inlet (9.9 mL/s split by inlet area), parabolic profile from round 4 ([docs/03](../../docs/03-parameters.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| surface-clean | `D1_A surface-clean:` | done 19/10/2026 (holes closed in Meshmixer, team) | `0_input/D1_A_surface-clean_20261019.stl` |
| surface-remesh | `D1_A surface-remesh:` | **done 20/10/2026** | `1_surface/D1_A_surface-remesh_20261020.stl`, `D1_A_zones_20261020/`, `D1_A_openings_20261020.json` |
| volume-mesh | `D1_A volume-mesh:` | **round 4 (01/11/2026)**: Fluent Meshing, 3 prism layers, 413,901 cells written / 496,347 solved, min orthogonal quality 0.0215 after polyhedra | `2_volume-mesh/D1_A_volume-mesh_fluent-meshing-3layers_20261101.msh.h5`, `NOTES.md` |
| fluent-setup | `D1_A fluent-setup:` | **round 4 run 01/11/2026, preliminary** (parabolic inlet, converged, exact mass balance) | `3_fluent-setup/` summary JSON, transcript, `NOTES.md` (case file git-ignored) |
| results | `D1_A results:` | wall fields exported, figures in `results/comparison/`; site metrics todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
