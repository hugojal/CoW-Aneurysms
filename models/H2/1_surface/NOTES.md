# H2 surface — current: `H2_surface-remesh_mca-split_20261116.stl` + `H2_openings_mca-split_20261116.json`

**16/11/2026: right MCA bifurcation restored** (docs/10 I-21, `../README.md` run section). The M1 forks at about 45 mm along the path, where the 45 mm cut closed the model; both daughters (1.34 and 0.95 mm sections, 1.7 and 1.58 mm after smoothing) were restored from the binary segmentation with `restore_branch.py` and the surface rebuilt with `smooth_rebuild.py` (same options as 14/11). 69,050 faces, 4.60 mL, watertight, one piece, no self-intersections, 1 calibre jump of 1,451 points (1.76x). Openings (mm2): MCA_R_1 1.43, MCA_R_2 0.73 (D 0.96 mm); others within 0-10 % of 14/11 (PCA_R 3.98 to 4.41). The 14/11 surface is in `archive/superseded/H2/1_surface/`.

## 14/11/2026 version (superseded): `H2_surface-remesh_sca-removed_20261114.stl`

**14/11/2026 (later): thin vessels beside the P1s removed** (probably the superior cerebellar arteries; not part of the standard CoW). On the right the vessel was fused to the P2; on the left it was the closed stub separated by the team.
- `cut_bridge.py --allow-end --at -9.5 12.5 -1.25 --at -17.0 17.75 6.25 --at 6.25 10.75 -0.5` (right vessel, right dead-end twig, left stub), then `smooth_rebuild.py` (same options).
- **Checks:** 68,090 faces, 4.59 mL, watertight, one piece, no self-intersections. The narrowest gap is 0.84 mm (between the A2s); the posterior gaps of 0.59-0.65 mm are gone. The posterior is basilar, two P1s, the PComs and the P2s only.
- **Openings (mm²):** BA 8.88, ICA_L 16.84, ICA_R 20.18, ACA_1 3.04, ACA_2 2.87, MCA_L_1 2.61, MCA_L_2 2.63, MCA_R_1 2.86, PCA_L 2.74, PCA_R 3.98.
- The A2-split surface of earlier on 14/11 is in `archive/superseded/H2/1_surface/` (same date, no variant).

## 14/11/2026, A2s split (superseded the same day)

**14/11/2026: the two A2s split into their own outlets** (see the anterior check at the end of this file).
- `recut_region.py --box -6 12 -60 -25 -12 25 --outlet outlet_ACA_1 3.2 -25 5.5 0.161 -0.966 0.258 2.05 --outlet outlet_ACA_2 1.0 -25 3.1 0.033 -0.917 0.397 2.05`, then `smooth_rebuild.py` (same options as before).
- **Checks:** 70,570 faces, 4.67 mL, watertight, one piece, no self-intersections. The narrowest gaps are 0.59 mm (left PCom twig) and 0.83 mm (between the A2s).
- **Loops** at 0.2 mm skeleton pitch: the ring and the left PCom loop only. At 0.3 mm, one-voxel bridges across those gaps show up as extra loops.
- **Openings (mm²):** BA 9.13, ICA_L 17.04, ICA_R 20.46, ACA_1 3.09, ACA_2 3.05, MCA_L_1 2.78, MCA_L_2 2.68, MCA_R_1 2.91, PCA_L 2.76, PCA_R 4.13.
- The 13/11 surface (fused A2 outlet) is in `archive/superseded/H2/1_surface/`.

## 13/11/2026 version (superseded)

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

**Anterior check (14/11/2026)**, figure `H2_anterior-check_20261114.png` (segmentation, first scripted surface, current surface; top and side views):
- **Segmentation:** a short, thick AComm (about 2 mm) at the A1 junction. Two A2s then run side by side and touch (webbing and small bridges between them) for about 18 mm before they turn up as the pericallosal arteries. A thin branch goes anterior-inferior from the A2 pair.
- **First scripted surface (06/11):** both A2s cut at 45 mm with their own outlets (ACA_1 2.28 mm and ACA_2 2.01 mm, touching), plus the thin branch (ACA_3 1.42 mm).
- **Current surface:** the clean-up of 06/11 broke the "loop" of the two touching A2 ends. Since then the two A2s converge into **one outlet (ACA_1, D 3.0 mm, about the area of two 2.1 mm A2s)**, and ACA_2 (1.4 mm) is the thin branch, not an A2.
  - The A2s run separately until shortly before the outlet; the team's edit and the bridge cut separated them.
  - So the anterior has an artificial merge of the two A2s (flow joining, not splitting). The AComm is there; the 2D map does not show it because the A2s are fused.
- **Fix to decide:** give each A2 its own outlet again, cut where the two are still apart, with diverging extensions. Then remesh and rerun (I-16).
