# D2_A fluent-setup — 01/11/2026 (round 3, current run)

AN213 with its aneurysm (MCA bifurcation). `tools/fluent-setup/setup_steady_cow.py D2_A ../2_volume-mesh/D2_A_volume-mesh_fluent-meshing_20261101.msh.h5 ... --poly --tag _fluent-meshing_20261101`: mesh read with its named zones, converted to polyhedra; steady laminar, coupled second order; Carreau blood (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, rho 1060); uniform inlet velocity **0.2541 m/s** (9.9 mL/s over the inlet area of the solved mesh); outlets 0 Pa gauge.

Results (`D2_A_fluent-setup_summary_preliminary-fluent-meshing_20261101.json`; figures in `results/comparison/`):
- Converged at iteration 100 (continuity 9.6652e-06, below 1e-5). Inflow 0.010494 kg/s, net imbalance -3.4e-09 kg/s.
- Wall-averaged WSS 4.49 Pa, single-facet maximum 75.3 Pa; wall pressure (gauge) mean 585 Pa, max 1185 Pa.
- Outlet split: ACA 15.1 %, MCA L 26.9 %, MCA R 30.1 %, PCA L 16.5 %, PCA R 11.4 %.
- Aneurysm region (6 mm sphere around the aneurysm centre): mean WSS 8.19 Pa, 99th percentile 30.3 Pa, max 60.3 Pa, wall area 206 mm2.

Status: **current run, not final.** Mesh quality below the project criterion, no mesh-independence check yet, whole-wall and sphere values only (per-bifurcation metrics not extracted). The `.cas.h5` (about 60 MB) is git-ignored: rerun the command above (about 5 min) to regenerate it. Round-2 summary (no prism layers) kept as `D2_A_fluent-setup_summary_poly_20261031.json` for comparison.
