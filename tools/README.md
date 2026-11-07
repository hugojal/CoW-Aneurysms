# tools — scripts that make the files in `models/`

Install once (Python 3.11 or newer, from the repo root):
```bash
python -m venv --system-site-packages .venv
.venv/Scripts/pip install -r requirements.txt     # Windows; on Linux/macOS use .venv/bin/pip
```
Other programs used by hand: **Meshmixer** (surface repair, optional neck fill), **MeshLab** (inspection), **3D Slicer** (healthy segmentation to STL), **Ansys Fluent** with Fluent Meshing (volume mesh and solver), **ParaView** (post-processing). Gmsh is installed but not used for the volume mesh (see [docs/STATUS.md](../docs/STATUS.md)).

| Folder | Step it serves | Use |
|---|---|---|
| `surface-remesh/` | `surface-remesh` | Recipe and scripts that made the D*_A surfaces (provenance; read its README for the recipe, apply the same one to H1, H2). `reopen_branch.py` reopens a branch the pipeline closed flat and makes it an outlet with a 3-diameter extension (used for D2's second A2, docs/10 I-9) |
| `aneurysm-removal/` | `aneurysm-removal` | `make_removal_aids.py` (needs raw IntrA, not in the repo) and `finish_removed.py` (registers, remeshes, splits zones) |
| `healthy-surface/` | `surface-remesh` (H1, H2) | D1/D2 recipe for the healthy models (crop 45 mm, flat cuts, extensions, ring frame, 0.4 mm remesh) with landmarks from a JSON file, plus the clean-up that replaces the Meshmixer erase-and-fill. The clean-up breaks extra loops, removes side branches, and erases and fills thin sheets, narrow gaps and self-intersections; caps are protected and joints smoothed. Made H2 on 07/11/2026; see its README |
| `H2-processing/` | `surface-remesh` (H2) | Candidate scripts from the H2 owner (centerlines, adaptive remesh, cut). Uncapped; absolute paths still to fix |
| `fluent-setup/` | `fluent-setup` | `setup_steady_cow.py`: headless PyFluent set-up and run of one model (import BDF, name zones from the openings JSON, Carreau, 9.9 mL/s split by area, uniform or `--profile parabolic` inlet (profile files in `BC/profiles/`), 0 Pa outlets, steady). `report_case.py` writes the JSON summary of a saved case. `sample_bifurcations.py` reads a solved case and samples velocity and pressure in front of each apex and the flow in each branch (with a flow-balance check). Needs `ansys-fluent-core` (the venv in `mcp/` of the course folder has it) and Fluent 26.1 |
| `fluent-meshing/` | `volume-mesh` | `make_zoned_stl.py` (cleaned surface to a multi-solid STL with the zone names) and `watertight_mesh.py` (Fluent Meshing Watertight workflow, prism layers and sizes as options, writes `.msh.h5`) and `check_mesh.py` (cell count as written and after the polyhedra conversion, which is what Fluent solves, plus quality). Needs Fluent and `ansys-fluent-core` |
| `postproc/` | `results` | `export_wall_fields.py` (wall geometry, WSS and pressure from a solved case to `.npz`) `analysis_plots.py` (WSS distributions, wall-area fractions, mesh-round comparison) `plot_results.py` (WSS and pressure maps, aneurysm-region close-ups, summary bars into `results/comparison/`), `bifurcation_angles.py` (centrelines from a voxel skeleton; ICA ends, MCA splits and basilar tip found as the points where inlet-to-outlet paths part; angle between daughters, diameters, which daughter the aneurysm points to), `bifurcation_wss.py` (mean WSS within 4 mm of each bifurcation), `roi_metrics.py` (planned ROI metrics: apex ROI of 1.5 parent diameters, relative WSS, WSS gradient, daughters, dome and rebuilt patch, ranking chart), `diagnostic_plots.py` (residual histories, inlet profiles actually used) and `aneurysm_figures.py` (report figures: where each aneurysm is, found automatically and marked with an arrow from its best-visible side; WSS close-ups with the same camera for A and R; simple flow-split and region-WSS charts) |
| `volume-mesh/` | `volume-mesh` | `gmsh_mesh.py`: surface clean-up (micro-edges; `--repair` pymeshfix or `--local-repair` refilling only the self-intersecting faces; the even 0.4 mm surface given to Fluent Meshing) and Gmsh tetrahedra to BDF; use with `setup_steady_cow.py --poly`. `make_volume_mesh.py`: fTetWild tetrahedral mesh to BDF. **Unvalidated fallback**; the agreed route is Fluent Meshing by hand |

Scripts find the repo root from their own location, so run them from anywhere, for example
`python tools/aneurysm-removal/finish_removed.py AN208 <in.stl> models/D1_R/1_surface meshmixer-fill_YYYYMMDD`.
