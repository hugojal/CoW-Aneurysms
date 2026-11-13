# H2 surface — current: `H2_surface-remesh_20261113.stl` + `H2_openings_20261113.json`

How it was made and the provenance: `../README.md`. Full notes of every earlier version and of each tool run: `archive/superseded/H2/1_surface/NOTES_history.md` (the 12/11 surface is the last one there).

**13/11/2026: second left M2 restored as `outlet_MCA_L_2`.**
- **Why:** the 12/11 run sent only 33 % of the flow to the MCAs, against 52-63 % in D1/D2. The scripted surface had kept one MCA outlet per side.
- **The branch:** the second left M2 (the superior trunk of the left MCA bifurcation, about 15 mm from the ICA terminus) was still in the surface but closed. It ended about 36 mm along the path from the hub, and its distal 8 mm were 25 % narrower than in the segmentation.
- **The fix:** `tools/healthy-surface/restore_branch.py --start 30 -9.3 -1.8 --cut 42.4 -11.3 3.4 --clear 2.4`.
  - Centreline from the segmentation skeleton.
  - Calibre = running median (±3 mm) of the segmentation's section diameter: 1.9-2.2 mm, 1.91 mm at the cut. The cut is 34 mm along the path from the ICA terminus.
  - The old closed stump beyond the cut was removed, and a straight extension of 3 D added.
- **Then the final pass of 12/11 was run again** (`smooth_rebuild.py --sigma 0.2 --fill 0.95 --trim 1.15 --trim-add 0.15 --window 5`).
  - It blends the joint and cuts every cap flat at the same planes.
  - This second pass changed the other opening areas by -6.6 to +5.1 %. PCA_L changed most (2.97 to 2.77 mm²), then ACA_2 (1.50 to 1.57 mm²); the others changed by 1-3.5 %.
- **Right MCA: nothing to restore.** Its only side branch within 45 mm is about 1.0 mm in the segmentation, which is below the 1.2 mm outlet rule, and it rejoins the trunk (two touching branches). MCA_R stays one outlet.

**Checks (13/11/2026):**
- 72,100 faces, 4.74 mL, watertight, one piece, no self-intersections.
- Narrowest gap between vessels 0.55 mm; no new gap near the new branch.
- Only two loops: the ring (130 mm) and the left PCom loop (50 mm).

| Opening | Area (mm²) | D (mm) | Straight extension (mm) |
|---|---|---|---|
| BA | 9.39 | 3.46 | 16.7 |
| ICA_L | 17.30 | 4.69 | 22.3 |
| ICA_R | 20.73 | 5.14 | 25.0 |
| ACA_1 | 6.92 | 2.97 | 7.9 |
| ACA_2 | 1.57 | 1.42 | 3.7 |
| MCA_L_1 | 2.93 | 1.93 | 5.5 |
| **MCA_L_2** (new) | 2.75 | 1.87 | 5.7 |
| MCA_R_1 | 2.93 | 1.93 | 5.3 |
| PCA_L_1 | 2.77 | 1.88 | 5.7 |
| PCA_R_1 | 4.28 | 2.33 | 6.9 |

`H2_landmarks_20261106.json`: ring hubs and inlet ends in the source frame (input of `make_cfd_surface.py`).
