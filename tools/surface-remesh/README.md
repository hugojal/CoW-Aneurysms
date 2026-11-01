# surface-remesh (tools; provenance of the D1_A and D2_A surfaces)

Two CFD-ready surface models of the Circle of Willis (CoW) with an aneurysm, made from the Meshmixer-repaired files in `models/D1_A/0_input/` and `models/D2_A/0_input/`. The results are in `models/D1_A/1_surface/` and `models/D2_A/1_surface/`. Written 20/10/2026. Units: mm. Source: IntrA (Yang et al., CVPR 2020), `complete/ArteryObjAN208.obj` and `ArteryObjAN213.obj`; research use only, no licence stated in the repo.

## What was done (same recipe for both models)

1. **Skeleton.** Voxelised each STL (0.4 mm), skeletonised it and built a centreline graph with a radius at every node (`skeleton.py`).
2. **Pruning.** Removed dead-end twigs with radius below 0.75 mm and short thick stubs under 4 mm (except near the aneurysm). Removed both vertebral arteries below the basilar cut.
3. **Cropping.** Kept the ring plus every vessel within 45 mm of path length from the three ring hubs (both ICA termini and the basilar tip). The two ICAs are kept all the way to the flat stumps of the original file. A 6 mm margin beyond each cut was kept so the plane slice is clean.
4. **Cutting.** Each outlet and the basilar inlet is a **planar cut perpendicular to the vessel**. For each one the script tried several positions and orientations and chose the one whose cross-section was closest to a circle (see `stage2.py`, `refine_cut`).
5. **Extensions.** Every opening gets a straight prism of the cut cross-section: **5 diameters for inlets, 3 diameters for outlets**, closed with a flat cap. Openings narrower than 1.2 mm equivalent diameter were closed flat instead (no outflow modelled there).
6. **Twig holes.** Small holes left where twigs were removed were closed with flat patches (AN208: 5, AN213: 7).
7. **Alignment.** Both models were rotated into the same **ring frame** (below), so results can be compared directly.
8. **Remeshing.** Isotropic explicit remeshing (MeshLab filter via pymeshlab): target edge **0.4 mm**, 12 iterations, **sharp edges preserved (feature angle 30°)**, reprojection onto the original surface with a maximum surface deviation of 0.03 mm. Flat caps and their rims stay exact.

## Common frame (both models)

- Origin: centroid of the three ring hubs (left and right ICA terminus, basilar tip).
- The three hubs define the **ring plane = x-y plane**. +z is the normal, chosen to agree with the original superior direction.
- +x runs from the ICA terminus that had the smaller x in the source file to the one with the larger x (the source direction is kept). +y = z × x, which is **posterior** (the ACAs are at negative y, the PCAs and basilar at positive y).
- Handedness is preserved (no mirroring). **Assumption:** if the IntrA files are in LPS (the usual DICOM convention), +x is the patient's left, which is why `_L` means +x in the names. IntrA does not say, so treat the L/R labels as unverified. The comparison between the two models does not depend on it.
- The transform from the Meshmixer frame is stored in each JSON (`p_aligned = (p_meshmixer - origin) @ R.T`).

## Files

| File (in `models/<ID>_A/1_surface/`) | What |
|---|---|
| `<ID>_A_surface-remesh_20261020.stl` | Full watertight surface, binary STL (D1_A = AN208, D2_A = AN213) |
| `<ID>_A_zones_20261020/` | The same surface split into zones: `wall.stl` plus one STL per opening cap. Import these in Fluent Meshing to get named boundaries |
| `<ID>_A_openings_20261020.json` | Zone names, centres, normals, diameters, areas, aneurysm centre, transform |
| `docs/figures/preview_diseased_A_models_20261020.png` | Top, front and side views of both models (blue dots = aneurysm segment from IntrA) |
| this folder | The code that produced everything (see the end) |

## Model summary

