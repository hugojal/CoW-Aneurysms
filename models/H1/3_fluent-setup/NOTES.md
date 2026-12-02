# H1 Fluent rerun — 02/12/2026

## 02/12/2026 stricter quality follow-up

The 485,142-cell mesh passed the Fluent mesh check and converged in **326 iterations** with the same steady Carreau setup. The final continuity residual was 9.6958e-06 and the mass imbalance was 0.00001081%. [Run summary](H1_fluent-setup_summary_prism-repair_20261202.json)

## First quality rerun

Fluent 2026 R1 solved the [refined volume mesh](../2_volume-mesh/NOTES.md) directly as a prism/tetrahedral mesh. The round-4 parabolic inflow, steady Carreau model and 0 Pa outlets were used. The solver mesh check passed on 485,142 cells. It converged in **327 iterations**, with a final continuity residual of 9.9684 × 10⁻⁶ and mass imbalance of 0.00000530%. Area-weighted mean wall shear stress was 7.418 Pa and mean wall static pressure was 1057.1 Pa. [Run summary](H1_fluent-setup_summary_mesh-quality_20261202.json)

## H1 round-4 run — 16/11/2026

The mesh with the right MCA split converged in 165 iterations (`H1_fluent-setup_steady-carreau_preliminary-round4_tube-rebuild_mca-split_20261116.cas.h5`). [Run summary](H1_fluent-setup_summary_preliminary-round4_tube-rebuild_mca-split_20261116.json)

# H1 Fluent setup (older) — current: `H1_fluent-setup_steady-carreau_tube-rebuild_20261115.cas.h5` (setup only, not solved)

16/11/2026: `tools/fluent-setup/setup_steady_cow.py H1 ../2_volume-mesh/H1_volume-mesh_fluent-meshing-3layers_tube-rebuild_20261115.msh.h5 ../1_surface/H1_openings_tube-rebuild_20261115.json . --setup-only --profile parabolic --profile-dir BC/profiles --tag _tube-rebuild_20261115`.
- Same round-4 settings as the other models: steady, laminar, Carreau blood, 9.9 mL/s total split by inlet area with parabolic profiles (`BC/profiles/H1_inlet-profile_parabolic_tube-rebuild_20261115.prof`), 7 outlets at 0 Pa.
- Inlet areas 8.90 + 8.60 + 8.48 = 25.98 mm², so the mean inlet velocity is about 0.38 m/s (D1/D2 about 0.24 m/s): H1's inlets, cut at 30 mm from the ring, are small.
- Mesh read in the solver: 177,813 cells, 10 boundary zones, minimum orthogonal quality 0.102.
- Run on 16/11/2026 (docs/10 I-20): the same case was initialised and solved (`..._preliminary-round4_tube-rebuild_20261116`). Below, the setup-only state of 15/11.
- **No initialisation or iterations** in the setup-only case. The case file is not in git (`.gitignore`); regenerate it with the command above. Transcript: `H1_fluent-setup_transcript_tube-rebuild_20261115.txt`.

The 15/11 case made from the thr025 mesh is in `archive/superseded/H1/3_fluent-setup/`.

