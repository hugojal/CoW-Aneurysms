# D2_R fluent-setup — 01/11/2026 (round 3, current run)

AN213 with the aneurysm removed (script fill). `tools/fluent-setup/setup_steady_cow.py D2_R ../2_volume-mesh/D2_R_volume-mesh_fluent-meshing_20261101.msh.h5 ... --poly --tag _fluent-meshing_20261101`: mesh read with its named zones, converted to polyhedra; steady laminar, coupled second order; Carreau blood (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, rho 1060); uniform inlet velocity **0.2548 m/s** (9.9 mL/s over the inlet area of the solved mesh); outlets 0 Pa gauge.

Results (`D2_R_fluent-setup_summary_preliminary-fluent-meshing_20261101.json`; figures in `results/comparison/`):
- Converged at iteration 99 (continuity 8.9764e-06, below 1e-5). Inflow 0.010494 kg/s, net imbalance -4.4e-09 kg/s.
- Wall-averaged WSS 4.51 Pa, single-facet maximum 74.1 Pa; wall pressure (gauge) mean 588 Pa, max 1187 Pa.
- Outlet split: ACA 14.9 %, MCA L 26.8 %, MCA R 30.4 %, PCA L 16.5 %, PCA R 11.4 %.
- Aneurysm region (6 mm sphere around the aneurysm centre): mean WSS 9.87 Pa, 99th percentile 34.3 Pa, max 52.9 Pa, wall area 167 mm2.

Status: **current run, not final.** Mesh quality below the project criterion, no mesh-independence check yet, whole-wall and sphere values only (per-bifurcation metrics not extracted). The `.cas.h5` (about 60 MB) is git-ignored: rerun the command above (about 5 min) to regenerate it. Round-2 summary (no prism layers) kept as `D2_R_fluent-setup_summary_poly_20261031.json` for comparison.
