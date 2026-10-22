# 07 — Handoff: geometry, segmentation and meshing

For whoever prepares the four geometries. Self-contained; background is in the other docs in this folder. Written 19/10/2026, updated 20/10/2026.

**Status 20/10/2026:** the **two aneurysm models are finished** as surface models: `geometry/meshmixer_processed/` (cropped, perpendicular openings with extensions, aligned, remeshed at 0.4 mm, zone STLs and a JSON with names and areas; read its `README.md`). **Still to do:** (1) the two healthy models (CASILab/UNC MRA, segmentation needed), to be built in the **same ring frame and with the same recipe** (scripts in `meshmixer_processed/scripts/`); (2) the volume mesh of all four in Fluent Meshing. Skip the "diseased" parts of the steps below, they are done.

**Update 20/10/2026, new plan:** there are now **six models** (H1, H2, D1_A, D1_R, D2_A, D2_R; [08](08-model-matrix-and-aneurysm-removal.md)). The R models need an extra step before meshing: the aneurysm is removed in Meshmixer (inbox: `geometry/aneurysm_removal/final_meshmixer/`; instructions in `geometry/aneurysm_removal/README.md`). The agent then runs `finish_removed.py`, which registers, remeshes and splits the zones. Mesh all six with the same recipe; the inlet velocities of the R models are those of the A models (the inlets are unchanged), so use 0.241 m/s for D1_A and D1_R, and 0.249 m/s for D2_A and D2_R.

## Goal
Four Circle of Willis (CoW) surface models, **2 healthy and 2 with an aneurysm**, ready for steady CFD in Ansys Fluent. Each ends as a named-zone mesh of at most 1 M cells (Fluent Student limit, 4 cores).

## Where to get them (details, links and licences in [06-geometries.md](06-geometries.md))

| Need | Source | What you get | Work needed |
|---|---|---|---|
| 2 healthy | CASILab/UNC healthy-volunteer MRA, raw images at the Kitware TubeTK data page | Raw MRA volumes (109 volunteers) | Full segmentation to STL |
| 2 aneurysm | IntrA `complete/` (already in `data/diseased/`); AneuX (Zenodo 10.5281/zenodo.6678442) as backup | Surface meshes with aneurysm | No segmentation. Clean, crop, cut and name openings, remesh (see above) |
| Fallback | Sheffield MCA-bifurcation aneurysm set (ORDA) | 50 MCA geometries | Same as above; format unverified |

Not usable as "healthy": TopCoW (its subjects are stroke-centre patients).

Licence summary: all are non-commercial research data. Cite the sources, do not redistribute the files, and keep raw data untouched in `data/`.

## What is already in `data/diseased/` (inspected 19/10/2026)
IntrA is downloaded. **Only `IntrA/IntrA/complete/` is useful**: 103 whole intracranial arterial trees (OBJ, mm, about 130 × 90 × 120 mm) that include the ring and both carotid and vertebrobasilar inflows. Everything else (`annotated`, `generated`, `geo`) is fragments or ML helpers and can be ignored. The `geo` folder (5 GB) can be deleted.

Those complete models are fragmented (median 30 disconnected pieces, about 160 non-manifold edges, coarse 0.56 mm triangles). Screening of all 103 is in [intra_complete_screening.csv](intra_complete_screening.csv); 36 have at least 90 % of the surface in one piece, and these are the candidates. The aneurysm is part of each complete mesh (a bulge on the wall). Aneurysm location is not given by the authors. Two starting patients are already prepared in `geometry/`: `IntrA_AN208_...stl` (tentatively AComA/ACA) and `IntrA_AN213_...stl` (tentatively MCA/PComA). These have only had the main connected component extracted (closed, but about 100–130 non-manifold edges, uncropped). Confirm each aneurysm site by eye in 3D Slicer or MeshLab and swap the case if it is wrong (alternatives in [06-geometries.md](06-geometries.md)).

Cleaning each pick: largest component only, fix non-manifold edges, crop to the ring plus about 5 diameters of each vessel, drop distal twigs, then cut and name the openings and remesh.

## Choosing cases
- **Healthy:** both ICAs, basilar, both A1, AComA, and both PComAs visible (a complete ring), good image quality.
- **Aneurysm:** one at the AComA/ACA and one at the MCA bifurcation (or a basilar tip). Screen candidates with AneuX's 13 MB metadata file (`data-v1.0.zip`) before touching the 6.3 GB models archive. Check `content-description-v1.0.pdf` for the file format and whether the vessel trees include the whole CoW.
- Record the dataset and case ID of each pick in `STATUS.md` (IDs only).

## Steps per geometry
1. **Segment** (healthy MRA only): binarise in Python, lumen only, one connected component, ring plus proximal ICA and basilar stumps. See `skills/segmentation-to-stl/SKILL.md`.
2. **Surface:** export STL from 3D Slicer with light smoothing only. Heavy smoothing changes WSS.
3. **Openings:** cut every inlet and outlet flat and perpendicular to the vessel, with a straight extension of about 5 diameters. Name them:
   - inlets: `inlet_ICA_L`, `inlet_ICA_R`, `inlet_BA`
   - outlets: `outlet_ACA_L`, `outlet_ACA_R`, `outlet_MCA_L`, `outlet_MCA_R`, `outlet_PCA_L`, `outlet_PCA_R`
   - wall: `wall`
4. **Mesh:** keep the geometry in mm (Fluent will scale to m). Boundary-layer prism layers on the wall, refinement at the bifurcations, at most 1 M cells. Run three mesh sizes on one geometry for the independence check.
5. **Check:** watertight surface, no zero-area faces, minimum orthogonal quality above 0.1, skewness below 0.9.

## Inlet velocities for the two finished models (from the real inlet areas, 20/10/2026)
U = 9.9 mL/s ÷ sum of the three inlet areas (same velocity at every inlet, Re about 330 in the ICA):
- AN208: inlet areas 16.44 + 21.30 + 3.26 = 41.00 mm² → **U = 0.241 m/s**
- AN213: inlet areas 16.80 + 13.68 + 9.30 = 39.78 mm² → **U = 0.249 m/s**
These agree with the rough 0.24 m/s estimate in `03-parameters.md`. Set the velocity normal to each inlet cap.

## Hand back, per geometry
- `geometry/<id>_YYYYMMDD.stl` and `mesh/<id>_YYYYMMDD.msh` with the zone names above.
- The area of each inlet in mm² (used to set the inlet velocity: the total 9.9 mL/s is split by inlet area, so every inlet gets U = 9.9e-6 m³/s ÷ sum of inlet areas).
- Notes: cell count, mesh settings, anything unusual (hypoplastic or absent vessels, missing PComA).
- Bifurcation angles and daughter/parent diameters at the main bifurcations if easy to measure (used in the final comparison).

## Fixed by the project (do not change)
Rigid wall, steady, laminar, Carreau blood, pressure outlets at 0 Pa gauge. Values in [03-parameters.md](03-parameters.md).

## Rules
Never overwrite raw data or an existing file; add a date suffix. No patient identifiers anywhere: IDs only.
