---
name: segmentation-to-stl
description: Turn CT vessel segmentations into a CFD-ready STL of the Circle of Willis (binarise in Python, surface in 3D Slicer, name inlets/outlets).
---

# segmentation-to-stl

1. Load the segmentation (nibabel or SimpleITK); binarise (`mask = seg > 0`) and save to `data/masks/`. Never overwrite the originals in `data/`.
2. Check: one connected component, lumen only, ring + proximal ICA/BA stumps present.
3. 3D Slicer: import mask → Segment Editor → light smoothing only → export STL to `models/<ID>/0_input/<ID>_surface-clean_YYYYMMDD.stl`.
4. Cut inlets/outlets flat and perpendicular; add flow extensions; name each opening (`inlet_ICA_L`, `inlet_ICA_R`, `inlet_BA`, `outlet_*`).
5. Check the surface is watertight and note voxel size and units (mm).
