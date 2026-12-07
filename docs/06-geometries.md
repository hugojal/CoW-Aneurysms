# 06 — Geometries (2 healthy + 2 with aneurysm, each aneurysm also removed)

**Plan since 20/10/2026: six models** (H1, H2, D1_A, D1_R, D2_A, D2_R); see [08](08-model-matrix-and-aneurysm-removal.md) and [models/README.md](../models/README.md). This file documents the sources; the R models are made in `models/D1_R/` and `models/D2_R/` (tools in `tools/aneurysm-removal/`). The first-pass files mentioned below are in `archive/superseded/`.

Status 24/10/2026: IntrA is downloaded locally (`data/`, git-ignored); the two diseased anatomies are processed into `models/`; the healthy MRA is still to be added to the repo. All sources are non-commercial research data: cite them and do not redistribute (the licence terms are below). Raw images and meshes go in `data/` and are never overwritten.

## Healthy: CASILab/UNC healthy-volunteer MRA (pick 2)

- **What:** 109 brain MRA scans of healthy volunteers (UNC CASILab, distributed by the MIDAS server at Kitware / TubeTK data page). Some volunteers have natural variants with missing segments, so choose two with a complete ring (both A1, AComA and both PComAs visible) for comparability.
- **Format:** raw MRA images, so the project's own pipeline applies (segment in Python, surface in 3D Slicer). The spacing is about 0.5 × 0.5 × 0.8 mm (from a 3T study of 100 healthy subjects; not confirmed for this exact set).
- **Extra help:** Tsinghua group published CoW landmark and segment annotations on these scans (19 bifurcation landmarks, 20 segments): <https://ivg.au.tsinghua.edu.cn/dataset/Cerebral-MRA/Cerebral-MRA.html>. Terms: non-commercial research and education. Cite Tan et al., Comput Med Imaging Graph 2024.
- **Raw images:** <https://public.kitware.com/Wiki/TubeTK/Data>. Terms (maintainer's page): free for research and teaching, no redistribution beyond a few cases in a publication, cite Bullitt et al., Acad Radiol 2005 and credit CASILab at UNC and the MIDAS Data Server at Kitware. Licence text not independently confirmed.

## With aneurysm (pick 2)

Targets: one at the AComA/ACA and one at the MCA bifurcation (the two commonest bifurcation sites, A1 and A2 in [04-literature.md](04-literature.md)), or a basilar tip.

