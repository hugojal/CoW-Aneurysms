# H1 Fluent setup — run 16/11/2026 on the mesh with the right MCA split: converged in 165 iterations (`H1_fluent-setup_steady-carreau_preliminary-round4_tube-rebuild_mca-split_20261116.cas.h5`, not in git; summary and transcript are). Results: `../README.md`. Older text follows (setup-only case without the right split).

# H1 Fluent setup (older) — current: `H1_fluent-setup_steady-carreau_tube-rebuild_20261115.cas.h5` (setup only, not solved)

16/11/2026: `tools/fluent-setup/setup_steady_cow.py H1 ../2_volume-mesh/H1_volume-mesh_fluent-meshing-3layers_tube-rebuild_20261115.msh.h5 ../1_surface/H1_openings_tube-rebuild_20261115.json . --setup-only --profile parabolic --profile-dir BC/profiles --tag _tube-rebuild_20261115`.
- Same round-4 settings as the other models: steady, laminar, Carreau blood, 9.9 mL/s total split by inlet area with parabolic profiles (`BC/profiles/H1_inlet-profile_parabolic_tube-rebuild_20261115.prof`), 7 outlets at 0 Pa.
- Inlet areas 8.90 + 8.60 + 8.48 = 25.98 mm², so the mean inlet velocity is about 0.38 m/s (D1/D2 about 0.24 m/s): H1's inlets, cut at 30 mm from the ring, are small.
- Mesh read in the solver: 177,813 cells, 10 boundary zones, minimum orthogonal quality 0.102.
- Run on 16/11/2026 (docs/10 I-20): the same case was initialised and solved (`..._preliminary-round4_tube-rebuild_20261116`). Below, the setup-only state of 15/11.
- **No initialisation or iterations** in the setup-only case. The case file is not in git (`.gitignore`); regenerate it with the command above. Transcript: `H1_fluent-setup_transcript_tube-rebuild_20261115.txt`.

The 15/11 case made from the thr025 mesh is in `archive/superseded/H1/3_fluent-setup/`.
