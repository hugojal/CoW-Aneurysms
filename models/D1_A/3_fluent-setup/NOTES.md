# D1_A Fluent rerun — 02/12/2026

## 02/12/2026 stricter quality follow-up

The 468,372-cell mesh passed the Fluent mesh check and converged in **99 iterations** with the same steady Carreau setup. The final continuity residual was 9.1748e-06 and the mass imbalance was 0.00003411%. [Run summary](D1_A_fluent-setup_summary_prism-repair_20261202.json)

## First quality rerun

Fluent 2026 R1 solved the [refined volume mesh](../2_volume-mesh/NOTES.md) directly. The round-4 parabolic inflow, steady Carreau model and 0 Pa outlets were used. The solver mesh check passed on 468,372 cells. It converged in **97 iterations**, with a final continuity residual of 9.8282 × 10⁻⁶ and mass imbalance of 0.00002104%. Area-weighted mean wall shear stress was 5.334 Pa and mean wall static pressure was 912.2 Pa. [Run summary](D1_A_fluent-setup_summary_mesh-quality_20261202.json)

## Round-4 reference — 01/11/2026

`tools/fluent-setup/setup_steady_cow.py D1_A models/D1_A/2_volume-mesh/D1_A_volume-mesh_fluent-meshing-3layers_20261101.msh.h5 models/D1_A/1_surface/D1_A_openings_20261020.json models/D1_A/3_fluent-setup --poly --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_20261101` (from the repo root): as round 3 (steady laminar, Carreau, 9.9 mL/s split by inlet area, 0 Pa outlets, coupled second order) but with a **parabolic inlet profile** (same mean velocity per inlet, `BC/profiles/D1_A_inlet-profile_parabolic_preliminary-round4_20261101.prof`).

Results (`D1_A_fluent-setup_summary_preliminary-round4_20261101.json`; figures `results/comparison/*_preliminary-round4_20261101.png`):
- 496,347 cells solved; converged at iteration 85 (residuals below 1e-5), inflow 0.010494 kg/s, mass imbalance below 5e-9 kg/s.
- Wall WSS mean / single-facet max **5.31 / 78.7 Pa** (round 3: 5.59 / 85.5); mean wall pressure 917 Pa.
- Outlet split: ACA 25.3 %, MCA 62.7 %, PCA 12.1 %.
- Aneurysm region (6 mm sphere): 9.06 Pa mean, 28.3 Pa 99th percentile, 38.9 Pa max.

Status: **preliminary** (mesh quality below the 0.1 criterion except D1_R, below 500k cells as written (the counted number), no mesh-independence check, 0 Pa outlets). Case file git-ignored; rerun the command above (about 8 min) to regenerate it.

Profile check on the round-3 mesh (`D1_A_fluent-setup_summary_preliminary-parabolic_20261101.json`): only the inlet profile changed; wall-averaged WSS -2.2 %, outlet split unchanged (docs/10 I-10).

# D1_A fluent-setup — 01/11/2026 (round 3, superseded)

AN208 with its aneurysm (ICA terminus). `tools/fluent-setup/setup_steady_cow.py D1_A ../2_volume-mesh/D1_A_volume-mesh_fluent-meshing_20261101.msh.h5 ... --poly --tag _fluent-meshing_20261101`: mesh read with its named zones, converted to polyhedra; steady laminar, coupled second order; Carreau blood (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, rho 1060); uniform inlet velocity **0.2465 m/s** (9.9 mL/s over the inlet area of the solved mesh); outlets 0 Pa gauge.

Results (`D1_A_fluent-setup_summary_preliminary-fluent-meshing_20261101.json`; figures in `results/comparison/`):
- Converged at iteration 100 (continuity 9.1741e-06, below 1e-5). Inflow 0.010494 kg/s, net imbalance 1.0e-09 kg/s.
- Wall-averaged WSS 5.59 Pa, single-facet maximum 85.5 Pa; wall pressure (gauge) mean 945 Pa, max 1692 Pa.
- Outlet split: ACA 25.3 %, MCA L 34.7 %, MCA R 27.7 %, PCA L 6.1 %, PCA R 6.2 %.
- Aneurysm region (6 mm sphere around the aneurysm centre): mean WSS 9.48 Pa, 99th percentile 32.0 Pa, max 44.6 Pa, wall area 202 mm2.

Status: **current run, not final.** Mesh quality below the project criterion, no mesh-independence check yet, whole-wall and sphere values only (per-bifurcation metrics not extracted). The `.cas.h5` (about 60 MB) is git-ignored: rerun the command above (about 5 min) to regenerate it. Round-2 summary (no prism layers) kept as `D1_A_fluent-setup_summary_poly_20261031.json` for comparison.
