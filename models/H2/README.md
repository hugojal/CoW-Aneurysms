# H2 — provisional 58-year-old MRA

The model owner replaced the 57-year-old candidate with the 58-year-old case supplied on 29/10/2026. The input files use the prefix topcow_mr_sano2; confirm the exact dataset and whether the case qualifies as a healthy control before including it in healthy-versus-diseased conclusions.

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | H2 segmentation: | binary surface provided; source volume not included | models/H2/0_input/H2_segmentation_binary_20261029.stl |
| surface-clean | H2 surface-clean: | candidate; communicating-artery thickening and connectivity need checks | models/H2/0_input/ |
| surface-remesh | H2 surface-remesh: | replacement candidates being added; final CFD-ready surface pending caps, common frame, zones and validation | models/H2/1_surface/ |
| volume-mesh | H2 volume-mesh: | todo | models/H2/2_volume-mesh/ |
| fluent-setup | H2 fluent-setup: | todo | models/H2/3_fluent-setup/ |
| results | H2 results: | todo | models/H2/4_results/ |

The model owner reports slightly thickening the communicating arteries to connect two previously separate blocks. This is a geometry modification and must be recorded and checked before interpreting flow. The supplied cut STL is uncapped and is not ready for volume meshing. Scripts are in tools/H2-processing/.
