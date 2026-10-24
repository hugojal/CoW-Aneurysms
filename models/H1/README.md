# H1

healthy volunteer 1 (MRA, 68 y), CASILab/UNC. State **H** (H healthy, A with aneurysm, R aneurysm removed).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H1 segmentation:` | todo | `0_input/` |
| surface-clean | `H1 surface-clean:` | todo (surface mesh exists with the team member who segmented it) | `0_input/` |
| surface-remesh | `H1 surface-remesh:` | todo: same recipe and ring frame as D1/D2 | `1_surface/` |
| volume-mesh | `H1 volume-mesh:` | todo | `2_volume-mesh/` |
| fluent-setup | `H1 fluent-setup:` | todo | `3_fluent-setup/` |
| results | `H1 results:` | todo | `4_results/` |

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
