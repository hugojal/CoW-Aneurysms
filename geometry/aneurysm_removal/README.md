# aneurysm_removal

Makes the **R** (aneurysm removed) models D1_R and D2_R. Plan and method: [../../docs/08-model-matrix-and-aneurysm-removal.md](../../docs/08-model-matrix-and-aneurysm-removal.md). Written 20/10/2026.

| Folder | What | Who |
|---|---|---|
| `inputs_for_meshmixer/` | `*_dome_removed_with_hole.stl` (import this), `*_dome_selection.stl` (visual reference), `*_neck_markers.csv` | made by `scripts/make_removal_aids.py` |
| `candidate_script/` | Script-made fill for comparison only: `*_filled_raw.stl`, finished `*_removed_candidate_20261020.stl`, zone folders, `preview_removed_candidates.png` | script |
| `final_meshmixer/` | **Put your Meshmixer exports here**, named `IntrA_AN2xx_removed_meshmixer_YYYYMMDD.stl` | you |
| `processed/` | Finished R models (remeshed, aligned, zone STLs, JSON report) | `scripts/finish_removed.py` |
| `scripts/` | The code | |

## Sizes of what is removed (expert labels, 20/10/2026)

| Case | Dome area | Volume removed by the script candidate |
|---|---|---|
| AN208 (D1), ICA terminus | 44.4 mm² (667 faces) | 0.033 mL |
| AN213 (D2), MCA bifurcation | 92.2 mm² (1,307 faces) | 0.094 mL |

## Steps

1. Import `inputs_for_meshmixer/IntrA_AN2xx_dome_removed_with_hole.stl` in Meshmixer. It is in mm, in the common ring frame, and has an open neck where the dome was.
2. Fill the neck: Select tool around the hole, expand 2–3 rings, Edit > Erase & Fill, type Smooth, Bulge 0. Inspector to confirm it is closed. Nothing else is edited. (Details and cautions in docs/08, section 4.)
3. Export a binary STL (mm) to `final_meshmixer/`.
4. Finish it (or ask the agent to):
   ```bash
   python scripts/finish_removed.py AN208 final_meshmixer/IntrA_AN208_removed_meshmixer_YYYYMMDD.stl processed removed_meshmixer_YYYYMMDD
   ```
   Run from a scratch folder, not from a data folder. Needs numpy, scipy, trimesh, pymeshlab, rtree.
5. Check `processed/*_report.json`: `watertight` true, `all_caps_found` true, `registration_residual_median_mm` below 0.05.

## Notes
- Meshmixer shifted the earlier models in z when exporting; `finish_removed.py` registers the file back to the reference frame by point-to-surface matching, so shifting is fine, but **do not rotate or scale** it.
- The dome labels come from the IntrA expert annotation (not from us), so cite IntrA (Yang et al., CVPR 2020) for them.
- Everything here is derived data from IntrA (research use, no licence stated in the repo): do not redistribute.
