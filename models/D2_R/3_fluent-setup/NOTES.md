# D2_R Fluent rerun — 02/12/2026

## 02/12/2026 stricter quality follow-up

The 448,317-cell mesh passed the Fluent mesh check and converged in **97 iterations** with the same steady Carreau setup. The final continuity residual was 9.1139e-06 and the mass imbalance was 0.00002264%. [Run summary](D2_R_fluent-setup_summary_prism-repair_20261202.json)

## First quality rerun

Fluent 2026 R1 solved the [refined volume mesh](../2_volume-mesh/NOTES.md) directly. The round-4 parabolic inflow, steady Carreau model and 0 Pa outlets were used. The solver mesh check passed on 448,317 cells. It converged in **99 iterations**, with a final continuity residual of 9.2733 × 10⁻⁶ and mass imbalance of 0.00000741%. Area-weighted mean wall shear stress was 4.244 Pa and mean wall static pressure was 507.3 Pa. [Run summary](D2_R_fluent-setup_summary_mesh-quality_20261202.json)

## Round-4 reference — 01/11/2026

`tools/fluent-setup/setup_steady_cow.py D2_R models/D2_R/2_volume-mesh/D2_R_volume-mesh_fluent-meshing-3layers_20261101.msh.h5 models/D2_A/1_surface/D2_A_openings_aca2-open_20261101.json models/D2_R/3_fluent-setup --poly --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_20261101` (from the repo root): as round 3 (steady laminar, Carreau, 9.9 mL/s split by inlet area, 0 Pa outlets, coupled second order) but with a **parabolic inlet profile** (same mean velocity per inlet, `BC/profiles/D2_R_inlet-profile_parabolic_preliminary-round4_20261101.prof`).

Results (`D2_R_fluent-setup_summary_preliminary-round4_20261101.json`; figures `results/comparison/*_preliminary-round4_20261101.png`):
- 506,608 cells solved; converged at iteration 80 (residuals below 1e-5), inflow 0.010494 kg/s, mass imbalance below 5e-9 kg/s.
- Wall WSS mean / single-facet max **4.21 / 71.8 Pa** (round 3: 4.51 / 74.1); mean wall pressure 506 Pa.
- Outlet split: ACA 20.7 % (A2 9.8 + 11.0), MCA 52.1 %, PCA 27.2 %.
- Aneurysm region (6 mm sphere): 8.45 Pa mean, 26.6 Pa 99th percentile, 37.9 Pa max.

Status: **preliminary** (mesh quality below the 0.1 criterion except D1_R, below 500k cells as written (the counted number), no mesh-independence check, 0 Pa outlets). Case file git-ignored; rerun the command above (about 8 min) to regenerate it.

# D2_R fluent-setup — 01/11/2026 (round 3, superseded)

AN213 with the aneurysm removed (script fill). `tools/fluent-setup/setup_steady_cow.py D2_R ../2_volume-mesh/D2_R_volume-mesh_fluent-meshing_20261101.msh.h5 ... --poly --tag _fluent-meshing_20261101`: mesh read with its named zones, converted to polyhedra; steady laminar, coupled second order; Carreau blood (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, rho 1060); uniform inlet velocity **0.2548 m/s** (9.9 mL/s over the inlet area of the solved mesh); outlets 0 Pa gauge.

Results (`D2_R_fluent-setup_summary_preliminary-fluent-meshing_20261101.json`; figures in `results/comparison/`):
- Converged at iteration 99 (continuity 8.9764e-06, below 1e-5). Inflow 0.010494 kg/s, net imbalance -4.4e-09 kg/s.
- Wall-averaged WSS 4.51 Pa, single-facet maximum 74.1 Pa; wall pressure (gauge) mean 588 Pa, max 1187 Pa.
- Outlet split: ACA 14.9 %, MCA L 26.8 %, MCA R 30.4 %, PCA L 16.5 %, PCA R 11.4 %.
- Aneurysm region (6 mm sphere around the aneurysm centre): mean WSS 9.87 Pa, 99th percentile 34.3 Pa, max 52.9 Pa, wall area 167 mm2.

Status: **current run, not final.** Mesh quality below the project criterion, no mesh-independence check yet, whole-wall and sphere values only (per-bifurcation metrics not extracted). The `.cas.h5` (about 60 MB) is git-ignored: rerun the command above (about 5 min) to regenerate it. Round-2 summary (no prism layers) kept as `D2_R_fluent-setup_summary_poly_20261031.json` for comparison.
