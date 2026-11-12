# H2 — healthy model, 58-year-old MRA

## Current files (12/11/2026)
| Step | File | What it is |
|---|---|---|
| segmentation | `0_input/H2_segmentation_binary_20261029.stl` | the binary segmentation surface as supplied (not modified) |
| surface-remesh | `1_surface/H2_surface-remesh_20261112.stl` + `H2_openings_20261112.json` (+ `_preview_` png) | CFD surface (details below) |
| | `1_surface/H2_landmarks_20261106.json` | ring hubs and inlet ends, source frame (used by `make_cfd_surface.py`) |
| volume-mesh | `2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers_20261112.msh.h5` | Fluent mesh used for CFD |
| | `2_volume-mesh/H2_volume-mesh_gmsh-poly-ready_20261112.stl` (+ report), `H2_volume-mesh_zones_20261112.stl` | intermediate surfaces of the meshing chain |
| fluent-setup | `3_fluent-setup/` | round-4 steady run (see below) |
| results | `4_results/` | |

**The CFD surface.** One closed piece, 71,946 faces, 4.73 mL. It is in the ring frame: origin at the centroid of the two ICA termini and the basilar tip, ring in the x-y plane, +z superior. The JSON gives the transform from the source frame.
- **Openings:** 3 inlets (ICA_L, ICA_R, BA) and 6 outlets (ACA_1, ACA_2, MCA_L_1, MCA_R_1, PCA_L_1, PCA_R_1), with flat caps and straight extensions (5 D for inlets, 3 D for outlets, as D1/D2).
- **Loops:** only the circle itself and the left posterior loop through the PCom.

**The mesh.** 240,649 tetrahedra with 3 prism layers (0.45-1.2 mm). Minimum orthogonal quality 0.104, maximum aspect ratio 31.
- **Run it on tetrahedra, without `--poly`.** The polyhedra conversion lowers the quality to 0.017 (438,775 cells). This is the one set-up difference from D1/D2.

Older versions are in `archive/superseded/H2/`, with the full notes of every step (`NOTES_history.md`). They are kept for traceability only; do not use them.

## Data provenance
- **Source:** a 58-year-old time-of-flight MRA case supplied by the model owner (Natalia) on 29/10/2026, from the shared `willis/cow` folder. The files carry the prefix `topcow_mr_sano2`, which suggests the TopCoW challenge data. **Not yet verified:** the exact dataset, its licence and the citation (Natalia is checking; the paper has a placeholder).
- **Healthy control:** confirmed by the model owner (STATUS, 31/10/2026). There is no independent check, and TopCoW includes stroke-centre cohorts, so state this in the report.
- **Input:** only the binary segmentation surface was supplied; the image volume was not. The owner had already thickened the communicating arteries slightly, to join two blocks of the segmentation. That change is not quantified; mention it in the report.
- **Replaced case:** an earlier 57-year-old case was withdrawn (CoW in two blocks, very thin communicating arteries).
- **No patient identifiers** are kept in the repository.

## What was done (06-12/11/2026)
1. **Surface by script** (`tools/healthy-surface/make_cfd_surface.py`, 06-07/11). The D1/D2 recipe:
   - crop at 45 mm from the ring, flat perpendicular cuts at round sections, straight extensions, ring frame, 0.4 mm remesh;
   - a clean-up that breaks loops of touching vessels, removes side branches and erases and fills thin sheets and narrow gaps.

   Result: 3 inlets and 6 outlets. Two thin outlets were dropped: MCA_L_2 (1.4 mm) and a PCA_R side branch.