| | AN208 | AN213 |
|---|---|---|
| Aneurysm site (verified by overlaying the IntrA aneurysm segment) | **ICA terminus on the +x side** (bifurcation into M1 and A1), centre (8.57, -3.46, -2.21) | **MCA bifurcation on the -x side**, centre (-36.86, -10.8, 7.64) |
| Faces / vertices | 84,984 / 42,487 | 84,850 / 42,420 |
| Watertight | True | True |
| Lumen volume (mL) | 5.091 | 4.757 |
| Surface area (mm²) | 5918 | 5919 |
| Mean edge (mm) | 0.408 | 0.408 |
| Inlets / outlets | 3 / 9 | 3 / 9 |

### AN208 openings
| Zone STL | Type | Equivalent D (mm) | Area (mm²) | Straight extension (mm) | Centre of end cap (mm) | Outward normal |
|---|---|---|---|---|---|---|
| `inlet_BA.stl` | inlet | 2.04 | 3.26 | 10.2 | (2.2, 23.7, -6.5) | (0.15, 0.94, -0.30) |
| `inlet_ICA_L.stl` | inlet | 5.21 | 21.30 | 26.0 | (24.3, 51.6, -47.3) | (0.01, 0.53, -0.85) |
| `inlet_ICA_R.stl` | inlet | 4.58 | 16.44 | 22.9 | (-26.5, 51.1, -41.2) | (-0.12, 0.54, -0.83) |
| `outlet_ACA_1.stl` | outlet | 2.32 | 4.23 | 7.0 | (-0.7, -27.2, -2.9) | (-0.07, -1.00, -0.04) |
| `outlet_ACA_2.stl` | outlet | 2.26 | 4.02 | 6.8 | (0.5, -27.2, 0.4) | (-0.07, -1.00, -0.04) |
| `outlet_MCA_L_1.stl` | outlet | 2.27 | 4.04 | 6.8 | (37.3, -22.1, -16.8) | (0.83, -0.08, -0.55) |
| `outlet_MCA_L_2.stl` | outlet | 2.22 | 3.87 | 6.7 | (37.2, -17.9, -6.3) | (0.99, 0.01, 0.11) |
| `outlet_MCA_L_3.stl` | outlet | 1.64 | 2.12 | 4.9 | (35.7, -16.3, -16.0) | (0.96, -0.22, -0.16) |
| `outlet_MCA_R_1.stl` | outlet | 2.67 | 5.60 | 8.0 | (-41.4, -11.5, 0.6) | (-0.71, 0.13, 0.69) |
| `outlet_MCA_R_2.stl` | outlet | 2.40 | 4.52 | 7.2 | (-36.3, -22.3, -2.7) | (-0.90, -0.42, 0.13) |
| `outlet_PCA_L_1.stl` | outlet | 1.79 | 2.51 | 5.4 | (19.3, 10.5, 19.4) | (-0.01, 0.10, 0.99) |
| `outlet_PCA_R_1.stl` | outlet | 1.47 | 1.70 | 4.4 | (-18.4, 12.2, 21.1) | (-0.32, 0.32, 0.89) |

