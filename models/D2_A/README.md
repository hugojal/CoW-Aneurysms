# D2_A

IntrA AN213, aneurysm at the MCA bifurcation (-x side). State **A** (H healthy, A with aneurysm, R aneurysm removed).

Inlet velocity for Fluent: **0.249 m/s** (9.9 mL/s split by inlet area, [docs/07](../../docs/07-meshing-and-fluent-brief.md)).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| surface-clean | `D2_A surface-clean:` | done 19/10/2026 (holes closed in Meshmixer, team) | `0_input/D2_A_surface-clean_20261019.stl` |
| surface-remesh | `D2_A surface-remesh:` | **done 20/10/2026** | `1_surface/D2_A_surface-remesh_20261020.stl`, `D2_A_zones_20261020/`, `D2_A_openings_20261020.json` |
| volume-mesh | `D2_A volume-mesh:` | **candidate** (Gmsh tetrahedra from a cleaned surface, polyhedra in Fluent: orthogonal quality above 0.1; no prism layers) | `2_volume-mesh/D2_A_volume-mesh_gmsh-poly-ready_20261031.bdf`, `.stl`, `_report.json`, `NOTES.md` |
| fluent-setup | `D2_A fluent-setup:` | **candidate run 31/10/2026** (converged, mass balance ok; no prism layers) | `3_fluent-setup/D2_A_fluent-setup_steady-carreau_poly_20261031.cas.h5`, summary JSON, transcript, `NOTES.md` |
| results | `D2_A results:` | todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).

