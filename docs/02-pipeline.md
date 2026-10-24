# 02 — Pipeline

Seven project steps; practical steps 2–5 expanded below. Each step: input → output → done when.

| # | Step | Input | Output | Done when |
|---|------|-------|--------|-----------|
| 1 | Literature review | [04-literature.md](04-literature.md) | verified refs + parameter sources | every UNVERIFIED item in 04 resolved or dropped |
| 2 | Geometry acquisition | brain CT (downloaded ✓) | `data/` CT + segmentation | CT in `data/`, anonymous metadata noted |
| 3a | Binarise segmentations | `data/` segmentations | binary masks (`data/masks/`) | masks are 0/1, vessel lumen only, CoW ring + proximal stumps present |
| 3b | 3D surface | masks | `models/<ID>/0_input/<ID>_surface-clean_YYYYMMDD.stl` (3D Slicer, Meshmixer) | watertight, smoothed, no spurious branches |
| 3c | Prepare inlets/outlets | STL | STL with flat, perpendicular cuts at all inlets/outlets | each cut has a name (inlet_ICA_L, inlet_ICA_R, inlet_BA, outlet_ACA_L, …) |
| 3d | **Aneurysm removal** (diseased models only) | A model + IntrA expert label | `models/D1_R/`, `models/D2_R/` (`0_aneurysm-removal/`, `1_surface/`) | Meshmixer fill done, checks in [08](08-model-matrix-and-aneurysm-removal.md) §4 pass |
| 4 | Meshing | STL | `models/<ID>/2_volume-mesh/` (IDs: H1, H2, D1_A, D1_R, D2_A, D2_R) | named zones, boundary layer, mesh-independence plan (3 meshes on one model) |
| 5 | Fluent setup + run | mesh + [03-parameters.md](03-parameters.md) | `models/<ID>/3_fluent-setup/` | residuals < 1e-5 and mass balance error < 0.1 %; **identical settings for all six** |
| 6 | Post-processing | solution | `models/<ID>/4_results/` WSS, P, V, flow per ROI (tables + figures) | same metrics in the same ROIs for all six models |
| 7 | Comparison + interpretation | results + 04 | `results/comparison/`, `report/` | the four questions of [08](08-model-matrix-and-aneurysm-removal.md) §2 answered, limitations stated |

## Details
- **3a**: Python (numpy + nibabel/SimpleITK). Threshold >0, check connected components; keep one component.
- **3b**: 3D Slicer → Segment Editor → Export STL; light smoothing only (aggressive smoothing alters WSS).
- **3c**: Extend inlets/outlets with flow extensions ≥ 5 diameters where possible so BCs are not applied at bifurcations.
- **4**: Check `Mesh Scale Info`; scale mm → m. Student licence ≈ 1 M cells, 4 cores.
- **5**: Pressure-based, steady, laminar, SIMPLE/Coupled, second-order. See 03 for BCs.
- **3d**: expert label → Meshmixer fill → `finish_removed.py`; see `tools/aneurysm-removal/README.md` and `skills/aneurysm-removal/SKILL.md`.
- **6**: ROIs are defined in 08 §2 (neck patch on R models, equivalent bifurcations on H models and on the opposite side of R models). Per bifurcation (AComA/A1–A2, ICA terminus, MCA, PComA junction, basilar tip): peak and area-averaged WSS, WSS normalised by the mean over straight arteries, total/static pressure and velocity at the apex, flow in each daughter. No fixed WSS threshold (see 04 §B). Geometry: bifurcation angle, daughter/parent diameter, which daughter has the smaller angle.
- **7**: Interpret against A1 (04): stresses peak on the daughter branch with the smaller angle, and aneurysm bifurcations have wider angles. Report where our results agree or not.

## Where files live
Per model and step: `models/<ID>/<step folder>/`, map and naming in [models/README.md](../models/README.md). The meshing recipe is in [07](07-meshing-and-fluent-brief.md).

## Git
Each step above, done for one model, is one commit on `main` with the message `<MODEL> <step>: ...`; see [09-repo-workflow.md](09-repo-workflow.md).

## Conventions
Name zones consistently from step 3c onward. Record every decision and parameter change in [STATUS.md](STATUS.md).
