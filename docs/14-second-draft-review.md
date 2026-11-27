# 14 · Second draft: professor's comments and what to change

**Document reviewed:** second draft "Haemodynamic Analysis of Circle of Willis Bifurcations and Their Relationship with Intracranial Aneurysm Formation" (dated 22/11/2026, 5 pages, submitted 23/11/2026).

**Annotated copy:** [`report/CoW_Second_Draft_20261123/CoW_Second_Draft_Submission_professor-comments_20261124.pdf`](../report/CoW_Second_Draft_20261123/CoW_Second_Draft_Submission_professor-comments_20261124.pdf). The professor annotated it on 24/11/2026 (one reviewer, 16 annotations). The unannotated submission is `CoW_Second_Draft_Submission_20261123.pdf` in the same folder.

**How this list was made:** read from the PDF annotations on 26/11/2026. Each comment is quoted as written (typos kept), with the sentence or figure it is attached to.

> **Source note:** `report/CoW_Second_Draft_20261123/main.tex` is an **earlier** source than the submitted PDF. For example, the PDF says "Both healthy models were segmented from IXI MRA data", while the `.tex` says "MRA images of two volunteers". The final source is probably on Overleaf. Upload it here before editing, or the third draft will start from outdated text.

## Comments

**Final version (27/11/2026):** `report/CoW_Final_Report_20261127.pdf` (source in the folder of the same name). The Status column below says how that version handles each comment, and an evaluator should check it against the PDF.

Status: **open** = not yet addressed. Update the Status column when a later draft addresses an item, and say where (section, figure, page).

