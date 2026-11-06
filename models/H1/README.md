# H1

healthy volunteer 1 (MRA, 68 y), CASILab/UNC. State **H** (H healthy, A with aneurysm, R aneurysm removed).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H1 segmentation:` | todo | `0_input/` |
| surface-clean | `H1 surface-clean:` | candidate source mesh received; provenance/geometry review pending | `1_surface/cow_meshing_candidate_20261106/CoW_patient_68years.stl` |
| surface-remesh | `H1 surface-remesh:` | candidate cut and intermediates received; **not CFD-ready** (open caps, common frame, named zones and validation pending) | `1_surface/cow_meshing_candidate_20261106/` |
| volume-mesh | `H1 volume-mesh:` | todo | `2_volume-mesh/` |
| fluent-setup | `H1 fluent-setup:` | todo | `3_fluent-setup/` |
| results | `H1 results:` | todo | `4_results/` |

The supplied H1 processing bundle is kept together in `1_surface/cow_meshing_candidate_20261106/`, as received. It contains the source STL, centerlines, remeshed and cut surfaces, and the four scripts. The candidate is not a validated surface-remesh step: the cut-generation script explicitly leaves openings uncapped. See the bundle README before continuing.

File names for accepted pipeline outputs are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
