# H1

H1 is the healthy comparison slot. The received 06/11 candidate bundle is labelled as a 68-year-old CASILab/UNC case; it is superseded. The active replacement segmentation is from IXI subject `IXI072-HH-2324-MRA`; do not attribute this replacement to UNC/MIDAS. Confirm IXI072's exact age from the IXI demographics before reporting it. IXI describes its cohort as normal, healthy participants.

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H1 segmentation:` | MRA segmentation generated 07/11; surface generation/validation pending | `data/healthy/` (git-ignored), settings in `H1_segmentation-mra_20261107_info.json` |
| surface-clean | `H1 surface-clean:` | 06/11 supplied candidate bundle superseded; MRA segmentation is the active source | `1_surface/` |
| surface-remesh | `H1 surface-remesh:` | pending; 06/11 candidate bundle is not CFD-ready and is superseded | `1_surface/` |
| volume-mesh | `H1 volume-mesh:` | todo | `2_volume-mesh/` |
| fluent-setup | `H1 fluent-setup:` | todo | `3_fluent-setup/` |
| results | `H1 results:` | todo | `4_results/` |

The 06/11 processing bundle and its diagnostics are kept together in `1_surface/cow_meshing_candidate_20261106/`; it is a separate, superseded CASILab/UNC candidate. The active IXI072 MRA source and the byte-for-byte provenance check are recorded in `1_surface/NOTES.md`. The old candidate's centerlines and cut/remesh fail validation, and its attempted MeshFix repair was rejected because it removes substantial geometry. Attempts to generate the active MRA surface found only two outlet candidates. Final cleanup did not finish after more than 2,200 CPU seconds; a larger ray batch reached about 21 GB RAM and was stopped. No validated surface, volume mesh, or H1 simulation is ready yet. See the bundle README.

File names for accepted pipeline outputs are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