2. **First hand edit by the team** (Meshmixer, 12/11). It left two holes, five caps no longer flat and three narrowed outlets (MCA_R pinched to 16 % of its area). `fix_edited_surface.py` closed the holes, restored those outlet ends from the pre-edit surface and rebuilt every extension and cap.
3. **Smooth rebuild** (`smooth_rebuild.py`, 12/11). Bitten segments and ragged necks near some outlets were filled and flaps trimmed. It works on an implicit (signed-distance) surface combined with tubes along the centrelines.
4. **Second hand edit by the team** (12/11). Remeshed, and touching vessels separated by hand (narrowest gap kept: 0.48 mm).
5. **Final pass** (12/11):
   - **False A2 bridge cut** (`cut_bridge.py`): a 2.4 mm link where the two A2s touch about 25 mm from the ICA termini. The AComm, at about 14 mm, is kept.
   - **Calibre smoothed along every vessel** (`smooth_rebuild.py --sigma 0.2 --fill 0.95 --trim 1.15 --trim-add 0.15 --window 5`). The wall is held within 0.95-1.15 times the radius median-filtered over ±5 mm, and the extension radius enters the same filter, so each vessel blends into its extension. Separations stay open, caps are re-cut flat at the same planes, then a 0.4 mm remesh.
6. **Mesh** (round-4 chain):
   - `gmsh_mesh.py --local-repair`;
   - `make_zoned_stl.py` (caps within 0.1-2.3 % of the JSON);
   - `watertight_mesh.py --layers 3 --min 0.45 --max 1.2 --curv 24`.

**Geometry changes to state in the report:**
- crop and extensions as in D1/D2;
- the owner's thickening of the communicating arteries;
- the two dropped thin outlets;
- the A2 bridge removed;
- the calibre smoothed (lumen within -5 / +15 % of the local median radius).

## Fluent set-up (round 4, same as D1/D2 except no polyhedra)
From the repo root, with the Python that has PyFluent (mcp/.venv). One Fluent session at a time (Student licence).

```bash
python tools/fluent-setup/setup_steady_cow.py H2 models/H2/2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers_20261112.msh.h5 models/H2/1_surface/H2_openings_20261112.json models/H2/3_fluent-setup --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_20261112
```

The model is steady, laminar, Carreau, rigid wall. The inflow is 9.9 mL/s split by inlet area, with parabolic profiles; outlets are at 0 Pa.

## First run (12/11/2026, preliminary)
`3_fluent-setup/H2_fluent-setup_summary_preliminary-round4_20261112.json` (+ transcript; case and data are not in git, regenerate with the command above).
- **Run:** converged in 106 iterations, mass imbalance 2e-9 kg/s.
- **Inflow split by area:** BA 20 %, ICA_L 37 %, ICA_R 43 %.
- **Wall:** WSS mean / maximum 4.69 / 56.3 Pa; mean static pressure 990 Pa.
- **Outlet split ACA / MCA / PCA: 32.9 / 33.2 / 33.9 %.** Not comparable with D1/D2 (MCA 52-63 %) or with healthy values (about 50 %). H2 keeps a single MCA outlet per side, about 2 mm each: the other MCA branches were dropped when the surface was made. With 0 Pa outlets the flow goes to the larger ACA and PCA outlets.
- **Next:** restore the MCA branches (the first scripted surface in the archive had 8 outlets, including MCA_L_2), or prescribe the outlet split.

**Bifurcations** (same tools as D1/D2; the MCA bifurcations are outside the model):
- angles: `4_results/H2_results_bifurcation-angles_20261112.json`, figure `results/comparison/fig_centrelines_H2_20261112.png`;
- wall metrics: `results/comparison/roi_metrics_H2_preliminary-round4_20261112.json`;
- flows: `4_results/H2_results_bifurcation-flow_preliminary-round4_20261112.json`. None passes the 10 % flow check, so they are not used;
- wall fields: `4_results/H2_results_wall-fields_preliminary-round4_20261112.npz`.

| Bifurcation | Angle (deg) | Mean WSS (Pa) | p99 | WSS / parent |
|---|---|---|---|---|
| ICA end L | 137 | 5.28 | 12.7 | 1.04 |
| ICA end R | 133 | 7.23 | 18.2 | 1.16 |
| basilar tip | 149 | 2.45 | 3.2 | 0.93 |
