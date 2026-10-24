---
name: fluent-cow-setup
description: Fluent setup and checks for the steady, laminar, Carreau (non-Newtonian) Circle of Willis case, plus WSS/pressure/velocity extraction per bifurcation.
---

# fluent-cow-setup

Read `docs/03-parameters.md` first; values there override anything below.

1. Import mesh, **Scale mm → m**, run Mesh Check and note `Mesh Scale Info`.
2. Pressure-based, steady, laminar. Material: rho 1060 kg/m3; viscosity = non-Newtonian power law → Carreau: time constant 3.313 s, power-law index 0.3568, zero-shear 0.056 Pa·s, infinite-shear 0.0035 Pa·s (docs/03-parameters.md).
3. BCs: velocity or mass-flow inlets from 03; outlets per the choice in `docs/05-open-decisions.md`. Walls: no-slip, stationary.
4. Coupled scheme, second-order; initialise (confirm with the user before re-initialising or running).
5. Converged when residuals < 1e-5 and mass imbalance < 0.1 %.
6. Export per bifurcation: wall shear stress (area-average, max, area fraction < 0.4 Pa), static pressure, velocity at the apex, outlet flow split. Save to `models/<ID>/4_results/`.
7. Save the case as `models/<ID>/3_fluent-setup/<ID>_fluent-setup_YYYYMMDD.cas.h5` (large files to the team drive); never overwrite existing cases. Mesh recipe: `docs/07-meshing-and-fluent-brief.md`.
