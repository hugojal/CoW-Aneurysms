# D2_R

IntrA AN213 with the aneurysm virtually removed. State **R** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: **0.249 m/s** (9.9 mL/s split by inlet area, [docs/07](../../docs/07-meshing-and-fluent-brief.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| aneurysm-removal | `D2_R aneurysm-removal:` | script fill done 20/10/2026 | `0_aneurysm-removal/` (dome selection, hole model, neck markers, raw fill) |
| surface-remesh | `D2_R surface-remesh:` | **done 20/10/2026** (from the script fill) | `1_surface/D2_R_surface-remesh_script-fill_20261020.stl`, `D2_R_zones_script-fill_20261020/` |
| volume-mesh | `D2_R volume-mesh:` | todo | `2_volume-mesh/` |
| fluent-setup | `D2_R fluent-setup:` | todo | `3_fluent-setup/` |
| results | `D2_R results:` | todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
