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

## CFD-ready surface, 06/11/2026 (branch `healthy/cfd-ready`, Hugo, scripted)
Made from `../0_input/H2_segmentation_binary_20261029.stl` with `tools/healthy-surface/make_cfd_surface.py`, the D1/D2 recipe; see its README. The supplied cut candidate and centrelines above are not used.
- Landmarks: `H2_landmarks_20261106.json` (source frame), found on a 0.3 mm skeleton.
  - ICA termini at (-15.9, -32.4, 16.2) and (13.5, -33.3, 18.0).
  - Basilar tip at (-1.5, -20.4, 10.2).
  - The three inlets are the flat ends of the segmentation at z of about -6 to -8.
  - The basilar is 22 mm long from its end to the tip; its skeleton radius is at least 1.6 mm.
- Communicating arteries on the skeleton:
  - the narrowest skeleton radius on the left ICA-to-basilar path is 0.67 mm, on the right 0.60 mm;
  - the ring is connected.
- Result: `H2_surface-remesh_20261106.stl`.
  - Mesh: 82,374 faces, watertight, one piece, 4.86 mL (source 5.31 mL, uncropped), 5,713 mm², mean edge 0.41 mm.
  - Triangles: 336 have a minimum angle below 10° (median 50°). `gmsh_mesh.py` cleans these at the next step.
  - Openings: `H2_openings_20261106.json`, 3 inlets and 8 outlets.

  | Opening | Equivalent D (mm) |
  |---|---|
  | inlet_ICA_R | 5.09 |
  | inlet_ICA_L | 4.57 |
  | inlet_BA | 3.43 |
  | outlet_ACA_1 | 2.28 |
  | outlet_ACA_2 | 2.01 |
  | outlet_ACA_3 | 1.42 |
  | outlet_MCA_L_1 | 2.00 |
  | outlet_MCA_L_2 | 1.38 |
  | outlet_MCA_R_1 | 1.94 |
  | outlet_PCA_L_1 | 2.05 |
  | outlet_PCA_R_1 | 2.47 |

- Holes and repairs:
  - 31 small holes (pruned twigs and frontier vessels thinner than 1.2 mm) closed flat. H2 is much more branched than D1/D2, which had 5-7.
  - 1 non-manifold edge after the slices, repaired.
- Frame: not flipped (the source already has the ACAs at -y and the basilar tip at +y relative to the termini). The JSON was written before the flip option existed, so it has no `x_flipped_...` key; the value is false.
- Preview: `H2_surface-remesh_preview_20261106.png`.
- To check by eye before results are used:
  - **Outlet names** were assigned automatically by nearest hub.
  - **ACA_3** (1.4 mm, ending below the ring plane) may be a small anterior branch, not an A2.
  - **Right MCA:** one outlet only (M2 1.9 mm). Its other branches at 45 mm are thinner than 1.2 mm and were closed. A loop of two touching right-MCA branches (merged in the segmentation) was kept.
  - **Two cuts were too thin and were closed instead:** one right-posterior cut had a section ratio of 0.24, and the other was also below 1.2 mm.
- Still open from the check above:
  - healthy-control eligibility (TopCoW, "no aneurysm reported");
  - how much the communicating arteries were thickened by the model owner.

## Cleaned surface (current), 06/11/2026 (branch `healthy/cfd-ready`)
`H2_surface-remesh_clean_20261106.stl` + `H2_openings_clean_20261106.json` + `H2_surface-remesh_clean_preview_20261106.png`. Same tool and landmarks, with the clean-up steps (tools/healthy-surface/README.md) and `--r-out 0.7`. It replaces Hugo's request to erase and fill minor artefacts and secondary vessels by hand and to smooth the vessel-to-extension joints.
- Removed by the clean-up:
  - 15 loops of touching vessels outside the ring broken (including the right MCA loop);
  - side branches with no outlet removed instead of closed flat;
  - 2,277 thin-sheet faces (ribbons and webs below 0.6 mm wall to wall) erased and filled;
  - a final pass erased and filled thin walls and narrow gaps below 0.3 mm (639, then 83 faces), at the PCA extensions and the old left-MCA stump;
  - self-intersections near the right PCA erased and filled.
- Joints: Taubin-smoothed between each vessel and its straight extension. Caps protected throughout.
- Result: 74,388 faces, watertight, 4.71 mL. **3 inlets, 6 outlets:**

  | Outlet | Equivalent D (mm) |
  |---|---|
  | ACA_1 | 2.79 |
  | ACA_2 | 1.42 |
  | MCA_L_1 | 2.00 |
  | MCA_R_1 | 1.94 |
  | PCA_L_1 | 2.05 |
  | PCA_R_1 | 2.47 |

  The inlets are unchanged.
