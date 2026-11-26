# Flow analysis (streamlines, flow to the aneurysm sites, ParaView renders)

Analysis of the six solved steady runs (D1_A, D1_R, D2_A, D2_R round 4; H1, H2 of 16/11/2026). Nothing is solved here. In steady flow, streamlines and pathlines are the same.

## In git
| File | What | Made by |
|---|---|---|
| `flow_paths.json` | per model: share of each inlet's flow reaching each outlet, sac/neck metrics | `tools/postproc/flow_paths.py` |
| `fig_flow_paths_*.png`, `fig_flow_territories_*.png`, `fig_flow_sac_*.png` | streamlines by inlet, territories, neck patch A vs R | `tools/postproc/flow_paths_figures.py` |
| (archived) `fig_flow_sac_detail_*.png` | cut-plane vectors and pathlines in the sacs, matplotlib; replaced by `pv/`, now in `archive/superseded/` | `tools/postproc/flow_sac_detail.py` |
| `sac_frame.json` | sac centre, neck, flow direction and view frame of D1_A, D2_A | `tools/postproc/sac_frame.py` |
| `pv/` | ParaView streamtubes of the six models and sac close-ups (A and R) | `tools/postproc/pv_flow_figures.py` (pvbatch) |
| `site_flow.json`, `fig_site_flow_*.png` | flux through each aneurysm site by inlet, flux hitting the apex, destination | `tools/postproc/site_flow.py` |
| `video/site_flow_d1_*.mp4`, `video/site_flow_d2_*.mp4` (+ stills) | ParaView flow at the D1 and D2 sites in H1, H2, R and A | `tools/postproc/pv_site_video.py` + `site_video_encode.py` |

## Not in git (regenerate)
The solved flow of each model **is** in git in a smaller form for ParaView: `models/<ID>/4_results/paraview/` (docs/13). That folder holds a `.vtu` and the EnSight set below, zipped (`<ID>_ensight_<run>.zip`). The ParaView scripts read those files. The EnSight exports below are only needed to rebuild them or to rerun `flow_paths.py`.

| Folder / file | Size | Command (from the Project folder) |
|---|---|---|
| `volume/<MODEL>.case` (+ `.geo`, `.vel`) | about 430 MB | for each model: `../mcp/.venv/Scripts/python.exe tools/fluent-setup/export_volume_field.py <solved case.cas.h5> results/comparison/flow/volume/<MODEL>` (needs the case **and** data files, Fluent; one session at a time) |
| `streamlines_<MODEL>.npz` | about 165 MB | `../mcp/.venv/Scripts/python.exe tools/postproc/flow_paths.py --models D1_A D1_R D2_A D2_R --seeds 2000`, then `--models H1 H2 --seeds 2500` |
| `video/frames/` | about 150 MB | `"C:/Program Files/ParaView 6.2.0/bin/pvbatch.exe" --force-offscreen-rendering tools/postproc/pv_site_video.py all 50` |

Order: export the volumes, then `flow_paths.py`, `sac_frame.py`, the figures, `site_flow.py`, `pv_flow_figures.py all`, `pv_site_video.py all 50`, and `site_video_encode.py`. The encoder needs `imageio` and `imageio-ffmpeg`. If they are not installed, set `PYLIB` to a folder that has them.

## Caveats
- **Tracers:** the inlet-seeded fractions come from our own tracer, which interpolates the velocity from the 8 nearest mesh nodes. ParaView's stream tracer draws the pictures.
- **Inlet flows:** these are split by inlet area. They set how much flow reaches each site (D1's basilar takes 7 %).
- **D1 site:** the D1 sac lies on the left ICA about 11 mm before the ICA end (docs/05).
- **Videos:** a pulse is released every 25 ms and played 100 times slower. This is transport in steady flow, not a heartbeat.
