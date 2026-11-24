# 13 · Opening the simulations in ParaView and recording videos

Every model has its solved flow in `models/<ID>/4_results/paraview/`. These are plain ParaView files and need no Fluent. Tested with ParaView 6.2.

| File | What it holds | Open as |
|---|---|---|
| `<ID>_flow-volume_<run>.vtu` | The whole fluid volume (Fluent polyhedral cells). Point array **`Velocity`** (vector, m/s). Coordinates are in metres. | volume: streamlines, slices, glyphs |
| `<ID>_wall_<run>.vtp` | The vessel wall. Cell arrays **`WSS`** (Pa) and `Pressure` (Pa, static, relative to the 0 Pa outlets). Same frame as the volume. | wall colour maps, a translucent vessel outline |
| `<ID>_ensight_<run>.zip` | **The Fluent EnSight export itself** (`<ID>.encas`, `.case`, `.geo`, `.vel`; node `Velocity`). Unzip it so all four files sit in one folder, then *File → Open* `<ID>.encas` (reader "EnSight"). The zip keeps the files under the 50 MB limit (D1/D2 30-32 MB, H1/H2 3 MB). It holds the same field as the `.vtu`, so use either one. | as Fluent wrote it |
| `<ID>_seed-points.vtp` | Labelled points for placing seeds. The point array `Label` is a number; the field array `LabelNames` gives the names (see the table below). | where to put the stream-tracer seeds |

The runs are the ones in the reports: D1_A, D1_R, D2_A and D2_R round 4 (01/11/2026); H1 tube-rebuild mca-split and H2 mca-split (16/11/2026). They are steady. In steady flow, streamlines and pathlines are the same, so a video shows how fluid is carried along, not a heartbeat.

## Seed points (`Label` value → place)
| Model | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| H1, H2 | inlet BA | inlet ICA L | inlet ICA R | left ICA end (D1 site) | right MCA split (D2 site) | – | – |
| D1_A, D1_R | inlet BA | inlet ICA R | inlet ICA L | left ICA end | right MCA split | D1 aneurysm neck | D1 sac centre |
| D2_A, D2_R | inlet ICA R | inlet ICA L | inlet BA | left ICA end | right MCA split | D2 aneurysm neck | D2 sac centre |

File sizes: D1/D2 volumes 43–45 MB each (polyhedral meshes), H1/H2 volumes 3–4 MB (tetrahedral), walls 1–3 MB.

Each inlet point sits 1 mm inside its inlet. The exact names are in `LabelNames`: open the file and look in the *Information* panel, or in the spreadsheet view. D1's sac lies on the left ICA about 11 mm before the ICA end, not at the bifurcation (docs/05). The R models keep the A model's neck and sac points, so A and R can be seeded at the same place.

## Streamlines (GUI)
1. *File → Open* the `.vtu` (or the unzipped `<ID>.encas`) and the `.vtp` wall. Click *Apply*. With the `.encas`, add *Merge Blocks* before the stream tracer.
2. Wall: set *Opacity* 0.15 and *Solid Color* light grey. This gives the translucent vessel.
3. Select the `.vtu`, then *Filters → Stream Tracer*:
   - *Vectors* = `Velocity`;
   - *Seed Type* = **Point Cloud**;
   - *Center* = a point from the seed table (to read a point's coordinates, select the seed file and open the spreadsheet view);
   - *Radius* = about 0.8 of the vessel radius (0.0012 m for an ICA, 0.001 m for an MCA);
   - *Number Of Points* 300-700;
   - *Integration Direction* FORWARD (BOTH at an aneurysm neck);
   - *Maximum Streamline Length* 0.05 m.
4. *Filters → Tube* on the stream tracer. Set *Radius* to 5e-05 m (close-ups) or 9e-05 m (whole model).
5. Colour the tubes by `Velocity` *Magnitude*, preset **Turbo**, range 0–0.6 m/s. Use the same range in every model so they can be compared.

## Recording a video
**Simplest: turn the camera.** Set up the streamlines, then *View → Animation View*: add a *Camera* track ("Orbit"), set the number of frames (e.g. 120), and use *File → Save Animation* (`.avi`, or PNG frames).

**Flow moving along the streamlines** (what our videos show):
1. On the stream tracer, add *Filters → Calculator*:
   - *Result Array Name* = `phase`;
   - *Expression* = `mod(t - IntegrationTime, 0.025)`.
   If `mod` is not accepted, use *Python Calculator* with `numpy.mod(t - inputs[0].PointData['IntegrationTime'], 0.025)`.
2. *Filters → Clip*: *Clip Type* Scalar, *Scalars* `phase`, *Value* 0.006, *Invert* on. This keeps short streaks: a pulse released every 25 ms, each streak 6 ms long.
3. *Extract Surface → Tube* on the clip, coloured by speed.
4. In the *Animation View*, add a *Python* track (or drive `t` through a script) so that `t` runs from 0 to 0.025 s over the frames. Save the animation.

The scripted version is `tools/postproc/pv_site_video.py`. It reads these files itself:

```
"C:/Program Files/ParaView 6.2.0/bin/pvbatch.exe" --force-offscreen-rendering tools/postproc/pv_site_video.py all 50
python tools/postproc/site_video_encode.py
```

The first command writes PNG frames per site and model to `results/comparison/flow/video/frames/`. The second tiles them 2 × 2 and writes the MP4 (it needs `imageio` + `imageio-ffmpeg`). `tools/postproc/pv_flow_figures.py all` makes the still renders of all six models and the sac close-ups.

## Other useful views
- **Velocity on a plane:** *Slice* the `.vtu` (normal across the vessel or through the sac), coloured by speed. Add *Glyph* (Arrow, orientation `Velocity`) for vectors.
- **WSS on the wall:** colour the `.vtp` by `WSS`. These are cell values; apply *Cell Data to Point Data* first for smooth shading.
- **Slow regions:** *Threshold* the `.vtu` on `Velocity` magnitude below 0.05 m/s.

## How the files are made
`python tools/postproc/export_paraview_files.py` (mcp venv). It reads the git-ignored EnSight export of each solved run (`tools/fluent-setup/export_volume_field.py`) and the wall-field `.npz` in `4_results/`. It writes LZMA-compressed files with 32-bit ids so that each one stays under the 50 MB repository limit (docs/09).
