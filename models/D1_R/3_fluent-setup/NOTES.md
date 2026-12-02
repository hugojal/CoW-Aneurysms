# D1_R Fluent rerun — 02/12/2026

## Prism-transition comparison

The [442,503-cell mesh](../2_volume-mesh/NOTES.md) was solved in Fluent 2026 R1 using the same steady Carreau model, parabolic 9.9 mL/s inflow and 0 Pa outlets as the 416,838-cell reference. It passed the solver mesh check and converged in **103 iterations**. Final continuity was 9.3654 × 10⁻⁶ and mass imbalance was 0.00001104%. Inlet and outlet names matched the reference, with a maximum absolute cap-area change of 0.395%. [Run summary](D1_R_fluent-setup_summary_prism-repair_20261202.json)

## 416,838-cell reference

Fluent 2026 R1 solved the [refined volume mesh](../2_volume-mesh/NOTES.md) directly as a prism/tetrahedral mesh. The round-4 parabolic inflow, steady Carreau model and 0 Pa outlets were used. The solver mesh check passed on 416,838 cells. It converged in **97 iterations**, with a final continuity residual of 9.2108 × 10⁻⁶ and mass imbalance of 0.00002120%. Area-weighted mean wall shear stress was 5.325 Pa and mean wall static pressure was 909.0 Pa. [Run summary](D1_R_fluent-setup_summary_mesh-quality_20261202.json)

## Round-4 reference — 01/11/2026

`tools/fluent-setup/setup_steady_cow.py D1_R models/D1_R/2_volume-mesh/D1_R_volume-mesh_fluent-meshing-3layers_20261101.msh.h5 models/D1_A/1_surface/D1_A_openings_20261020.json models/D1_R/3_fluent-setup --poly --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_20261101` (from the repo root): as round 3 (steady laminar, Carreau, 9.9 mL/s split by inlet area, 0 Pa outlets, coupled second order) but with a **parabolic inlet profile** (same mean velocity per inlet, `BC/profiles/D1_R_inlet-profile_parabolic_preliminary-round4_20261101.prof`).

Results (`D1_R_fluent-setup_summary_preliminary-round4_20261101.json`; figures `results/comparison/*_preliminary-round4_20261101.png`):
- 495,030 cells solved; converged at iteration 84 (residuals below 1e-5), inflow 0.010494 kg/s, mass imbalance below 5e-9 kg/s.
- Wall WSS mean / single-facet max **5.33 / 79.1 Pa** (round 3: 5.62 / 87.9); mean wall pressure 914 Pa.
- Outlet split: ACA 25.3 %, MCA 62.7 %, PCA 12.0 %.
- Aneurysm region (6 mm sphere): 10.42 Pa mean, 31.8 Pa 99th percentile, 39.4 Pa max.

Status: **preliminary** (mesh quality below the 0.1 criterion except D1_R, below 500k cells as written (the counted number), no mesh-independence check, 0 Pa outlets). Case file git-ignored; rerun the command above (about 8 min) to regenerate it.

Profile check on the round-3 mesh (`D1_R_fluent-setup_summary_preliminary-parabolic_20261101.json`): only the inlet profile changed; wall-averaged WSS -2.2 %, outlet split unchanged (docs/10 I-10).

# D1_R fluent-setup — 01/11/2026 (round 3, superseded)

AN208 with the aneurysm removed (script fill). `tools/fluent-setup/setup_steady_cow.py D1_R ../2_volume-mesh/D1_R_volume-mesh_fluent-meshing_20261101.msh.h5 ... --poly --tag _fluent-meshing_20261101`: mesh read with its named zones, converted to polyhedra; steady laminar, coupled second order; Carreau blood (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, rho 1060); uniform inlet velocity **0.2465 m/s** (9.9 mL/s over the inlet area of the solved mesh); outlets 0 Pa gauge.

Results (`D1_R_fluent-setup_summary_preliminary-fluent-meshing_20261101.json`; figures in `results/comparison/`):
- Converged at iteration 99 (continuity 9.2888e-06, below 1e-5). Inflow 0.010494 kg/s, net imbalance 1.1e-09 kg/s.
- Wall-averaged WSS 5.62 Pa, single-facet maximum 87.9 Pa; wall pressure (gauge) mean 943 Pa, max 1690 Pa.
- Outlet split: ACA 25.3 %, MCA L 34.7 %, MCA R 27.7 %, PCA L 6.0 %, PCA R 6.3 %.
- Aneurysm region (6 mm sphere around the aneurysm centre): mean WSS 10.76 Pa, 99th percentile 33.3 Pa, max 46.2 Pa, wall area 173 mm2.

Status: **current run, not final.** Mesh quality below the project criterion, no mesh-independence check yet, whole-wall and sphere values only (per-bifurcation metrics not extracted). The `.cas.h5` (about 60 MB) is git-ignored: rerun the command above (about 5 min) to regenerate it. Round-2 summary (no prism layers) kept as `D1_R_fluent-setup_summary_poly_20261031.json` for comparison.
