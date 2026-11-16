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

## Clean-up options (added 06/11/2026; default on)

These replace the manual Meshmixer erase-and-fill.

- **Loops outside the ring:** vessels that touch in the segmentation form closed loops. Each cycle of at least 10 mm whose nodes are all more than 20 mm from the hubs loses its thinnest segment (`break_extra_loops`).
- **Side branches:** dead-end branches with no outlet cut are removed, not closed flat (`prune_side_branches`; `--keep-side-branches` gives the D1/D2 behaviour).
- **Grouping of cut points:** frontier points are grouped by distance along the skeleton (6 mm), not straight-line distance, so touching vessels such as the two A2s get one cut each. A cut whose section is not round (area ratio outside 0.75-1.3) moves upstream in 3 mm steps (`refine_retry`).
- **Thin sheets** (ribbons, webs between vessels): `--sheet 0.6` finds faces whose wall-to-wall thickness, from a ray cast inward, is below 0.6 mm. They are replaced with the flat patches.
- **Erase and fill:** the flat patches plus one ring of faces are deleted, the holes closed, and only the new vertices faired (Laplacian, 60 steps).
- **Smooth joints:** Taubin smoothing (`--joint-smooth 30`) from 2 radii inside the vessel to 1 radius along each extension. Caps are untouched, so the opening areas stay exact.
- **Extensions protected:** the straight extensions and their caps are never erased, so each cap keeps its area within 1-4 %. An earlier version without this protection lost 21 % of a PCA cap.
- **Final pass** (`final_cleanup`, 2 rounds) on the finished surface erases and fills two kinds of defect (caps protected): walls thinner than 0.6 mm, and gaps narrower than 0.3 mm to another part of the surface (a ray cast outward). Vessels pressed against each other, or against an extension, otherwise give one degenerate cell after Fluent's polyhedra conversion.
- **Self-intersections** (`fix_self_intersections`): faces within 1.2 mm of any self-intersection are erased and filled (up to 3 rounds); `gmsh_mesh.py --local-repair` removes what is left.
- `--r-out`: minimum skeleton radius for a frontier vessel to become an outlet (H2: 0.7).
- **Run time:** about 5 min for H2; the ray casting takes most of it.

## Differences from D1/D2 (state them in the report)

- **Skeleton pitch:** 0.3 mm instead of 0.4 mm, so thin communicating arteries stay connected. The minimum outlet radius on the skeleton was lowered to 0.6 mm (0.75 at 0.4 mm).
- **Frame:** if the source's anterior is +y, the frame is turned 180° about z, so the basilar tip is always at +y. The JSON records it (`x_flipped_to_put_basilar_posterior`).
- **No vertebral arteries:** the basilar is the inlet.

## Status per model (06/11/2026)

- **H2** (58 y): surface, openings and mesh done with this tool; see `models/H2/1_surface/NOTES.md`.
- **H1** (68 y): **not usable with scripts**. After pruning, only the inlet trunks and one anterior vessel are thicker than 0.6 mm. The rest of the tree is one-voxel ribbons, so the crop gives one outlet. H1 needs a new segmentation or a new healthy case (`models/H1/1_surface/NOTES.md`).

## After a hand edit (added 12/11/2026)
`fix_edited_surface.py <edited.stl> <openings_before.json> <out.stl> <out_openings.json> --reference <surface_before.stl>`. It:
- closes holes;
- restores outlets the edit narrowed by more than 10 % near their root (boolean union with the pre-edit surface there);
- rebuilds every straight extension and flat cap at the original plane;
- erases and fills thin walls, gaps and self-intersections without cutting off thin vessels;
- rewrites the openings JSON.

Used for H2 on 12/11/2026 (models/H2/1_surface/NOTES.md). About 10 min.
- `smooth_rebuild.py ... --fill 1 --trim 1 --trim-add 0 --window 4 --r-smooth 2 --sigma 0.2` rebuilds the **whole** surface as tubes from the centrelines (field = tube field), with the radius smoothed along each vessel; removes calibre jumps (H1, 15/11/2026).
- `segment_mra.py ... --low 0.20 --low-box x0 x1 y0 y1 z0 z1` adds, inside a world-mm box, the branches fainter than `--thr` that the largest-component step drops (H1's right M2s, 16/11/2026; see the docstring for the three rules).
- Restoring a missing bifurcation on an existing CFD surface (H1 and H2 right MCA, 16/11/2026): cut the old straight extension out with a cylinder boolean, then `restore_branch.py` once per daughter (start on the parent before the fork), then `smooth_rebuild.py`.
- `calibre_profile.py <surface.stl> [...] [--tol 0.25] [--png out.png]` reports calibre jumps along every vessel (points more than 25 % off the local median) and plots the diameter along the longest vessels.
- `smooth_rebuild.py <in.stl> <openings.json> <out.stl> <out_openings.json> --sigma 0.2 --trim 1.3` rebuilds the whole surface as a smooth implicit surface. It fills bites and necks, trims flaps, keeps flat caps at the same planes, and finishes with a 0.4 mm remesh (H2, 12/11/2026, about 5 min).
- `fill_dents.py --report-only` lists dents along the vessels (wall closer to the centreline than the vessel's median radius).
- `cut_bridge.py <in.stl> <out.stl> --at X Y Z` cuts a false link between two touching vessels (the skeleton link between two junctions nearest the point) and closes both walls (H2 A2s, 12/11/2026).
- `restore_branch.py <in.stl> <openings.json> <segmentation.stl> <out.stl> <out_openings.json> --name outlet_X --start X Y Z --cut X Y Z [--clear R]` rebuilds a closed, thinned or dropped branch from the segmentation (skeleton centreline, running-median section diameter) and opens it as a new outlet with a 3 D extension. Run `smooth_rebuild.py` on the result to blend the joint and cut the caps flat (H2 MCA_L_2, 13/11/2026).
- `recut_region.py <in.stl> <openings.json> <out.stl> <out_openings.json> --box xmin xmax ymin ymax zmin zmax --outlet NAME X Y Z NX NY NZ D [--drop NAME ...]` removes a box region and reopens the vessels that cross it as new outlets with 3 D extensions; run `smooth_rebuild.py` after it (H2 A2 split, 14/11/2026).
- `smooth_rebuild.py` options added 12/11/2026:
  - exact wall distance near the wall, so thin gaps stay open;
  - `--trim-add`.

  H2 CFD surface: `--sigma 0.2 --fill 0.95 --trim 1.15 --trim-add 0.15 --window 5`.
