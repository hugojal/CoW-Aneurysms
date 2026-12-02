# D2_A

**02/12/2026 stricter quality follow-up.** The 466,044-cell mesh reached minimum orthogonal quality 0.157267 and maximum volume-cell skewness 0.842733. [Meshing settings](2_volume-mesh/NOTES.md) · [Converged Fluent run](3_fluent-setup/D2_A_fluent-setup_summary_prism-repair_20261202.json)

**02/12/2026 mesh quality rerun.** The new mesh has 466,044 volume cells, minimum orthogonal quality 0.120011 and maximum volume-cell skewness 0.879989. Fluent converged in 99 iterations. [Meshing settings and artifact](2_volume-mesh/NOTES.md) · [Run summary](3_fluent-setup/D2_A_fluent-setup_summary_mesh-quality_20261202.json)

IntrA AN213, aneurysm at the MCA bifurcation (-x side). State **A** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: same mean velocity at every inlet (9.9 mL/s split by inlet area), parabolic profile from round 4 ([docs/03](../../docs/03-parameters.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| surface-clean | `D2_A surface-clean:` | done 19/10/2026 (holes closed in Meshmixer, team) | `0_input/D2_A_surface-clean_20261019.stl` |
| surface-remesh | `D2_A surface-remesh:` | **done 20/10/2026**; second A2 reopened 01/11/2026 | `1_surface/D2_A_surface-remesh_20261020.stl`, `D2_A_zones_20261020/`, `D2_A_openings_20261020.json`, `*_aca2-open_20261101.*` |
| volume-mesh | `D2_A volume-mesh:` | **round 4 (01/11/2026)**: Fluent Meshing, 3 prism layers, 432,785 cells written / 514,543 solved, min orthogonal quality 0.0039 after polyhedra | `2_volume-mesh/D2_A_volume-mesh_fluent-meshing-3layers_20261101.msh.h5`, `NOTES.md` |
| fluent-setup | `D2_A fluent-setup:` | **round 4 run 01/11/2026, preliminary** (parabolic inlet, converged, exact mass balance) | `3_fluent-setup/` summary JSON, transcript, `NOTES.md` (case file git-ignored) |
| results | `D2_A results:` | wall fields exported, figures in `results/comparison/`; site metrics todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).

