# H2 processing scripts

These scripts serve the provisional H2 model and use paths relative to the repository root.

- comprobar.py inspects an NRRD segmentation; pass a path as its first argument. The 58-year-old folder did not include an NRRD volume.
- interactive_centerline_generation.py generates centerlines from the H2 binary segmentation surface.
- radius_aware_remeshing.py creates the adaptive surface candidate.
- cow_cut_generation.py cuts perpendicular to centerlines and explicitly writes an uncapped surface.

The source folder did not include tool/runtime versions or settings. The cut candidate is not CFD-ready; apply the shared ring frame, cap and name openings/zones, and validate connectivity and watertightness before volume meshing. The model owner reports thickening the communicating arteries; quantify and document that modification.
