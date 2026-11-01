# D1_R

IntrA AN208 with the aneurysm virtually removed. State **R** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: **0.241 m/s** (9.9 mL/s split by inlet area, [docs/07](../../docs/07-meshing-and-fluent-brief.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| aneurysm-removal | `D1_R aneurysm-removal:` | script fill done 20/10/2026 | `0_aneurysm-removal/` (dome selection, hole model, neck markers, raw fill) |
| surface-remesh | `D1_R surface-remesh:` | **done 20/10/2026** (from the script fill) | `1_surface/D1_R_surface-remesh_script-fill_20261020.stl`, `D1_R_zones_script-fill_20261020/` |
| volume-mesh | `D1_R volume-mesh:` | **round 3 (01/11/2026)**: Fluent Meshing, 5 prism layers, 737,695 cells, min orthogonal quality 0.035 after polyhedra (below the 0.1 criterion) | `2_volume-mesh/D1_R_volume-mesh_fluent-meshing_20261101.msh.h5`, `NOTES.md` |
| fluent-setup | `D1_R fluent-setup:` | **current run 01/11/2026** (converged, exact mass balance) | `3_fluent-setup/` summary JSON, transcript, `NOTES.md` (case file git-ignored) |
| results | `D1_R results:` | wall fields exported, figures in `results/comparison/`; site metrics todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
