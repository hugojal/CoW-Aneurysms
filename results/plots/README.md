# Circle of Willis simulation plots

These 16 figures accompany the [final report and annex](../../report/CoW_Final_Report_20261206.pdf). They use the six final steady Fluent solutions and their corresponding model geometries.

- **Geometry** — [Prepared patient surfaces and boundary markers](geometry/processed_surfaces_enlarged.png), [aneurysm necks before and after virtual removal](geometry/removal_geometry_enlarged.png)
- **Boundary conditions** — [Patient inlet profiles](boundary-conditions/inlet_profile.pdf), [reference inlet profiles](boundary-conditions/inlet_profile_healthy.pdf)
- **Convergence** — [Scaled residuals for all six models](solver-and-mesh/solver_residuals.pdf)
- **Streamlines** — [Whole-model velocity](streamlines/overview.png), [paths seeded near the five bifurcations](streamlines/regional_paths.png), [aneurysm-region close-ups](streamlines/sac_velocity.png)
- **Flow distribution** — [Paths reaching the sacs](flow-distribution/sac_trajectories.pdf), [outlet shares by arterial territory](flow-distribution/outlet_shares.pdf)
- **Wall shear stress** — [Three-dimensional wall maps](wall-shear-stress/whole_wss.png), [flat maps](wall-shear-stress/flat_wss.pdf), [regional means](wall-shear-stress/regional_wss.pdf), [neck-region WSS and velocity](wall-shear-and-velocity/site_fields.png)
- **Pressure** — [Wall static gauge pressure near the necks](pressure/neck_pressure.pdf)
- **Lumen volume** — [Computational lumen volumes](lumen-volume/lumen_volumes.pdf)

[sources.json](sources.json) records the source path for each figure. Build or check the gallery from the repository root.

```text
python tools/postproc/build_plot_gallery.py
python tools/postproc/build_plot_gallery.py --check
```
