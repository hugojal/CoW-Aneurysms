# H2

Healthy volunteer 2 (MRA, 57 y), CASILab/UNC. State **H** (H healthy, A with aneurysm, R aneurysm removed).

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H2 segmentation:` | done (source volume and binary surface added) | `0_input/H2_segmentation_source_20261025.nrrd.zip`, `0_input/H2_segmentation_binary_20261025.stl` |
| surface-clean | `H2 surface-clean:` | done (STL provided; checks pending) | `0_input/H2_surface-clean_20261024.stl` |
| surface-remesh | `H2 surface-remesh:` | candidate outputs available; validation, common frame, named zones and CFD-ready surface pending | `1_surface/H2_surface-remesh_*_candidate_20261025.*` (see `1_surface/NOTES.md`) |
| volume-mesh | `H2 volume-mesh:` | todo | `2_volume-mesh/` |
| fluent-setup | `H2 fluent-setup:` | todo | `3_fluent-setup/` |
| results | `H2 results:` | todo | `4_results/` |

Candidate-generation scripts are in `tools/H2-processing/`. The candidate cut STL is uncapped and is **not** a volume-meshing input yet. Final surfaces must follow the shared recipe and ring frame in `tools/surface-remesh/` and `docs/07-meshing-and-fluent-brief.md`.

File names are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
