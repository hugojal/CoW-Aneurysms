# H1

H1 is the healthy comparison slot. The owner confirms that the 06/11 STL labelled `CoW_patient_68years.stl` and the shared IXI subject `IXI072-HH-2324-MRA` are from the same participant. The active geometry was regenerated directly from the shared IXI MRA; the legacy STL is an earlier, separate processing of that participant and is not CFD-ready. IXI describes its cohort as normal, healthy participants.

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H1 segmentation:` | candidate regenerated at threshold 0.25, 15/11; visual/clinical acceptance pending | `1_surface/H1_segmentation-mra_thr025_20261115.stl` and `_info.json` |
| surface-clean | `H1 surface-clean:` | candidate cleaned and topologically validated, 15/11 | `1_surface/H1_surface-remesh_thr025_20261115.stl` |
| surface-remesh | `H1 surface-remesh:` | **smooth tube rebuild 15/11** (calibre jumps removed, cylindrical openings); 3 inlets, 7 outlets | `1_surface/H1_surface-remesh_tube-rebuild_20261115.stl` + `H1_openings_tube-rebuild_20261115.json` |
| volume-mesh | `H1 volume-mesh:` | done 16/11 on the tube rebuild: 177,813 cells, min orthogonal quality 0.102, tetrahedra | `2_volume-mesh/H1_volume-mesh_fluent-meshing-3layers_tube-rebuild_20261115.msh.h5` |
| fluent-setup | `H1 fluent-setup:` | setup-only case saved 16/11 (not in git); no initialisation or iterations | `3_fluent-setup/NOTES.md` |
| results | `H1 results:` | todo | `4_results/` |

The 06/11 bundle is a superseded processing candidate from the same participant; its exact processing history is kept in the bundle README. The active MRA source and byte-for-byte provenance check are in `1_surface/NOTES.md`. A 0.25 segmentation threshold and 30 mm crop yielded a validated candidate with 3 inlets and 7 outlets. The crop differs from the usual 45 mm and must be disclosed in comparisons. The volume mesh passes the project cell-count, orthogonal-quality and skewness limits, and the steady Carreau case is configured. No simulation has been run. See each step's notes for settings and QC.

File names for accepted pipeline outputs are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).
