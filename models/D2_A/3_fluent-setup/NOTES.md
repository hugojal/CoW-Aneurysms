# D2_A Fluent rerun — 02/12/2026

## 02/12/2026 stricter quality follow-up

The 466,044-cell mesh passed the Fluent mesh check and converged in **99 iterations** with the same steady Carreau setup. The final continuity residual was 9.2573e-06 and the mass imbalance was 0.00000059%. [Run summary](D2_A_fluent-setup_summary_prism-repair_20261202.json)

## First quality rerun

Fluent 2026 R1 solved the [refined volume mesh](../2_volume-mesh/NOTES.md) directly. The round-4 parabolic inflow, steady Carreau model and 0 Pa outlets were used. The solver mesh check passed on 466,044 cells. It converged in **99 iterations**, with a final continuity residual of 9.9594 × 10⁻⁶ and mass imbalance of 0.00003177%. Area-weighted mean wall shear stress was 4.222 Pa and mean wall static pressure was 505.9 Pa. [Run summary](D2_A_fluent-setup_summary_mesh-quality_20261202.json)

## Round-4 reference — 01/11/2026

`tools/fluent-setup/setup_steady_cow.py D2_A models/D2_A/2_volume-mesh/D2_A_volume-mesh_fluent-meshing-3layers_20261101.msh.h5 models/D2_A/1_surface/D2_A_openings_aca2-open_20261101.json models/D2_A/3_fluent-setup --poly --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_20261101` (from the repo root): as round 3 (steady laminar, Carreau, 9.9 mL/s split by inlet area, 0 Pa outlets, coupled second order) but with a **parabolic inlet profile** (same mean velocity per inlet, `BC/profiles/D2_A_inlet-profile_parabolic_preliminary-round4_20261101.prof`).

Results (`D2_A_fluent-setup_summary_preliminary-round4_20261101.json`; figures `results/comparison/*_preliminary-round4_20261101.png`):
- 514,543 cells solved; converged at iteration 81 (residuals below 1e-5), inflow 0.010494 kg/s, mass imbalance below 5e-9 kg/s.
- Wall WSS mean / single-facet max **4.19 / 69.9 Pa** (round 3: 4.49 / 75.3); mean wall pressure 507 Pa.
- Outlet split: ACA 21.0 % (A2 9.9 + 11.1), MCA 51.7 %, PCA 27.3 %.
- Aneurysm region (6 mm sphere): 7.00 Pa mean, 25.1 Pa 99th percentile, 40.7 Pa max.

Status: **preliminary** (mesh quality below the 0.1 criterion except D1_R, below 500k cells as written (the counted number), no mesh-independence check, 0 Pa outlets). Case file git-ignored; rerun the command above (about 8 min) to regenerate it.

# D2_A fluent-setup — 01/11/2026 (round 3, superseded)

AN213 with its aneurysm (MCA bifurcation). `tools/fluent-setup/setup_steady_cow.py D2_A ../2_volume-mesh/D2_A_volume-mesh_fluent-meshing_20261101.msh.h5 ... --poly --tag _fluent-meshing_20261101`: mesh read with its named zones, converted to polyhedra; steady laminar, coupled second order; Carreau blood (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, rho 1060); uniform inlet velocity **0.2541 m/s** (9.9 mL/s over the inlet area of the solved mesh); outlets 0 Pa gauge.

Results (`D2_A_fluent-setup_summary_preliminary-fluent-meshing_20261101.json`; figures in `results/comparison/`):
- Converged at iteration 100 (continuity 9.6652e-06, below 1e-5). Inflow 0.010494 kg/s, net imbalance -3.4e-09 kg/s.
- Wall-averaged WSS 4.49 Pa, single-facet maximum 75.3 Pa; wall pressure (gauge) mean 585 Pa, max 1185 Pa.
- Outlet split: ACA 15.1 %, MCA L 26.9 %, MCA R 30.1 %, PCA L 16.5 %, PCA R 11.4 %.
- Aneurysm region (6 mm sphere around the aneurysm centre): mean WSS 8.19 Pa, 99th percentile 30.3 Pa, max 60.3 Pa, wall area 206 mm2.

Status: **current run, not final.** Mesh quality below the project criterion, no mesh-independence check yet, whole-wall and sphere values only (per-bifurcation metrics not extracted). The `.cas.h5` (about 60 MB) is git-ignored: rerun the command above (about 5 min) to regenerate it. Round-2 summary (no prism layers) kept as `D2_A_fluent-setup_summary_poly_20261031.json` for comparison.