| Source | What | Format and licence | Notes |
|---|---|---|---|
| **AneuX morphology database**, Zenodo [10.5281/zenodo.6678442](https://doi.org/10.5281/zenodo.6678442) | 750 aneurysm domes and 668 vessel trees as surface meshes (from AneuX, @neurIST, Aneurisk) | CC BY-NC 4.0, must declare use and cite Juchler et al., Front Neurol 2022 ([doi](https://doi.org/10.3389/fneur.2022.809391)). Files: `data-v1.0.zip` 13 MB (metadata), `models-v1.0.zip` 6.3 GB. | Screen candidates with the 13 MB metadata first (location column), then download only the models needed if the host allows it. Mesh format and whether trees contain the full CoW are not stated on the page: check `content-description-v1.0.pdf`. |
| **IntrA**, [github.com/intra3d2019/IntrA](https://github.com/intra3d2019/IntrA) | **Downloaded and inspected 19/10/2026**, see the section below. Use the `complete/` folder only. | OBJ meshes. No licence file in the repo (README only). Cite Yang et al., CVPR 2020. | Whole intracranial arterial trees, but fragmented: need repair, cropping and opening cuts. |
| Sheffield @neurIST MCA set, [ORDA](https://orda.shef.ac.uk/articles/dataset/Database_of_Cerebral_Artery_Geometries_including_Aneurysms_at_the_Middle_Cerebral_Artery_Bifurcation/4806910) | 50 MCA-bifurcation aneurysm geometries | Page returned 403; format and licence unverified | Fallback for the MCA case. |

## IntrA: what is actually in `data/diseased/` (inspected 19/10/2026)

The first impression that "the files are only parts of the Circle of Willis" is right for most folders, wrong for one.

| Folder | Files | What it is | Use for CFD? |
|---|---|---|---|
| `IntrA/IntrA/complete/` | 103 `ArteryObjAN<id>.obj`, 299 MB | **Whole intracranial arterial tree** per patient: both ICAs, the vertebrobasilar axis, the ring and the distal MCA/ACA/PCA branches, about 130 × 90 × 120 mm (mm units). A render of AN1 and AN116 confirms the ring and both carotid and vertebral inflows are present. | **Yes, the only usable folder** |
| `annotated/obj` and `annotated/ad` | 116 `AN<id>_full.obj` + `.ad` | Aneurysm plus a short stretch of parent vessel (about 2,000 vertices each), cut by experts. A single component each. | No: a fragment, no ring |
| `generated/aneurysm/obj`, `generated/vessel/obj` | 215 aneurysm and 1,694 healthy segments | Automatic crops for machine learning | No |
| `geo/geo/` | 116 `.gd` files, 5.0 GB | Geodesic distance matrices for the annotated segments | No. Not needed; can be deleted to free 5 GB |
| `repo/IntrA/` | README, tools, images, `paper/supp.pdf`, `fileSplit` | Code and ML train/test splits | No |

**Quality of the `complete/` meshes** (all 103 measured; table in [intra_complete_screening.csv](intra_complete_screening.csv)):
- Surface is closed (median 0 open boundary edges) but not clean: median 30 disconnected components (range 7–410) and a median of 163 non-manifold edges.
- The largest connected piece holds at least 90 % of vertices in 36 of 103 models and at least 80 % in 64. Candidates with at least 90 %: AN1, AN116, AN134, AN136, AN137, AN153, AN159, AN161, AN167, AN168, AN178, AN181, AN183, AN186, AN187, AN189, AN19, AN193, AN195, AN196, AN198, AN199, AN200, AN201, AN203, AN208, AN213, AN214, AN218, AN28, AN3, AN40, AN42, AN44, AN58, AN9.
- Mean edge length is 0.56 mm, so the surface is coarse (about 43,000 vertices): remesh before volume meshing.
- The repo gives no aneurysm location per case. The annotated segments use a different scale and frame from `complete/`, so matching them needs a visual check in 3D Slicer or MeshLab. **Not done yet.**

**Is the aneurysm in the complete mesh? Yes.** It is part of the same surface, a bulge (dome 6–33 mm across) on the vessel wall, not a separate object. Test: for 90 of the 116 annotated aneurysm segments, the segment lies on the complete patient surface (median distance under 0.6 mm), so the dome is in that mesh. The other 26 use a different scale or frame and cannot be matched automatically. Cases with the aneurysm matched and at least 90 % of the surface in one piece include AN134, AN136, AN159, AN181, AN183, AN200, AN208, AN213, AN214 and AN19.

**The two diseased models are done (20/10/2026).** Chosen: AN208 and AN213 (both single-aneurysm, at least 99 % of the surface in one piece). The team closed the holes in Meshmixer (`models/D1_A/0_input/`, `models/D2_A/0_input/`); the cropped, cut, aligned and remeshed models are in **`models/D1_A/1_surface/`** and **`models/D2_A/1_surface/`**. The recipe and the per-opening tables are in [tools/surface-remesh/README.md](../tools/surface-remesh/README.md); in short: thin twigs and the vertebral arteries removed, distal branches cropped at 45 mm path length from the ring, flat perpendicular cuts, straight extensions (5 diameters for inlets, 3 for outlets), remesh at 0.4 mm with sharp edges preserved, and both models rotated into one ring-plane frame.

| | AN208 | AN213 |
|---|---|---|
| Aneurysm site | **ICA terminus** (M1/A1 bifurcation), +x side | **MCA bifurcation**, -x side |
| Faces | 84,984 | 84,850 |
| Inlets / outlets | 3 / 9 | 3 / 9 |
| Lumen volume | 5.09 mL | 4.76 mL |

**Correction (20/10/2026):** the first note here said AN208 was "tentatively the AComA/ACA region". That was wrong. Mapping the IntrA aneurysm segment into the Meshmixer frame (a pure z shift: +78.62 mm for AN208, +40.00 mm for AN213) places the AN208 aneurysm on the ICA terminus. AN213 is on the MCA bifurcation as expected. So the two cases are an ICA-terminus and an MCA-bifurcation aneurysm, and **none is at the AComA/ACA**. If an AComA case is wanted, candidates are still to be screened (the earlier list of well-connected cases is above).

Outlet names (ACA, MCA, PCA) are assigned by position and the L/R labels are an assumption (see the README).

**Attribution:** cite Yang et al., CVPR 2020, for the processed IntrA models. The [README](../README.md#data-provenance) links to the paper and dataset. Keep the original IntrA download in the Git-ignored data directory.

## Not suitable as "healthy"

**TopCoW** (Zenodo, CC BY-NC) has CT and MR angiography with 13-class CoW labels, but its subjects are stroke-centre patients (stroke, TIA, haemorrhage, venous thrombosis), not healthy volunteers, and it contains no meshes. The derived Zenodo set of centerlines and surface meshes ([10.5281/zenodo.17358162](https://doi.org/10.5281/zenodo.17358162), `.vtp`, 373 MB) comes from the same patients. Use only if a variant anatomy is wanted, and describe the cases as "no aneurysm reported", not "healthy".

## The class's own case

`Case_003/` (CT) is already in the project. Its health status is not recorded here, so decide if it counts as one of the four or as a fifth case.

## Rules

- Choose geometries with all three inlets (both ICAs and the basilar) and the A1, A2, M1, P1 outlets intact.
- Record, for each geometry, the dataset, subject or case ID, and licence in `STATUS.md`. IDs only, no patient information.
- For image segmentations, binarise the lumen mask, check that it contains the ring and proximal inlets, and export a lightly smoothed STL from 3D Slicer. Record the voxel size and verify that the prepared surface is watertight and the opening zones are named. For surface-mesh sources such as IntrA, start from the supplied surface and prepare the openings directly.
