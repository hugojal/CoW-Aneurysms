# Circle of Willis final report

Compile `main.tex` with pdfLaTeX, BibTeX, then pdfLaTeX twice to build the report with references and annex. Compile `annex.tex` separately with pdfLaTeX twice. The included figures and tables are ready to use on Overleaf.

The report uses the six `prism-repair_20261202` Fluent solutions and the corresponding mesh-quality and wall-field exports. The [six-model record](../../docs/17-mesh-quality-sensitivity-all-models-20261202.md) links the solver records and measurements. The figures show steady solutions.

## Rebuild figures from the repository

Open each tagged Fluent case and its data through `session.settings.file.read_case_data`. Export the fluid-zone EnSight Gold node velocity with `session.settings.file.export.ensight_gold(file_name=prefix, quantities=[], binary_format=True, cellzones=['fluid'], interior_zone_surfaces=[], cell_centered=False)`. Use the model ID as the prefix for each case in a common working directory. Copy each exported `.encas` to a matching `.case` alongside its `.geo` and `.vel` files.

From the repository root, run the following with NumPy, SciPy, PyVista, Matplotlib and ParaView 6.2.

```text
python tools/postproc/repaired_report_data.py REPORT_DIR WORK_DIR
python tools/postproc/repaired_report_site_metrics.py WORK_DIR REPORT_DIR
pvbatch --force-offscreen-rendering tools/postproc/pv_repaired_report.py WORK_DIR
python tools/postproc/assemble_repaired_report_figures.py WORK_DIR REPORT_DIR/figures
python tools/postproc/repaired_report_trajectories.py WORK_DIR REPORT_DIR
python tools/postproc/repaired_report_surfaces.py REPORT_DIR/figures/processed_surfaces_enlarged.png
python tools/postproc/annex_figures.py REPORT_DIR/annex_figures
```

`REPORT_DIR` is `report/CoW_Final_Report_20261202`. The trajectory script accepts `--seeds 1200` for repeating the coarser inlet-sampling check. Send the coarser run to a separate destination with `figures/` and `generated/` directories to keep the report figures from the 2,400-sample run.
