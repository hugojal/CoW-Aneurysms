# aneurysm-removal (tools)

Makes the **R** (aneurysm removed) models D1_R and D2_R. Plan and method: [../../docs/08-model-matrix-and-aneurysm-removal.md](../../docs/08-model-matrix-and-aneurysm-removal.md). Written 20/10/2026.

Files for each R model live in `models/<ID>_R/`:

| Where | What |
|---|---|
| `0_aneurysm-removal/<ID>_R_dome-removed-with-hole.stl` | model with the dome deleted and an open neck: **import this in Meshmixer** |
| `0_aneurysm-removal/<ID>_R_dome-selection.stl`, `..._neck-markers.csv` | visual references |
| `0_aneurysm-removal/<ID>_R_filled-raw_script_20261020.stl` | script-made fill (the R model used for now) |
| `1_surface/<ID>_R_surface-remesh_<variant>_<date>.stl`, `<ID>_R_zones_<variant>_<date>/`, `..._report.json` | finished R surface (remeshed, aligned, zones) |

Scripts here: `make_removal_aids.py` (makes the dome selection, hole model and script fill; needs raw IntrA) and `finish_removed.py`.

## Sizes of what is removed (expert labels, 20/10/2026)

| Case | Dome area | Volume removed by the script candidate |
|---|---|---|
| AN208 (D1), ICA terminus | 44.4 mm² (667 faces) | 0.033 mL |
| AN213 (D2), MCA bifurcation | 92.2 mm² (1,307 faces) | 0.094 mL |

## Steps

1. Import `models/<ID>_R/0_aneurysm-removal/<ID>_R_dome-removed-with-hole.stl` in Meshmixer. It is in mm, in the common ring frame, and has an open neck where the dome was.
2. Fill the neck: Select tool around the hole, expand 2–3 rings, Edit > Erase & Fill, type Smooth, Bulge 0. Inspector to confirm it is closed. Nothing else is edited. (Details and cautions in docs/08, section 4.)
3. Export a binary STL (mm) to `models/<ID>_R/0_aneurysm-removal/<ID>_R_filled-raw_meshmixer_YYYYMMDD.stl`.
4. Finish it (or ask the agent to):
   ```bash
   python tools/aneurysm-removal/finish_removed.py AN208 models/D1_R/0_aneurysm-removal/D1_R_filled-raw_meshmixer_YYYYMMDD.stl models/D1_R/1_surface meshmixer-fill_YYYYMMDD
   ```
   Needs the packages in `requirements.txt` plus `rtree`.
5. Check the new `..._report.json` in `1_surface/`: `watertight` true, `all_caps_found` true, `registration_residual_median_mm` below 0.05.

## Notes
- Meshmixer shifted the earlier models in z when exporting; `finish_removed.py` registers the file back to the reference frame by point-to-surface matching, so shifting is fine, but **do not rotate or scale** it.
- The dome labels come from the IntrA expert annotation (not from us), so cite IntrA (Yang et al., CVPR 2020) for them.
- Everything here is derived data from IntrA (research use, no licence stated in the repo): do not redistribute.
