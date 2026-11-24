# models — one folder per model, one subfolder per step

Six models: **H1, H2** (healthy), **D1_A, D2_A** (diseased, with aneurysm), **D1_R, D2_R** (same diseased anatomies, aneurysm virtually removed). D1 = IntrA AN208 (ICA terminus aneurysm), D2 = IntrA AN213 (MCA bifurcation aneurysm). Plan: [docs/08](../docs/08-model-matrix-and-aneurysm-removal.md). Updated 01/11/2026.

## Where to find a file

```
models/<MODEL>/
  README.md              status of every step for this model
  0_input/               starting surface (A and H models)
  0_aneurysm-removal/    R models only: dome selection, model with the open neck, raw fill
  1_surface/             CFD-ready surface + zone STLs + openings JSON   <- input of meshing
  2_volume-mesh/         volume mesh for Fluent                          <- input of Fluent
  3_fluent-setup/        Fluent case (small files; big ones on the team drive)
  4_results/             tables and figures; paraview/ = solved flow for ParaView (volume .vtu, wall .vtp, seed points; docs/13)
```

Cross-model comparison goes to `../results/comparison/`.

## File names

`<MODEL>_<step>_<variant>_<YYYYMMDD>.<ext>`: the step in the name is the **last step applied** to that file, so the name says where the project is. Examples: `D1_A_surface-remesh_20261020.stl`, `D1_R_surface-remesh_script-fill_20261020.stl`, `D1_A_volume-mesh_fluent-meshing_20261105.msh.h5`. Zone folders are `<MODEL>_zones_<variant>_<date>/` with Fluent's boundary names inside (`inlet_ICA_L`, `inlet_ICA_R`, `inlet_BA`, `outlet_ACA_n`, `outlet_MCA_L/R_n`, `outlet_PCA_L/R_n`, `wall`).

`segmentation` (healthy models, `0_input/`) is its own step before `surface-clean`. Intermediate or unfinished outputs use the variant `candidate` (e.g. `H2_surface-remesh_cut-uncapped_candidate_20261025.stl`); only a file with named zones and a watertight wall counts as the CFD-ready `surface-remesh`. Keep step folders flat (no extra sub-folders except `<MODEL>_zones_<variant>_<date>/`).

Steps (same words as in the commit messages, [docs/09](../docs/09-repo-workflow.md)): `segmentation` → `surface-clean` → `aneurysm-removal` (R only) → `surface-remesh` → `volume-mesh` → `fluent-setup` → `results`.

## Status (25/10/2026)

| Model | surface-clean | aneurysm-removal | surface-remesh | volume-mesh | fluent-setup | results |
|---|---|---|---|---|---|---|
| D1_A | done | – | **done** | round 4 (3 prism layers, about 0.5 M cells) | round 4 run 01/11 (preliminary) | figures |
| D1_R | – | script fill | **done** | round 4 (3 prism layers, about 0.5 M cells) | round 4 run 01/11 (preliminary) | figures |
| D2_A | done | – | **done** | round 4 (3 prism layers, about 0.5 M cells) | round 4 run 01/11 (preliminary) | figures |
| D2_R | – | script fill | **done** | round 4 (3 prism layers, about 0.5 M cells) | round 4 run 01/11 (preliminary) | figures |
| H1 | MRA candidate segmented and surface validated (15/11; review pending) | – | tube rebuild + right MCA split 16/11, 3 inlets + 8 outlets | 247k cells, min OQ 0.110 (16/11) | converged, 165 it. (16/11) | todo |
| H2 | done by script | – | **done** (`*_mca-split_20261116`: hand edits + smooth rebuild + MCA_L_2 restored + A2s split + SCAs removed + right MCA split restored) | **done** (262k tetrahedra, quality 0.12, no poly) | run 16/11 (preliminary; MCA 36.5 %) | metrics (ICA ends, left MCA bifurcation, basilar tip) |

Next for the diseased models: **volume-mesh** in Fluent Meshing ([docs/07](../docs/07-meshing-and-fluent-brief.md)).

## Rules that apply to every file here
Units mm; common ring frame (see [tools/surface-remesh/README.md](../tools/surface-remesh/README.md)); never overwrite a file, add a new date; no patient identifiers; IntrA-derived files are research-use data, keep them in this private repo only.

