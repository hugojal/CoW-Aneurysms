# H2 — healthy model, 58-year-old MRA

## Current files (13/11/2026)
| Step | File | What it is |
|---|---|---|
| segmentation | `0_input/H2_segmentation_binary_20261029.stl` | the binary segmentation surface as supplied (not modified) |
| surface-remesh | `1_surface/H2_surface-remesh_20261113.stl` + `H2_openings_20261113.json` (+ `_preview_` png) | CFD surface (details below) |
| | `1_surface/H2_landmarks_20261106.json` | ring hubs and inlet ends, source frame (used by `make_cfd_surface.py`) |
| volume-mesh | `2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers_20261113.msh.h5` | Fluent mesh used for CFD |
| | `2_volume-mesh/H2_volume-mesh_gmsh-poly-ready_20261113.stl` (+ report), `H2_volume-mesh_zones_20261113.stl` | intermediate surfaces of the meshing chain |
| fluent-setup | `3_fluent-setup/` | round-4 steady run of 13/11 (see below) |
| results | `4_results/` | |

**The CFD surface.** One closed piece, 72,100 faces, 4.74 mL. It is in the ring frame: origin at the centroid of the two ICA termini and the basilar tip, ring in the x-y plane, +z superior. The JSON gives the transform from the source frame.
- **Openings:** 3 inlets (ICA_L, ICA_R, BA) and 7 outlets (ACA_1, ACA_2, MCA_L_1, MCA_L_2, MCA_R_1, PCA_L_1, PCA_R_1), with flat caps and straight extensions (5 D for inlets, 3 D for outlets, as D1/D2).
- **Loops:** only the circle itself and the left posterior loop through the PCom.

**The mesh.** 234,980 cells with 3 prism layers (0.45-1.2 mm). Minimum orthogonal quality 0.113, maximum aspect ratio 30.
- **Run it on tetrahedra, without `--poly`.** On the 12/11 mesh the polyhedra conversion lowered the quality to 0.017. This is the one set-up difference from D1/D2.

Older versions are in `archive/superseded/H2/`, with the full notes of every step (`NOTES_history.md`). They are kept for traceability only; do not use them.

## Data provenance
- **Source:** a 58-year-old time-of-flight MRA case supplied by the model owner (Natalia) on 29/10/2026, from the shared `willis/cow` folder. The files carry the prefix `topcow_mr_sano2`, which suggests the TopCoW challenge data. **Not yet verified:** the exact dataset, its licence and the citation (Natalia is checking; the paper has a placeholder).
- **Healthy control:** confirmed by the model owner (STATUS, 31/10/2026). There is no independent check, and TopCoW includes stroke-centre cohorts, so state this in the report.
- **Input:** only the binary segmentation surface was supplied; the image volume was not. The owner had already thickened the communicating arteries slightly, to join two blocks of the segmentation. That change is not quantified; mention it in the report.
- **Replaced case:** an earlier 57-year-old case was withdrawn (CoW in two blocks, very thin communicating arteries).
- **No patient identifiers** are kept in the repository.

## What was done (06-13/11/2026)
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

7. **Second left M2 restored as `outlet_MCA_L_2`** (13/11), after the 12/11 run gave only 33 % of the flow to the MCAs.
   - The branch was in the surface but closed, and its distal part was 25 % narrower than in the segmentation.
   - `restore_branch.py` rebuilt it from the segmentation: skeleton centreline, calibre = running median of the section diameter, about 2 mm. It is cut 34 mm along the path from the ICA terminus (D 1.87 mm) and has a 3 D extension.
   - Then the step-5 `smooth_rebuild.py` pass was run again and the model remeshed (step 6). Opening areas changed by -6.6 to +5.1 %.
   - The right MCA has no branch of 1.2 mm or more to restore (its side branch is about 1.0 mm).

**Geometry changes to state in the report:**
- crop and extensions as in D1/D2;
- the owner's thickening of the communicating arteries;
- the two dropped thin outlets;
- the A2 bridge removed;
- the calibre smoothed (lumen within -5 / +15 % of the local median radius);
- MCA_L_2 rebuilt from the segmentation (13/11).

## Fluent set-up (round 4, same as D1/D2 except no polyhedra)
From the repo root, with the Python that has PyFluent (mcp/.venv). One Fluent session at a time (Student licence).

```bash
python tools/fluent-setup/setup_steady_cow.py H2 models/H2/2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers_20261113.msh.h5 models/H2/1_surface/H2_openings_20261113.json models/H2/3_fluent-setup --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_20261113
```

The model is steady, laminar, Carreau, rigid wall. The inflow is 9.9 mL/s split by inlet area, with parabolic profiles; outlets are at 0 Pa.

## Run (13/11/2026, preliminary)
`3_fluent-setup/H2_fluent-setup_summary_preliminary-round4_20261113.json` (+ transcript; case and data are not in git, regenerate with the command above).
- **Run:** converged in 104 iterations, mass imbalance 5e-10 kg/s.
- **Inflow split by area:** BA 20 %, ICA_L 37 %, ICA_R 44 %.
- **Wall:** WSS mean / maximum 4.37 / 35.0 Pa; mean static pressure 743 Pa.
- **Outlet split ACA / MCA / PCA: 27.9 / 42.6 / 29.5 %** (12/11, without MCA_L_2: 32.9 / 33.2 / 33.9 %).
  - Per outlet (%): ACA_1 20.4, ACA_2 7.5, MCA_L_1 9.7, MCA_L_2 14.3, MCA_R_1 18.6, PCA_L 11.9, PCA_R 17.6.
  - ACA is in the healthy range (24-28 %).
  - MCA is still below healthy (about 50 %) and D1/D2 (52-63 %). The right MCA has a single 1.9 mm outlet with no branch of 1.2 mm or more to restore, and both MCA trunks taper from 3 to 2 mm in the segmentation.
  - **Decided 13/11/2026: reported as a limitation**, with 0 Pa outlets kept and no prescribed split (docs/05 decision 15).

**Bifurcations** (same tools as D1/D2; the right MCA bifurcation is outside the model):
- angles: `4_results/H2_results_bifurcation-angles_20261113.json`, figure `results/comparison/fig_centrelines_H2_20261113.png`;
- wall metrics: `results/comparison/roi_metrics_H2_preliminary-round4_20261113.json`;
- flows: `4_results/H2_results_bifurcation-flow_preliminary-round4_20261113.json`. Only the left MCA split passes the 10 % flow check (34 / 66 % to MCA_L_1 / MCA_L_2);
- wall fields: `4_results/H2_results_wall-fields_preliminary-round4_20261113.npz`.

| Bifurcation | Angle (deg) | Mean WSS (Pa) | p99 | WSS / parent |
|---|---|---|---|---|
| ICA end L | 134 | 5.42 | 12.6 | 1.16 |
| ICA end R | 131 | 7.44 | 18.0 | 1.14 |
| MCA split L | 84 | 6.50 | 15.3 | 1.46 |
| basilar tip | 155 | 2.49 | 3.2 | 0.94 |

**The 12/11 run** (6 outlets, MCA 33 %) is superseded. Its summary, transcript and results are in `archive/superseded/H2/`.
