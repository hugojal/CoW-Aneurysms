# H2 Fluent rerun — 02/12/2026

## 02/12/2026 stricter quality follow-up

The 479,885-cell mesh passed the Fluent mesh check and converged in **134 iterations** with the same steady Carreau setup. The final continuity residual was 9.7705e-06 and the mass imbalance was 0.00005235%. [Run summary](H2_fluent-setup_summary_prism-repair_20261202.json)

## First quality rerun

Fluent 2026 R1 solved the [refined volume mesh](../2_volume-mesh/NOTES.md) directly as a prism/tetrahedral mesh. The round-4 parabolic inflow, steady Carreau model and 0 Pa outlets were used. The solver mesh check passed on 479,885 cells. It converged in **132 iterations**, with a final continuity residual of 9.9583 × 10⁻⁶ and mass imbalance of 0.00002194%. Area-weighted mean wall shear stress was 4.474 Pa and mean wall static pressure was 738.0 Pa. [Run summary](H2_fluent-setup_summary_mesh-quality_20261202.json)
