# D1_R fluent-setup — 01/11/2026 (round 3, current run)

AN208 with the aneurysm removed (script fill). `tools/fluent-setup/setup_steady_cow.py D1_R ../2_volume-mesh/D1_R_volume-mesh_fluent-meshing_20261101.msh.h5 ... --poly --tag _fluent-meshing_20261101`: mesh read with its named zones, converted to polyhedra; steady laminar, coupled second order; Carreau blood (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, rho 1060); uniform inlet velocity **0.2465 m/s** (9.9 mL/s over the inlet area of the solved mesh); outlets 0 Pa gauge.

Results (`D1_R_fluent-setup_summary_preliminary-fluent-meshing_20261101.json`; figures in `results/comparison/`):
- Converged at iteration 99 (continuity 9.2888e-06, below 1e-5). Inflow 0.010494 kg/s, net imbalance 1.1e-09 kg/s.
- Wall-averaged WSS 5.62 Pa, single-facet maximum 87.9 Pa; wall pressure (gauge) mean 943 Pa, max 1690 Pa.
- Outlet split: ACA 25.3 %, MCA L 34.7 %, MCA R 27.7 %, PCA L 6.0 %, PCA R 6.3 %.
- Aneurysm region (6 mm sphere around the aneurysm centre): mean WSS 10.76 Pa, 99th percentile 33.3 Pa, max 46.2 Pa, wall area 173 mm2.

Status: **current run, not final.** Mesh quality below the project criterion, no mesh-independence check yet, whole-wall and sphere values only (per-bifurcation metrics not extracted). The `.cas.h5` (about 60 MB) is git-ignored: rerun the command above (about 5 min) to regenerate it. Round-2 summary (no prism layers) kept as `D1_R_fluent-setup_summary_poly_20261031.json` for comparison.
