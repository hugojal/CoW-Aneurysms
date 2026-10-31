# D2_R fluent-setup — 31/10/2026 (exploratory run)

**Status: exploratory, not an accepted step.** AN213 with the aneurysm removed (script fill). Same scripted set-up as D2_A (see `../../D2_A/3_fluent-setup/NOTES.md` for the full description): `tools/fluent-setup/setup_steady_cow.py`, Carreau blood, steady laminar, uniform inlet velocity **0.2502 m/s** (9.9 mL/s split by measured inlet area), 0 Pa outlets, coupled second-order solver, 2000 iterations. Openings from `../../D2_A/1_surface/D2_A_openings_20261020.json`; all 12 matched.

## Results (`D2_R_fluent-setup_summary_20261031.json`, made by `tools/fluent-setup/report_case.py`)
- Mesh: Gmsh BDF, 249,852 tetrahedra, no prism layers. Minimum orthogonal quality **9.26e-04** (criterion: above 0.1), maximum aspect ratio 125.
- Final continuity residual 3.19e-5 (target 1e-5 not reached); velocity residuals about 1e-7.
- Mass balance: inflow 0.010494 kg/s (= 9.9 mL/s x 1060), net imbalance 1.0e-08 kg/s.
- Outlet split (set by geometry, 0 Pa outlets): ACA 0.0 %, MCA_L 0.0 %, MCA_R 0.0 %, PCA_L 0.0 %, PCA_R 0.0 %.
- Wall shear stress: area average 4.01 Pa, maximum facet value 26.7 Pa. Wall pressure (gauge): average 532 Pa, maximum 1039 Pa.

## Why it is not accepted yet
Mesh quality far below the criteria, no prism layers (near-wall WSS under-resolved, maximum WSS mesh dependent), continuity above 1e-5, no mesh-independence check. Do not use these numbers in the A/R/H comparison. Re-mesh in Fluent Meshing (docs/07) and rerun the script. The `.cas.h5` is committed; the `.dat.h5` is git-ignored (rerun to regenerate).
