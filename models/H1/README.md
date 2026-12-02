# H1

**02/12/2026 stricter quality follow-up.** The 485,142-cell mesh reached minimum orthogonal quality 0.160436 and maximum volume-cell skewness 0.839564. [Meshing settings](2_volume-mesh/NOTES.md) · [Converged Fluent run](3_fluent-setup/H1_fluent-setup_summary_prism-repair_20261202.json)

**02/12/2026 mesh quality rerun.** The refined model has 485,142 volume cells, minimum orthogonal quality 0.128533 and maximum volume-cell skewness 0.871467. Fluent converged in 327 iterations. [Meshing settings and artifact](2_volume-mesh/NOTES.md) · [Run summary](3_fluent-setup/H1_fluent-setup_summary_mesh-quality_20261202.json)

H1 is the healthy comparison slot. The owner confirms that the 06/11 STL labelled `CoW_patient_68years.stl` and the shared IXI subject `IXI072-HH-2324-MRA` are from the same participant. The active geometry was regenerated directly from the shared IXI MRA; the legacy STL is an earlier, separate processing of that participant and is not CFD-ready. IXI describes its cohort as normal, healthy participants.

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H1 segmentation:` | candidate regenerated at threshold 0.25, 15/11; visual/clinical acceptance pending | `1_surface/H1_segmentation-mra_thr025_20261115.stl` and `_info.json` |
| surface-clean | `H1 surface-clean:` | candidate cleaned and topologically validated, 15/11 | `1_surface/H1_surface-remesh_thr025_20261115.stl` |
| surface-remesh | `H1 surface-remesh:` | **16/11: smooth tube rebuild with the right MCA split restored** (3 inlets, 8 outlets) | `1_surface/H1_surface-remesh_tube-rebuild_mca-split_20261116.stl` + `H1_openings_tube-rebuild_mca-split_20261116.json` |
| volume-mesh | `H1 volume-mesh:` | done 16/11: 247,266 cells, min orthogonal quality 0.110, tetrahedra (3 layers, min size 0.3 mm) | `2_volume-mesh/H1_volume-mesh_fluent-meshing-3layers_tube-rebuild_mca-split_20261116.msh.h5` |
| fluent-setup | `H1 fluent-setup:` | run 16/11: converged in 165 iterations | `3_fluent-setup/H1_fluent-setup_summary_preliminary-round4_tube-rebuild_mca-split_20261116.json` |
| results | `H1 results:` | done 16/11 (preliminary): angles, apex WSS, branch flows, wall fields | `4_results/` |

The 06/11 bundle is a superseded processing candidate from the same participant; its exact processing history is kept in the bundle README. The active MRA source and byte-for-byte provenance check are in `1_surface/NOTES.md`. A 0.25 segmentation threshold and 30 mm crop yielded a validated candidate with 3 inlets and 7 outlets. The crop differs from the usual 45 mm and must be disclosed in comparisons. The volume mesh passes the project cell-count, orthogonal-quality and skewness limits, and the steady Carreau case is configured. No simulation has been run. See each step's notes for settings and QC.

File names for accepted pipeline outputs are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).

## Run (16/11/2026, preliminary; right MCA split restored)
- **Surface:** the right MCA's two M2 branches were fainter than the 0.25 threshold and were dropped with the disconnected pieces of the segmentation. `segment_mra.py --thr 0.25 --low 0.20 --low-box 28 60 18 75 -14 40` adds them (a local low threshold inside a box around the right MCA; `1_surface/H1_segmentation-mra_thr025-low020-mca_20261116.stl`). The old straight extension was removed and both branches restored with `restore_branch.py` (MCA_R_1 D 1.85 mm, MCA_R_2 D 0.98 mm), then `smooth_rebuild.py` as before. 3 inlets, 8 outlets.
- **Run:** 247,266 cells, minimum orthogonal quality 0.110; converged in 165 iterations, mass imbalance 5e-10 kg/s. Inflow by area: BA 34 %, ICA_L 33 %, ICA_R 33 %.
- **Wall:** WSS mean / maximum 7.33 / 68.3 Pa; mean static pressure 1,054 Pa.
- **Outlet split ACA / MCA / PCA: 23.1 / 40.6 / 36.3 %.** Per outlet (%): ACA_1 14.4, ACA_2 8.8, MCA_L_1 14.0, MCA_L_2 6.9, MCA_R_1 16.4, MCA_R_2 3.3, PCA_L 19.2, PCA_R 17.1. The thin MCA_R_2 takes 3.3 % (16.5 % of the right MCA flow); with 0 Pa outlets the flow follows the outlet size.
- Files: `3_fluent-setup/H1_fluent-setup_summary_preliminary-round4_tube-rebuild_mca-split_20261116.json`, `4_results/H1_results_*_mca-split_20261116*`, `results/comparison/roi_metrics_H1_preliminary-round4_tube-rebuild_mca-split_20261116.json`. Case and data are not in git.

| Bifurcation | Angle (deg) | Mean WSS (Pa) | p99 | WSS / parent | Gradient p99 (Pa/mm) | Static pressure at the apex (Pa) | Branch flow (check) |
|---|---|---|---|---|---|---|---|
| ICA end L | 109 | 9.78 | 25.1 | 0.97 | 29.3 | 651 | MCA 62 / A1 38 % (**fails**) |
| ICA end R | 122 | 7.46 | 22.7 | 0.85 | 20.5 | 1000 | MCA 65 / A1 35 % (passes) |
| MCA split L | 114 | 12.00 | 27.8 | 1.17 | 26.6 | 575 | M2 67 / 33 % (passes) |
| **MCA split R** | 142 | 15.76 | 42.0 | 1.10 | 43.4 | 641 | M2 83.5 / 16.5 % (passes) |
| basilar tip | 109 | 10.07 | 26.2 | 1.31 | 34.9 | 1441 | P1 L 56 / R 44 % (passes) |

Earlier runs (without the right MCA split) are in `archive/superseded/H1/`.