- **Compared with the first version above, 2 outlets fewer:**
  - **left MCA:** one outlet now, not two; the 1.4 mm `MCA_L_2` is below `--r-out 0.7`;
  - **right PCA:** the small side branch beside `PCA_R_1` is lost; its cut overlapped the PCA_R_1 slice.
- The two A2s are cut separately. At 45 mm they curve forward and down around the corpus callosum, so both extensions point anterior-inferior. ACA_1 (2.8 mm) may include a short stretch where the A2s touch (section ratio 1.27).

## Hand-edited surface, fixed by script, 12/11/2026
Input: the team's hand edit of `H2_surface-remesh_clean_20261106.stl` (`export_H2_intentado_Arreglar.stl`, 77,871 faces, ASCII; kept locally, not in the repo). Same frame; changes of up to about 1.5 mm in 16 places along the vessels.

Diagnosis:
- Not watertight: two holes (45 and 66 edges) at about (12, 12, 4) mm.
- Five caps no longer flat: BA, ACA_1, PCA_L, PCA_R lost 50-70 % of their flat area; MCA_L had none left.
- Three outlets narrowed near the extension root: MCA_R pinched to 16 % of its area (an artificial stenosis), ACA_1 to 78 %, PCA_R to 89 %.
- No self-intersections and no folds in the input.

Fix with `tools/healthy-surface/fix_edited_surface.py --reference H2_surface-remesh_clean_20261106.stl`:
1. Holes closed.
2. The three narrowed outlets restored from the pre-edit surface: boolean union inside a 2 r cylinder from the cap to 4 mm beyond the root, so material is only added there.
3. All nine extensions cut 0.5 mm beyond their root and rebuilt straight, with flat caps at the original planes.
4. Thin walls, gaps and self-intersections erased and filled (caps protected). A round that would cut off a thin vessel is redone without it; the first version dropped the right PCom this way.

Result `H2_surface-remesh_edited-fixed_20261112.stl` + `H2_openings_edited-fixed_20261112.json`:
- 92,574 faces, watertight, one piece, 4.63 mL.
- Same vessels as the 06/11 surface (no part more than 1.6 mm away); the edits are kept.

| Opening | D (mm) | Before the edit (mm) |
|---|---|---|
| BA | 3.46 | 3.43 |
| ICA_L | 4.58 | 4.57 |
| ICA_R | 5.11 | 5.09 |
| ACA_1 | 2.82 | 2.79 |
| ACA_2 | 1.38 | 1.42 |
| MCA_L_1 | 1.93 | 2.00 |
| MCA_R_1 | 1.93 | 1.94 |
| PCA_L_1 | 1.96 | 2.05 |
| PCA_R_1 | 2.39 | 2.47 |

Caps are fan-triangulated, as straight out of `stage3.finish`. **Not meshed yet**: next is `gmsh_mesh.py --local-repair` and then the round-4 chain (README of tools/healthy-surface).

## Smooth rebuild of the fixed edit, 12/11/2026 (supersedes `*_edited-fixed_20261112`)
The fixed edit was closed and had flat caps, but the team found it not CFD-ready on inspection. It had bitten segments and ragged necks just inside some outlet extensions (upper A2, PCA_R), plus rough, faceted walls.

- **Patching the ends one by one did not work.** Re-cutting the outlets further in kept leaving flaps, and the two touching A2s gave wrong cuts. That script was dropped.
- **Whole-surface rebuild:** `tools/healthy-surface/smooth_rebuild.py --sigma 0.2 --trim 1.3`. It builds a voxel signed distance (0.2 mm, corrected for the voxel offset) and combines it with tubes along the centrelines; each tube's radius is the median-filtered equivalent radius over ±2.5 mm.
  - **Fill:** material is added where the wall dips inside 0.9 r (bites, necks; also along every straight extension). 12 mm³ filled.
  - **Trim:** material is removed where the wall sticks out beyond 1.3 r + 0.3 mm (flaps). 11 mm³ trimmed.
  - **Smooth:** Gaussian smoothing of 0.2 mm.
  - **Caps:** cut flat at the same planes and re-sliced 0.6 mm below to get a sharp rim, then a 0.4 mm remesh.

Result: `H2_surface-remesh_edited-smooth_20261112.stl` + `H2_openings_edited-smooth_20261112.json` (+ preview).
- **Checks:** 72,886 faces, watertight, one piece, 4.74 mL, no self-intersections, no walls thinner than 0.6 mm or gaps narrower than 0.3 mm, minimum edge 0.07 mm. Flat caps, with cap faces within 2-6 % of the lumen section.
- **Openings (D, mm; straight extension, mm):**

