# H2 processing scripts and candidate outputs

Copied from the supplied `C:\Users\natal\cow` folder on 25/10/2026. The model owner confirmed this is H2 (CASILab/UNC healthy volunteer, 57 y).

Scripts: `comprobar.py` inspects the NRRD; `interactive_centerline_generation.py` generates centerlines from the binary STL; `radius_aware_remeshing.py` creates an adaptive surface candidate; `cow_cut_generation.py` cuts the surface perpendicular to centerlines and explicitly does not cap the openings.

The scripts retain their original absolute `C:/Users/natal/cow` paths and patient57 filenames, so adjust paths before running on another machine. **Open deviation from docs/09 rule 10 (no absolute paths): the owner should change them to repo-relative paths (`models/H2/...`).** Script/runtime versions and parameter provenance were not supplied.

Candidate outputs are in `models/H2/1_surface/` (`H2_surface-remesh_*_20261025.*`). They have not passed the shared surface recipe, watertightness, opening/zone naming, or common-frame checks. Do not use the uncapped cut STL for volume meshing yet.
