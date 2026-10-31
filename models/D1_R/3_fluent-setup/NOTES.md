# D1_R fluent-setup — 31/10/2026 (candidate run, polyhedral mesh)

AN208 with the aneurysm removed (script fill). Same scripted set-up as for all models: `tools/fluent-setup/setup_steady_cow.py --poly` (PyFluent, Fluent 2026 R1 Student, 4 cores): BDF imported and scaled to m, exterior faces separated by angle (70 degrees) and the 12 openings matched to `../../D1_A/1_surface/D1_A_openings_20261020.json`, tetrahedra converted to polyhedra, cell zone solid to fluid; steady laminar, coupled second-order, rigid no-slip wall; blood Carreau (mu0 0.056, mu_inf 0.0035 Pa s, lambda 3.313 s, n 0.3568), rho 1060; uniform inlet velocity normal to each inlet, **0.2444 m/s** (9.9 mL/s over the inlet area measured on the solved mesh); outlets 0 Pa gauge.

## Results (`D1_R_fluent-setup_summary_poly_20261031.json`, from `tools/fluent-setup/report_case.py`)
- Converged: continuity below 1e-5 at iteration 86 (velocities about 4e-8); the run stops there.
- Mass balance: inflow 0.010494 kg/s (= 9.9 mL/s x 1060), net imbalance 5.3e-09 kg/s.
- Outlet split (set by geometry, 0 Pa outlets): ACA 26.2 %, MCA_L 33.8 %, MCA_R 28.2 %, PCA_L 5.9 %, PCA_R 5.9 %.
- Wall shear stress: area average 6.52 Pa, maximum facet value 44.6 Pa. Wall pressure (gauge): average 1045 Pa, maximum 1850 Pa.
- Mesh quality: minimum orthogonal quality 0.113, maximum aspect ratio 42.

## Limits
No prism layers, so near-wall WSS (especially the maximum) depends on the mesh; maximum skewness not read; no mesh-independence check; uniform inlet profile; 0 Pa outlets fix the flow split by geometry. Use for a first comparison only, as a candidate. The `.cas.h5` is committed; the `.dat.h5` is git-ignored (rerun the script to regenerate it).
