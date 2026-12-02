# D2_A results — 01/11/2026

## 02/12/2026 local WSS sensitivity

The follow-up compares fixed wall regions on the two 02/12/2026 meshes. [Regional WSS results and quality maps](../../../docs/17-mesh-quality-sensitivity-all-models-20261202.md)

`D2_A_results_wall-fields_preliminary-round4_20261101.npz`: current (round 4) wall geometry, WSS and pressure per face, read by `tools/postproc/plot_results.py` (tag `preliminary-round4_20261101`). The round-3 file below is kept for comparison.

`D2_A_results_bifurcation-flow_preliminary-round4_20261101.json`: velocity, static and total pressure in front of each apex and the parent and daughter flows, from `tools/fluent-setup/sample_bifurcations.py` (check `flow_check_ok` before using a split). ROI metrics for all models: `results/comparison/roi_metrics_preliminary-round4_20261101.json`; answers in docs/12.

`D2_A_results_bifurcation-angles_20261101.json`: centrelines-based angles, diameters and WSS within 4 mm of the five main bifurcations (`tools/postproc/bifurcation_angles.py`, `bifurcation_wss.py`).

`D2_A_results_wall-fields_preliminary-fluent-meshing_20261101.npz`: wall vertices (m), faces, WSS and static pressure per face from the round-3 run, written by `tools/postproc/export_wall_fields.py`; read by `tools/postproc/plot_results.py`, which makes the figures in `results/comparison/`. Per-bifurcation metrics (apex, daughters, WSS gradient, relative WSS) are still to be extracted.