### AN213 openings
| Zone STL | Type | Equivalent D (mm) | Area (mm²) | Straight extension (mm) | Centre of end cap (mm) | Outward normal |
|---|---|---|---|---|---|---|
| `inlet_BA.stl` | inlet | 3.44 | 9.30 | 17.2 | (-13.9, 7.4, -25.0) | (-0.57, 0.06, -0.82) |
| `inlet_ICA_L.stl` | inlet | 4.17 | 13.68 | 20.9 | (13.8, 13.0, -48.9) | (-0.51, 0.25, -0.82) |
| `inlet_ICA_R.stl` | inlet | 4.62 | 16.80 | 23.1 | (-33.8, 12.1, -52.4) | (-0.04, 0.02, -1.00) |
| `outlet_ACA_1.stl` | outlet | 2.21 | 3.82 | 6.6 | (-0.9, -20.8, 24.0) | (0.15, -0.72, 0.68) |
| `outlet_MCA_L_1.stl` | outlet | 2.16 | 3.66 | 6.5 | (43.6, -4.2, 14.3) | (0.47, 0.61, 0.64) |
| `outlet_MCA_L_2.stl` | outlet | 2.00 | 3.13 | 6.0 | (38.9, 0.9, 5.3) | (0.26, 0.95, 0.14) |
| `outlet_MCA_L_3.stl` | outlet | 1.76 | 2.44 | 5.3 | (40.0, -21.9, 10.4) | (0.68, -0.59, 0.44) |
| `outlet_MCA_R_1.stl` | outlet | 2.60 | 5.30 | 7.8 | (-35.2, -17.3, 18.5) | (0.15, -0.35, 0.92) |
| `outlet_MCA_R_2.stl` | outlet | 2.57 | 5.19 | 7.7 | (-36.5, 0.6, 12.1) | (0.21, 0.76, 0.61) |
| `outlet_PCA_L_1.stl` | outlet | 2.53 | 5.04 | 7.6 | (18.4, 29.5, 2.4) | (0.23, 0.91, 0.35) |
| `outlet_PCA_L_2.stl` | outlet | 1.64 | 2.11 | 4.9 | (9.3, 26.0, 4.0) | (-0.34, 0.47, 0.81) |
| `outlet_PCA_R_1.stl` | outlet | 2.40 | 4.51 | 7.2 | (-20.0, 27.4, 7.2) | (0.02, 0.87, 0.49) |

## Quality checks done

- Both surfaces are closed and consistently oriented (watertight, positive volume).
- Triangle quality: median minimum angle about 49°; fewer than 40 triangles per model under 10°.
- The cap faces found in every opening match the expected count for the area (within about 10 %).
- Aneurysm preserved: the median distance from the IntrA aneurysm surface to the final mesh is about 0.1 mm (the two sources already differ by about 0.2 mm in the original data). A few points of the annotated parent vessel lie outside the crop by design.
- Volume change caused by remeshing: under 0.5 %.

## Known limitations (read before simulating)

- **Anatomical names of the outlets are assigned by position** (posterior = PCA, midline anterior = ACA, lateral = MCA). They were checked on the plots, not by an expert. AN208 has three MCA-side branches on +x and two on -x; AN213 had one ACA outlet only: stage 2 closed its second A2 flat; it was reopened on 01/11/2026 with `reopen_branch.py` (new `*_aca2-open_20261101` files, docs/10 I-9). Some outlets are second-order branches (M2/M3, P2), not main trunks.
- **The ICA extensions are straight prisms** added to the original flat stumps (about 21 to 26 mm). The inlet cross-sections are not exactly circular.
- The basilar inlet sits at a different height in each model (chosen above the vertebral junction). In AN208 the cut is just below the tip, where the basilar narrows to about 2.0 mm (about 3 mm further down); kept on purpose, docs/05 decision 13. The vertebral arteries were removed, so the basilar is fed alone.
- The L/R labels are an assumption (see above).
- Branches below 0.75 mm radius were removed, which also removes perforators. Some twig bases are flat patches.
- Surface only: no volume mesh, boundary layers or mesh independence study yet (next step in Fluent Meshing, [docs/07](../../docs/07-meshing-and-fluent-brief.md)).
- The raw IntrA data are not modified; processing started from the team's Meshmixer STLs.

## Re-running

These scripts are **provenance**: they were run from a scratch folder on 20/10/2026 on the Meshmixer files and depend on intermediate stage files, a hard-coded landmark list (`LM` in `stage1.py`, read off the skeleton by eye) and `aneurysm_newframe.json` (maps the IntrA aneurysm segment into the Meshmixer frame: a pure z shift, +78.62 mm for AN208, +40.00 mm for AN213). Their input and output paths were updated to the `models/` layout on 24/10/2026 but the chain was **not re-run end to end**. For the healthy models apply the same recipe (steps 1-8 above) with the same parameters: ring frame, 0.4 mm remesh, sharp edges kept, 5-diameter inlet and 3-diameter outlet extensions. Python packages: numpy, scipy, trimesh, shapely, rtree, networkx, scikit-image, pymeshlab.
