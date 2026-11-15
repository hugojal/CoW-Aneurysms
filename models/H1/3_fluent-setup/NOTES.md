# H1 Fluent setup — 15/11/2026

Fluent 2026 R1, PyFluent 0.43.0. Read the selected 375,262-cell Fluent mesh directly (already in metres), checked the mesh, applied the steady laminar Carreau model, and saved `H1_fluent-setup_steady-carreau_20261115.cas.h5`. The setup script's `--setup-only` mode stops before hybrid initialization and solver iterations.

Mesh check from the Fluent 26.1 solver transcript: 375,262 cells, 12 face zones, one cell zone; `mesh.check()` completed; minimum orthogonal quality 0.112684; maximum aspect ratio 59.3389; volume 3.318 mL. Fluent's standard solver `mesh.quality()` output reports orthogonal quality and aspect ratio, not maximum cell skewness. The surface mesh's maximum skewness was 0.785435 in Fluent Meshing. The volume-cell skewness acceptance check therefore remains open.

Setup: blood density 1060 kg/m³; Carreau `mu0=0.056 Pa·s`, `mu_inf=0.0035 Pa·s`, `lambda=3.313 s`, `n=0.3568`, `a=2`; steady, pressure-based, laminar solver, coupled pressure-velocity, Green-Gauss node gradients and second-order pressure/momentum. Three velocity inlets use parabolic profiles with 9.9 mL/s total flow; the combined inlet area is 26.070 mm² and mean velocity 0.3797 m/s. Seven outlets are pressure outlets at 0 Pa gauge. Profile data: `../../../BC/profiles/H1_inlet-profile_parabolic_20261115.prof`.

No initialization, solver iterations, case-data file, or simulation results were produced. To run, open the saved case in Fluent after closing the remaining mesh-skewness review item.
