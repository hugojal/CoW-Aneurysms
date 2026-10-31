# D1_R fluent-setup — 31/10/2026 (exploratory run)

**Status: exploratory, not an accepted step.** AN208 with the aneurysm removed (script fill). Same scripted set-up as D2_A (see `../../D2_A/3_fluent-setup/NOTES.md` for the full description): `tools/fluent-setup/setup_steady_cow.py`, Carreau blood, steady laminar, uniform inlet velocity **0.2425 m/s** (9.9 mL/s split by measured inlet area), 0 Pa outlets, coupled second-order solver, 2000 iterations. Openings from `../../D1_A/1_surface/D1_A_openings_20261020.json`; all 12 matched.

## Results (`D1_R_fluent-setup_summary_20261031.json`, made by `tools/fluent-setup/report_case.py`)
- Mesh: Gmsh BDF, 267,182 (surface repaired first) tetrahedra, no prism layers. Minimum orthogonal quality **5.10e-04** (criterion: above 0.1), maximum aspect ratio 3303.
- Final continuity residual 3.38e-5 (target 1e-5 not reached); velocity residuals about 1e-7.
- Mass balance: inflow 0.010494 kg/s (= 9.9 mL/s x 1060), net imbalance -3.4e-08 kg/s.
- Outlet split (set by geometry, 0 Pa outlets): ACA 0.0 %, MCA_L 0.0 %, MCA_R 0.0 %, PCA_L 0.0 %, PCA_R 0.0 %.
- Wall shear stress: area average 4.82 Pa, maximum facet value 31.9 Pa. Wall pressure (gauge): average 816 Pa, maximum 1476 Pa.
- The volume mesh was made from `2_volume-mesh/D1_R_volume-mesh_gmsh-input-repaired_20261031.stl`: the surface had 4 self-intersecting faces that stopped Gmsh, so those faces plus two rings of neighbours were deleted and the hole closed (MeshLab), giving a watertight surface with the same volume to 0.1 % (see `2_volume-mesh/NOTES.md`).

## Why it is not accepted yet
Mesh quality far below the criteria, no prism layers (near-wall WSS under-resolved, maximum WSS mesh dependent), continuity above 1e-5, no mesh-independence check. Do not use these numbers in the A/R/H comparison. Re-mesh in Fluent Meshing (docs/07) and rerun the script. The `.cas.h5` is committed; the `.dat.h5` is git-ignored (rerun to regenerate).
