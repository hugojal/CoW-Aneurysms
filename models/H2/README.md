# H2

healthy volunteer 2 (MRA, 57 y), CASILab/UNC. State **H** (H healthy, A with aneurysm, R aneurysm removed).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H2 segmentation:` | todo | `0_input/` |
| surface-clean | `H2 surface-clean:` | done (STL provided; checks pending) | `0_input/H2_surface-clean_20261024.stl` |
| surface-remesh | `H2 surface-remesh:` | todo: same recipe and ring frame as D1/D2 | `1_surface/` |
| volume-mesh | `H2 volume-mesh:` | todo | `2_volume-mesh/` |
| fluent-setup | `H2 fluent-setup:` | todo | `3_fluent-setup/` |
| results | `H2 results:` | todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).

