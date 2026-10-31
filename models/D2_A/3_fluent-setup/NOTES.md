# D2_A fluent-setup — 31/10/2026 (exploratory run)

**Status: exploratory, not an accepted step.** The solution ran and conserves mass, but the Gmsh volume mesh it uses fails the project quality criteria, so these numbers must not go into the comparison yet.

## How it was made
- Script: `tools/fluent-setup/setup_steady_cow.py` (PyFluent, Fluent 2026 R1 Student, 4 cores, headless).
- Mesh: `../2_volume-mesh/D2_A_volume-mesh_gmsh_candidate_20261031.bdf` (Nastran BDF, 65,702 nodes, 252,746 tetrahedra), imported as in the class protocol and scaled mm to m. The imported volume is 4.757 mL, equal to the surface model.
- Zones: exterior faces separated by angle (70 degrees); the 12 flat caps were matched to the centres in `../1_surface/D2_A_openings_20261020.json` (all within 0.12 mm and with the JSON areas); the other pieces were merged into `wall`. The cell zone was imported as solid and changed to fluid.
- Physics (docs/03): steady, laminar, pressure-based coupled solver, second-order, rigid no-slip wall; blood Carreau (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568, shape 2), rho 1060 kg/m3.
- Boundaries: uniform velocity normal to each inlet, **0.2497 m/s** (9.9 mL/s over a measured inlet area of 39.65 mm2; the JSON gives 39.78 mm2 and 0.249 m/s); outlets pressure outlets at 0 Pa gauge.
- 2,500 iterations (about 22 min). First attempt (1,500 iterations) was lost because the report code crashed before saving; the script now saves right after iterating.

## Results (values in `D2_A_fluent-setup_summary_20261031.json`)
- Residuals at the end: continuity 1.5e-5 (target 1e-5 **not reached**, still slowly falling), velocities about 8e-8.
- Mass balance: inlets 0.010494 kg/s (= 9.9 mL/s x 1060), net imbalance 2.5e-10 kg/s (about 0.0002 %).
- Outlet split (set by geometry alone, 0 Pa outlets): ACA 15.1 %, MCA left 26.6 % (3 outlets), MCA right 29.7 % (2 outlets), PCA left 16.8 % (2 outlets), PCA right 11.8 %.
- Wall shear stress: area average 4.0 Pa, maximum facet value 34.3 Pa. Wall pressure: average 530 Pa, maximum 1050 Pa (inlet ICA about 1020-1040 Pa, BA about 520 Pa). Pressures are gauge with 0 Pa outlets, so only relative values are meaningful.

## Why it is not accepted yet
- Mesh quality: minimum orthogonal quality **5.9e-5** (criterion: above 0.1; Fluent warns below 0.01) and maximum aspect ratio 132.
- No prism layers, so the near-wall WSS is under-resolved; the maximum WSS in particular is mesh dependent.
- Continuity residual above 1e-5.
- No mesh-independence check; flows split by geometry only.

## Next
Re-mesh D2_A in Fluent Meshing (5 prism layers, quality criteria of docs/07), rerun this script on the new mesh, compare with this run to see how much the WSS changes, then repeat for D1_A, D1_R and D2_R. The case file (`.cas.h5`, 5.6 MB) is committed; the data file (`.dat.h5`, 19 MB) is git-ignored and stays local (rerun the script to regenerate it).
