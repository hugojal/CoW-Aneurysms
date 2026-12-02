# D1_R results — 01/11/2026

`D1_R_results_wall-fields_preliminary-round4_20261101.npz`: current (round 4) wall geometry, WSS and pressure per face, read by `tools/postproc/plot_results.py` (tag `preliminary-round4_20261101`). The round-3 file below is kept for comparison.

`D1_R_results_bifurcation-flow_preliminary-round4_20261101.json`: velocity, static and total pressure in front of each apex and the parent and daughter flows, from `tools/fluent-setup/sample_bifurcations.py` (check `flow_check_ok` before using a split). ROI metrics for all models: `results/comparison/roi_metrics_preliminary-round4_20261101.json`; answers in docs/12.

`D1_R_results_bifurcation-angles_20261101.json`: centrelines-based angles, diameters and WSS within 4 mm of the five main bifurcations (`tools/postproc/bifurcation_angles.py`, `bifurcation_wss.py`).

`D1_R_results_wall-fields_preliminary-fluent-meshing_20261101.npz`: wall vertices (m), faces, WSS and static pressure per face from the round-3 run, written by `tools/postproc/export_wall_fields.py`; read by `tools/postproc/plot_results.py`, which makes the figures in `results/comparison/`. Per-bifurcation metrics (apex, daughters, WSS gradient, relative WSS) are still to be extracted.
## 02/12/2026 prism-transition comparison

The before-and-after WSS fields were exported from the two 02/12/2026 Fluent solutions. Fixed-region mean and 99th-percentile WSS, quality distributions and the baseline flagged-cell map are documented in the [D1_R sensitivity record](../../../docs/16-d1-r-mesh-quality-sensitivity-20261202.md).