| # | Page / place | Attached to | Professor's comment | What it asks for | Status |
|---|---|---|---|---|---|
| 1 | p.2, §1.1 State of the art | "we use the Carreau model to represent this shear dependence" | "put ref on this please" | Cite a source for choosing Carreau. Our constants and choice come from A9 (Boniforti et al., *Bioengineering* 2024, already ref [9]); A10 (ref [8]) supports shear dependence. | addressed in the final report: Carreau choice cited [Yang2023visc, Boniforti2024] (§1.1) |
| 2 | p.3, Fig. 4 | Aneurysm geometries (red) and reconstructed versions (blue) | "maybe put circles in the regions where you have aneurysm and removed it so we can follow more easily and see it directly when looking at the figure" | Mark the aneurysm / removal region in each panel of Fig. 4 (circles, as in Fig. 6). | addressed: red circles in Fig. 4 |
| 3 | p.3, §3.3 Meshing and CFD | "ANSYS Fluent Meshing" | "which version" | State the software version: Ansys Fluent Meshing 2026 R1 (Fluent 26.1, Student licence, per tools/README). | addressed: "ANSYS Fluent Meshing 2026 R1 (student licence)" (§3.3) |
| 4 | p.3, §3.3 | "We used ANSYS Fluent" | "version?" | Same: Ansys Fluent 2026 R1 (26.1). | addressed: "ANSYS Fluent 2026 R1 (student licence)" (§3.3) |
| 5 | p.3, §3.3 | Start of the solver paragraph | "For the CFD analysis," | Suggested wording: begin with "For the CFD analysis, we used Ansys Fluent …". | addressed: the paragraph begins "For the CFD analysis, …" (§3.3) |
| 6 | p.3, §3.3 | "Blood **is** non-Newtonian, using the Carreau model to define its properties" | "was modelled as a" | Rewrite as a modelling choice, e.g. "Blood was modelled as a non-Newtonian fluid with the Carreau model". | addressed: "Blood was modelled as a non-Newtonian fluid …" (§3.3) |
| 7 | p.3, Table 2 | Inflow row "9.9 mL/s, area-split parabolic profile" | "put ref of this pls" | Cite the 9.9 mL/s total cerebral inflow: A3, *Sci Rep* 2024, doi:10.1038/s41598-024-65431-4 (controls 9.9 ± 1.4 mL/s; docs/03). Say that the split by inlet area is our modelling choice (docs/05 decision 5). | addressed on 27/11: 9.9 mL/s cited to Vikström et al. 2024 in §3.4 and Table 2; outlets cited in Table 2 |
| 8 | p.3, §3.4 Inlets | "approximately 0.24–0.25 m/s" | "where this value comes from?" | Explain the mean inlet velocity: U = Q_total / Σ A_inlets (9.9 mL/s over the summed inlet areas of each model; docs/03). Give the inlet areas or the formula. | addressed: formula U = Q_total / ΣA_inlet given (§3.4) |
| 9 | p.3, §3.4 | "a Newtonian fully developed profile used here with Carreau **blood**" | "model for blood properties definition" | Wording: "… used here with the Carreau model for the blood properties". | addressed on 27/11: "used here with the Carreau model for the blood properties" (§3.4) |
| 10 | p.3, Fig. 5 | Parabolic inlet velocity profiles | "very good" | Praise; keep. | n/a |
| 11 | p.4, §3.5 Analysis and comparison | "no clinical WSS threshold is agreed" | "since there is no way of doing direct WSS validation in clnical setups or experimental..." | Add the reason: WSS cannot be measured directly in patients or validated experimentally, so it is read with speed and flow paths. | addressed: "Direct patient-specific WSS validation is difficult in clinical settings, and experimental validation is limited" (§3.5) |
| 12 | p.4, §3.6 Results and limitations | "reached a stable solution after 80–165 iterations. The meshes contained about 247,000–433,000 cells" | "ranged between ..." | Wording: "The meshes ranged between 247,000 and 433,000 cells" (and the iterations likewise). | addressed: "Mesh size ranged from about 247,000 to 433,000 cells" (§3.6) |
| 13 | p.4, Fig. 6 | Whole-CoW WSS maps (2D flat map) | "interesting, but don't you thing that WSS it's interesting to look at it on 3D? also relating the WSS patterns with the velocity field in the 3D domain? what do you think?" | Show WSS on the 3D wall, and relate WSS patterns to the 3D velocity field (e.g. WSS on the wall with streamlines or a cut plane at the same site). The 3D WSS captures of 25/11 (`results/paraview_videos_y_capturas/*/capturas/*_WSS_*.png`) can serve. | partly addressed on 27/11: Fig. 10 shows WSS on the 3D wall at both sites, and §3.6 relates Figs. 6 and 7; WSS and velocity are not overlaid in one 3D view |
| 14 | p.4, Fig. 7 | Velocity streamlines of the six models | "very good, but small figures, maybe put them bigger and also the legend if it's the same for all, just put one for all of them so taht it is legible and put the figures bigger. also say at which point you are putting the velocity streamlines, like at what moment of the simualtion are we looking at the velocity streamlines?" | (a) Larger panels. (b) One shared colour bar, since all panels use 0–0.8 m/s. (c) Say what the streamlines show in time. The runs are **steady**, so there is no time instant: one converged flow field per model. Also say where the seeds are (the three inlets). | partly addressed: Fig. 7 has one shared 0–0.8 m/s bar, larger panels, and its caption says the solutions are steady; seeds (the inlets) are not named in the caption |
| 15 | p.4, §3.6 | "The effect is therefore different in the two anatomies. Figure 7 compares the steady flow patterns across all six models." | "why is this interesting? is it the same moment for all of them?" | Explain why the opposite A→R change in D1 and D2 matters (the aneurysm affects nearby flow differently by location). Say clearly that all six are steady solutions, so there is no "moment" (see #14). | addressed: §3.6 says the flow patterns are converged steady solutions, not a cardiac phase, and explains the A/R difference |
| 16 | p.5, Fig. 9 | Sac close-ups: streamlines and cut planes with vectors | "same here with the legend, put one generic for all of them like if you put the same max and min, put it like that. also, you put maps of velocity with streamlines and with glyphs, unify the way of visualizing don't mix things or separe them into different figures." | (a) One shared colour bar (all panels 0–0.6 m/s). (b) Do not mix streamline panels and cut-plane/glyph panels in one figure: use one style, or split into two figures. | addressed: Fig. 9 uses streamlines only, with one shared 0–0.6 m/s bar |

## Themes

- **References (#1, #7):** every modelling value needs a source in the text. Values are in docs/03, sources in docs/04 (only ✅ items may be cited).
- **Software versions (#3, #4):** name the software versions.
- **Wording (#5, #6, #9, #11, #12):** describe modelling choices as choices ("was modelled as"), and justify relative WSS reading.
- **Figures (#2, #13, #14, #16):**
  - larger panels;
  - one shared legend when the scale is the same;
  - mark the aneurysm regions;
  - keep each visualization type in its own figure;
  - show WSS in 3D, next to the velocity field.
- **Steady flow (#14, #15):** say plainly that the results are steady (no time instant, no cardiac cycle). Seeds and scales must be the same in all models.

## For the independent evaluator

For each row, check the next draft and record:
1. Whether the item is addressed, partly addressed or not addressed.
2. Where it is addressed (section, figure, page).
3. Whether any new reference is in docs/04 and marked verified (✅).
4. For figure items, whether the colour range is truly the same across panels before a single legend is used. The ranges are set in `tools/postproc/pv_flow_figures.py` (VMAX 0.8, VMAX_SAC 0.6) and `pv_site_video.py` (0.6).

Also check two points the comments do not cover but the draft depends on:
- the D1 measurement point lies about 11 mm from the D1 aneurysm (docs/05);
- the draft's figures match the current files in `results/comparison/` (list in docs/STATUS.md).
