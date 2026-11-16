# H1

H1 is the healthy comparison slot. The owner confirms that the 06/11 STL labelled `CoW_patient_68years.stl` and the shared IXI subject `IXI072-HH-2324-MRA` are from the same participant. The active geometry was regenerated directly from the shared IXI MRA; the legacy STL is an earlier, separate processing of that participant and is not CFD-ready. IXI describes its cohort as normal, healthy participants.

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | `H1 segmentation:` | candidate regenerated at threshold 0.25, 15/11; visual/clinical acceptance pending | `1_surface/H1_segmentation-mra_thr025_20261115.stl` and `_info.json` |
| surface-clean | `H1 surface-clean:` | candidate cleaned and topologically validated, 15/11 | `1_surface/H1_surface-remesh_thr025_20261115.stl` |
| surface-remesh | `H1 surface-remesh:` | **smooth tube rebuild 15/11** (calibre jumps removed, cylindrical openings); 3 inlets, 7 outlets | `1_surface/H1_surface-remesh_tube-rebuild_20261115.stl` + `H1_openings_tube-rebuild_20261115.json` |
| volume-mesh | `H1 volume-mesh:` | done 16/11 on the tube rebuild: 177,813 cells, min orthogonal quality 0.102, tetrahedra | `2_volume-mesh/H1_volume-mesh_fluent-meshing-3layers_tube-rebuild_20261115.msh.h5` |
| fluent-setup | `H1 fluent-setup:` | run 16/11: converged in 95 iterations | `3_fluent-setup/H1_fluent-setup_summary_preliminary-round4_tube-rebuild_20261116.json` |
| results | `H1 results:` | done 16/11 (preliminary): angles, apex WSS, branch flows, wall fields | `4_results/` |

The 06/11 bundle is a superseded processing candidate from the same participant; its exact processing history is kept in the bundle README. The active MRA source and byte-for-byte provenance check are in `1_surface/NOTES.md`. A 0.25 segmentation threshold and 30 mm crop yielded a validated candidate with 3 inlets and 7 outlets. The crop differs from the usual 45 mm and must be disclosed in comparisons. The volume mesh passes the project cell-count, orthogonal-quality and skewness limits, and the steady Carreau case is configured. No simulation has been run. See each step's notes for settings and QC.

File names for accepted pipeline outputs are `<MODEL>_<step>_<variant>_<date>.<ext>`; the step in the name is the last step applied. Rules: [docs/09](../../docs/09-repo-workflow.md).

## Run (16/11/2026, preliminary)
- **Run (16/11/2026):** converged in 95 iterations, mass imbalance 3e-10 kg/s. Inflow split by area: BA 34 %, ICA_L 33 %, ICA_R 33 % (mean inlet velocity about 0.38 m/s: the inlets are small).
- **Wall:** WSS mean / maximum 6.93 / 61.0 Pa; mean static pressure 904 Pa. (H2: 4.29 / 40.7 Pa, 670 Pa.)
- **Outlet split ACA / MCA / PCA: 20.0 / 46.5 / 33.5 %.** Per outlet (%): ACA_1 12.5, ACA_2 7.5, MCA_L_1 13.2, MCA_L_2 6.6, MCA_R_1 26.7, PCA_L 18.1, PCA_R 15.4. ACA is below healthy (24-28 %), MCA close to healthy (about 50 %), PCA above (22-24 %); the 30 mm crop puts the outlets closer to the ring than the 45 mm recipe.
- **Open ring:** no left PCom in the MRA (docs/05), so the left PCA is fed by its P1 only.
- Files: `3_fluent-setup/H1_fluent-setup_summary_preliminary-round4_tube-rebuild_20261116.json` (+ transcript; case and data not in git, regenerate with `setup_steady_cow.py H1 <mesh> <openings> models/H1/3_fluent-setup --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_tube-rebuild_20261116`), `4_results/H1_results_bifurcation-angles_tube-rebuild_20261116.json`, `..._bifurcation-flow_preliminary-round4_tube-rebuild_20261116.json`, `..._wall-fields_preliminary-round4_tube-rebuild_20261116.npz`, `results/comparison/roi_metrics_H1_preliminary-round4_tube-rebuild_20261116.json`, `results/comparison/fig_centrelines_H1_tube-rebuild_20261116.png`.

| Bifurcation | Angle (deg) | Mean WSS (Pa) | p99 | WSS / parent | Gradient p99 (Pa/mm) | Static pressure at the apex (Pa) | Velocity in front of the apex (m/s) | Branch flow (check passes) |
|---|---|---|---|---|---|---|---|---|
| ICA end L | 104 | 9.73 | 24.7 | 1.03 | 20.6 | 548 | 0.39 | MCA 60 / A1 40 % |
| ICA end R | 116 | 7.30 | 19.5 | 0.77 | 13.6 | 574 | 0.25 | MCA 80 / A1 20 % |
| MCA split L | 114 | 11.14 | 25.3 | 1.15 | 15.6 | 433 | 0.52 | M2 67 / 33 % |
| basilar tip | 109 | 10.33 | 26.8 | 1.34 | 22.4 | 1288 | 0.56 | P1 L 53 / R 47 % |
