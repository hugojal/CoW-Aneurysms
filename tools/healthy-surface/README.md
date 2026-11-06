# healthy-surface — CFD-ready surface for a healthy model (D1/D2 recipe)

Written 06/11/2026 on the local branch `healthy/cfd-ready`. It turns a closed segmentation surface of a healthy Circle of Willis (CoW) into the same kind of surface as D1/D2: cropped at 45 mm from the ring, flat inlets and outlets with straight extensions, ring frame, 0.4 mm remesh, openings JSON. After that, the round-4 chain of the diseased models applies unchanged.

It reuses the D-model functions (`tools/surface-remesh/stage2.py` `refine_cut`, `stage3.py` `finish`, `stage4.py` `remesh`). Unlike `stage1.py`, it has no hard-coded landmarks: they come from a JSON file. It also finds the nodes itself and has no vertebral-artery branch (the healthy segmentations end at the basilar).

## Steps

1. **Skeleton and landmarks.** Plot the skeleton and its thick ends:

   ```bash
   python tools/healthy-surface/skeleton_graph.py <input.stl> skel.pkl 0.3 skel.png
   ```

   The three inferior ends are the inlets (two ICAs, the basilar). The ring hubs are found on that skeleton:
   - **ICA terminus:** the junction where the path from the ICA end to the most anterior (ACA) end and the path to the most lateral (MCA) end separate.
   - **Basilar tip:** the junction where the paths from the basilar end to the two PCA ends separate.

   Write them to `models/<ID>/1_surface/<ID>_landmarks_<date>.json` (see the H2 file as an example).
2. **Surface:**

   ```bash
   python tools/healthy-surface/make_cfd_surface.py <ID> <input.stl> <landmarks.json> models/<ID>/1_surface <DATE> --png
   ```

   - Twigs with mean radius below 0.75 mm are pruned, as are short stubs.
   - Every vessel within 45 mm (plus a 6 mm margin) of the three hubs is kept.
   - Each cut is perpendicular and as circular as possible. Inlets are cut 3 mm inside the segmentation's flat end.
   - Extensions are 5 diameters for inlets and 3 for outlets. Openings below 1.2 mm, and the holes left by pruned twigs, are closed flat.
   - Non-manifold edges left by the slices are repaired with pymeshlab.
   - Ring frame, then a 0.4 mm remesh.
   - **Outlet names come from the nearest hub along the vessel:** the basilar tip gives PCA; an ICA terminus gives ACA (within 10 mm of the midline) or MCA.

   Writes:
   - `<ID>_surface-remesh_<DATE>.stl`
   - `<ID>_openings_<DATE>.json`
   - `<ID>_surface-remesh_preview_<DATE>.png`
3. **Volume mesh**, as D2_A round 4:
   - `tools/volume-mesh/gmsh_mesh.py <ID> <surface.stl> models/<ID>/2_volume-mesh/<ID>_volume-mesh_gmsh-poly-ready_<DATE> --local-repair`. This is a clean 0.4 mm surface with self-intersections refilled locally. Delete the `.bdf`; it is not used.
   - `tools/fluent-meshing/make_zoned_stl.py <clean.stl> <openings.json> <zones.stl>`
   - `tools/fluent-meshing/watertight_mesh.py <zones.stl> <out.msh.h5> --layers 3 --min 0.45 --max 1.2 --curv 24` (mcp venv, one Fluent session). Then `check_mesh.py`.
4. **Fluent setup:** `tools/fluent-setup/setup_steady_cow.py` with `--profile parabolic`, as round 4.

## Differences from D1/D2 (state them in the report)

- **Skeleton pitch:** 0.3 mm instead of 0.4 mm, so thin communicating arteries stay connected. The minimum outlet radius on the skeleton was lowered to 0.6 mm (0.75 at 0.4 mm).
- **Frame:** if the source's anterior is +y, the frame is turned 180° about z, so the basilar tip is always at +y. The JSON records it (`x_flipped_to_put_basilar_posterior`).
- **No vertebral arteries:** the basilar is the inlet.

## Status per model (06/11/2026)

- **H2** (58 y): surface, openings and mesh done with this tool; see `models/H2/1_surface/NOTES.md`.
- **H1** (68 y): **not usable with scripts**. After pruning, only the inlet trunks and one anterior vessel are thicker than 0.6 mm. The rest of the tree is one-voxel ribbons, so the crop gives one outlet. H1 needs a new segmentation or a new healthy case (`models/H1/1_surface/NOTES.md`).
