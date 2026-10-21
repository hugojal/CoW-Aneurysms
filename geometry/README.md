# geometry — map

Six models in the plan ([docs/08](../docs/08-model-matrix-and-aneurysm-removal.md)): H1, H2 (healthy), D1_A, D2_A (diseased, with aneurysm), D1_R, D2_R (diseased, aneurysm removed). D1 = IntrA AN208, D2 = IntrA AN213. Updated 20/10/2026.

| Folder | Contents | Status |
|---|---|---|
| `meshmixer/` | The team's repaired files (holes closed), input of the processing. Do not edit | done |
| `meshmixer_processed/` | **D1_A, D2_A**: cropped, aligned, remeshed, zone STLs, JSON, README, scripts | done |
| `aneurysm_removal/` | **D1_R, D2_R**: aids for Meshmixer, script candidate, `final_meshmixer/` inbox, `processed/` outputs | candidates done, Meshmixer fill pending |
| `healthy/` | **H1, H2**: `raw/` (downloaded MRA or labels), `repaired/`, `processed/` (same recipe and frame as the diseased models) | not started |
| `_superseded/` | First-pass extractions of 19/10/2026, kept for traceability | do not use |

Rules: units mm; common ring frame (see `meshmixer_processed/README.md`); opening names `inlet_ICA_L/R`, `inlet_BA`, `outlet_ACA_n`, `outlet_MCA_L/R_n`, `outlet_PCA_L/R_n`, `wall`; dated file names; never overwrite a file, add a new date. Volume meshes go to `../mesh/<ID>/`, runs to `../sim/<ID>/`, results to `../results/<ID>/` and cross-model comparisons to `../results/comparison/`.
