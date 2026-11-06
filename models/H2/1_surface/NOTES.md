# H2 surface-remesh candidates — 29/10/2026

- H2_surface-remesh_centerlines_20261029.vtp: supplied centerlines.
- H2_surface-remesh_adaptive_candidate_20261029.vtp: supplied adaptive surface mesh.
- H2_surface-remesh_cut-uncapped_candidate_20261029.stl: supplied cut mesh; the source script explicitly disables capping.
- The model owner reports slightly thickening the communicating arteries to connect two previously separate blocks. Confirm the mesh is connected and quantify/document this geometry modification before CFD interpretation.
- Still required: common ring frame, caps, named zones and openings JSON, and watertightness checks. The filenames use topcow_mr_sano2; source dataset and healthy-control eligibility remain to be confirmed.
- Tool versions, face counts and quality metrics were not included in the supplied folder.

## Check of the supplied files, 06/11/2026 (Hugo, scripted)
- Binary segmentation surface: one connected, closed piece (156,490 faces, 124 x 143 x 82 mm); not cropped.
- Cut candidate: only **5 real openings** (diameters about 4.4, 4.3, 3.9, 3.2 and 1.0 mm: both ICAs, the basilar, one ACA end and one small MCA end) plus 5 tiny holes (0.0-0.2 mm), and **319 non-manifold edges** (on the thin distal twigs). The distal branches were not cropped, so dozens of twigs end closed: no outflow through them. The D models instead keep the ring and branches to 45 mm path length with 9-10 outlets (tools/surface-remesh, docs/10 I-9 shows what a closed branch does to the flow split).
- Adaptive candidate: closed, 352 non-manifold edges.
- Centrelines: 10 paths (from both ICAs and the basilar to 4 distal ends); no path to the PCA ends. Along the path from the basilar towards the +x side the inscribed radius stays below 0.5 mm (diameter below 1 mm) over about 38 mm, which looks like the communicating artery even after the reported thickening.
- Not in the ring frame; no caps, zone names or openings JSON.
- The prefix topcow_mr suggests the TopCoW dataset, whose subjects come from a stroke centre (docs/06): if so, describe it as "no aneurysm reported", not "healthy". To confirm with the model owner.
