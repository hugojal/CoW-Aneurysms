# Simulation plot gallery

Browse the plots by topic. The `latest/` folders link the December 2 report figures to the six final `prism-repair_20261202` Fluent runs and their prepared geometries. The `earlier/` folders retain plots from earlier reports, comparison scripts, and ParaView sessions. The earlier cases used different meshes or analysis settings in some figures.

| Topic | What it shows |
|---|---|
| [Boundary conditions](boundary-conditions/) | Prescribed inlet velocity profiles |
| [Comparisons](comparisons/) | Site rankings, within-model and cross-model comparisons |
| [Flow distribution](flow-distribution/) | Inlet and outlet shares, arterial territories, sac-reaching paths and flow rates |
| [Geometry](geometry/) | Prepared surfaces, centrelines, and virtual removal |
| [Lumen volume](lumen-volume/) | Solver-reported computational lumen volumes |
| [Pressure](pressure/) | Pressure maps |
| [Solver and mesh](solver-and-mesh/) | Residual histories and mesh diagnostics |
| [Streamlines](streamlines/) | Whole-model paths, five-site paths, and sac close-ups |
| [Velocity sections](velocity-sections/) | Speed maps, velocity cuts, and vectors |
| [Wall shear and velocity](wall-shear-and-velocity/) | Local WSS maps paired with streamline overlays |
| [Wall shear stress](wall-shear-stress/) | Whole-model maps, local maps, and regional WSS comparisons |

[sources.json](sources.json) records the source path for each plot. The gallery holds generated copies so LaTeX, Overleaf bundles, and post-processing scripts can use their existing paths. Solver files, numerical measurements and video files live with their analyses.

After adding or regenerating a versioned plot, stage its source before refreshing the gallery from the repository root.

```text
python tools/postproc/build_plot_gallery.py
python tools/postproc/build_plot_gallery.py --check
```

If a source plot is retired, remove its former gallery copy and refresh. The checks compare the inventory and the contents of every copy.