| Opening | D | Extension |
|---|---|---|
| BA | 3.55 | 16.7 |
| ICA_L | 4.76 | 22.3 |
| ICA_R | 5.19 | 25.0 |
| ACA_1 | 2.96 | 7.9 |
| ACA_2 | 1.38 | 3.7 |
| MCA_L | 1.97 | 5.5 |
| MCA_R | 1.97 | 5.3 |
| PCA_L | 2.01 | 5.7 |
| PCA_R | 2.40 | 6.9 |

  Inlets are 5 D and outlets 3 D, as in D1/D2; the lumen is 3-8 % wider than before because of the smoothing.
- **Left as it is:** a smooth bulge on MCA_L (about 1.3 r) and some waviness on PCA_L, from the segmentation and the edit. A stronger `--trim` would flatten them, but it would also cut into junctions.
- **Not meshed yet.** Next: `gmsh_mesh.py --local-repair`, then the round-4 chain.

## CFD surface from the team's second hand edit, 12/11/2026 (current)
Input: `H2_surface-remesh_edited-smooth_20261112.stl`, edited by hand and saved over the committed file; the previous version is in git history.
- The edit: remeshed to 51,670 faces; vessels separated around (-16, 15, 6) mm (gap 0.46 mm); 4 self-intersecting faces left.
- Closed, one piece, flat caps.

Steps:
1. **False A2 bridge cut.** `tools/healthy-surface/cut_bridge.py --at 2.0 -24.7 4.3`.
   - What it was: a 2.4 mm link (radius 0.7 mm) joining the two A2s about 25 mm from the ICA termini.
   - Why it is false: the AComm is the link at about 14 mm, inside the ring loop, and it is kept.
   - What the tool does: erases the bridge walls plus 2 rings of faces, closes both A2 walls and smooths the patches.
2. **Smooth calibre.** `smooth_rebuild.py --sigma 0.2 --fill 0.95 --trim 1.15 --trim-add 0.15 --window 5`.
   - The wall is held between 0.95 r and 1.15 r + 0.15 mm, where r is the equivalent radius median-filtered over ±5 mm along each vessel. This evens out bulges (the MCA_L one) and narrowings (PCA_L, PCA_R, ACA_1). 132 mm³ filled, 25 mm³ trimmed.
   - The extension radius enters the same filter, so each vessel blends into its straight extension.
   - The signed distance is exact near the wall, so the hand separations stay open.
   - Caps are re-cut flat at the same planes, then a 0.4 mm remesh.

Result: `H2_surface-remesh_cfd_20261112.stl` + `H2_openings_cfd_20261112.json` (+ preview).
- **Checks:** 71,946 faces, 4.73 mL, watertight, one piece, no self-intersections.
- **Loops:** only the ring (132 mm) and the left posterior loop through the PCom (51 mm).
- **Narrowest gaps between vessels:** 0.48 mm at the hand separation, 0.94 mm between the A2s.

| Opening | Area (mm²) |
|---|---|
| BA | 9.62 |
| ICA_L | 17.55 |
| ICA_R | 20.95 |
| ACA_1 | 7.00 |
| ACA_2 | 1.50 |
| MCA_L | 2.99 |
| MCA_R | 3.00 |
| PCA_L | 2.97 |
| PCA_R | 4.43 |

Extensions are unchanged: 5 D for inlets, 3 D for outlets.

Tried and dropped: rescaling each wall vertex towards a Gaussian-smoothed radius. The per-vertex radius estimate is too noisy, so the gradient barely changed and the volume shrank 2 % per pass.

## Surface of 12/11/2026 (superseded 13/11/2026: MCA_L_2 restored)
`H2_surface-remesh_20261112.stl` + `H2_openings_20261112.json`, made as in models/H2/README.md steps 1-5.

**Checks (12/11/2026):**
- 71,946 faces, 4.73 mL, watertight, one piece, no self-intersections, no wall thinner than 0.6 mm.
- Narrowest gap between vessels 0.48 mm.
- Only two loops: the ring (132 mm) and the left PCom loop (51 mm).

| Opening | Area (mm²) | Straight extension (mm) |
|---|---|---|
| BA | 9.62 | 16.7 |
| ICA_L | 17.55 | 22.3 |
| ICA_R | 20.95 | 25.0 |
| ACA_1 | 7.00 | 7.9 |
| ACA_2 | 1.50 | 3.7 |
| MCA_L_1 | 2.99 | 5.5 |
| MCA_R_1 | 3.00 | 5.3 |
| PCA_L_1 | 2.97 | 5.7 |
| PCA_R_1 | 4.43 | 6.9 |

`H2_landmarks_20261106.json`: ring hubs and inlet ends in the source frame (input of `make_cfd_surface.py`).
