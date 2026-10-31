# D2_A fluent-setup — 31/10/2026 (candidate run, polyhedral mesh)

AN213 with its aneurysm. Same scripted set-up as for all models: `tools/fluent-setup/setup_steady_cow.py --poly` (PyFluent, Fluent 2026 R1 Student, 4 cores): BDF imported and scaled to m, exterior faces separated by angle (70 degrees) and the 12 openings matched to `../../D2_A/1_surface/D2_A_openings_20261020.json`, tetrahedra converted to polyhedra, cell zone solid to fluid; steady laminar, coupled second-order, rigid no-slip wall; blood Carreau (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568), rho 1060; uniform inlet velocity normal to each inlet, **0.2520 m/s** (9.9 mL/s over the inlet area measured on the solved mesh); outlets 0 Pa gauge.

## Results (`D2_A_fluent-setup_summary_poly_20261031.json`, from `tools/fluent-setup/report_case.py`)
- Converged: continuity below 1e-5 at iteration 77 (velocities about 4e-8); the run stops there.
- Mass balance: inflow 0.010494 kg/s (= 9.9 mL/s x 1060), net imbalance 2.5e-08 kg/s.
- Outlet split (set by geometry, 0 Pa outlets): ACA 14.8 %, MCA_L 26.3 %, MCA_R 31.2 %, PCA_L 16.2 %, PCA_R 11.6 %.
- Wall shear stress: area average 5.19 Pa, maximum facet value 53.6 Pa. Wall pressure (gauge): average 659 Pa, maximum 1261 Pa.
- Mesh quality: minimum orthogonal quality 0.151, maximum aspect ratio 28.

## Limits
No prism layers, so near-wall WSS (especially the maximum) depends on the mesh; maximum skewness not read; no mesh-independence check; uniform inlet profile; 0 Pa outlets fix the flow split by geometry. Use for a first comparison only, as a candidate. The `.cas.h5` is committed; the `.dat.h5` is git-ignored (rerun the script to regenerate it).
