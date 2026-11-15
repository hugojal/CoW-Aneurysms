# H1

H1 is the healthy comparison slot. The received 06/11 candidate bundle is labelled as a 68-year-old CASILab/UNC case; it is superseded. The active replacement segmentation is from IXI subject `IXI072-HH-2324-MRA`; do not attribute this replacement to UNC/MIDAS. Confirm IXI072's exact age from the IXI demographics before reporting it. IXI describes its cohort as normal, healthy participants.

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H1 segmentation:` | candidate regenerated at threshold 0.25, 15/11; visual/clinical acceptance pending | `1_surface/H1_segmentation-mra_thr025_20261115.stl` and `_info.json` |
| surface-clean | `H1 surface-clean:` | candidate cleaned and topologically validated, 15/11 | `1_surface/H1_surface-remesh_thr025_20261115.stl` |
| surface-remesh | `H1 surface-remesh:` | candidate with 3 inlets, 7 outlets and named zones; ready for volume meshing | surface, openings JSON and zoned STL in `1_surface/` |
| volume-mesh | `H1 volume-mesh:` | validated: 375,262 cells, min orthogonal quality 0.1127, max skewness 0.8873 | `2_volume-mesh/` |
| fluent-setup | `H1 fluent-setup:` | configured and saved 15/11; no initialization or solver iterations | `3_fluent-setup/H1_fluent-setup_steady-carreau_20261115.cas.h5` |
| results | `H1 results:` | todo | `4_results/` |

The 06/11 bundle is a separate, superseded CASILab/UNC candidate; the active MRA source and byte-for-byte provenance check are in `1_surface/NOTES.md`. A 0.25 segmentation threshold and 30 mm crop yielded a validated candidate with 3 inlets and 7 outlets. The crop differs from the usual 45 mm and must be disclosed in comparisons. The volume mesh passes the project cell-count, orthogonal-quality and skewness limits, and the steady Carreau case is configured. No simulation has been run. See each step's notes for settings and QC.

File names for accepted pipeline outputs are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
