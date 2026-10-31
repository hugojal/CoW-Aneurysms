# D1_R

IntrA AN208 with the aneurysm virtually removed. State **R** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: **0.241 m/s** (9.9 mL/s split by inlet area, [docs/07](../../docs/07-meshing-and-fluent-brief.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| aneurysm-removal | `D1_R aneurysm-removal:` | script fill done 20/10/2026 | `0_aneurysm-removal/` (dome selection, hole model, neck markers, raw fill) |
| surface-remesh | `D1_R surface-remesh:` | **done 20/10/2026** (from the script fill) | `1_surface/D1_R_surface-remesh_script-fill_20261020.stl`, `D1_R_zones_script-fill_20261020/` |
| volume-mesh | `D1_R volume-mesh:` | **candidate** (Gmsh tetrahedra from a cleaned surface, polyhedra in Fluent: orthogonal quality above 0.1; no prism layers) | `2_volume-mesh/D1_R_volume-mesh_gmsh-poly-ready_20261031.bdf`, `.stl`, `_report.json`, `NOTES.md` |
| fluent-setup | `D1_R fluent-setup:` | **candidate run 31/10/2026** (converged, mass balance ok; no prism layers) | `3_fluent-setup/D1_R_fluent-setup_steady-carreau_poly_20261031.cas.h5`, summary JSON, transcript, `NOTES.md` |
| results | `D1_R results:` | todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
