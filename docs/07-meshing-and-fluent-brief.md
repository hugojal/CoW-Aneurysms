# 07 — Brief: volume mesh and Fluent set-up

Self-contained brief for whoever meshes and runs a model. Replaces the old segmentation/meshing handoff (19/10/2026). Updated 24/10/2026. Background: [08](08-model-matrix-and-aneurysm-removal.md) (the plan), [03](03-parameters.md) (all parameter values), [09](09-repo-workflow.md) (git rules).

## Where each model stands

| Model | Input for meshing | Ready? |
|---|---|---|
| D1_A, D2_A | `models/<ID>/1_surface/` | **Yes** (surface done) |
| D1_R, D2_R | `models/<ID>/1_surface/` (from the script fill of the neck) | **Yes**; a Meshmixer fill may replace it later |
| H1, H2 | – | No: segmentation, surface and the same remesh recipe in the ring frame are missing (`tools/surface-remesh/README.md`) |

Each `1_surface/` folder holds the full surface STL, a `<ID>_zones_*/` folder (one STL per boundary: `inlet_ICA_L`, `inlet_ICA_R`, `inlet_BA`, `outlet_*`, `wall`; units mm) and the openings JSON (centres, normals, areas) for the A models.

## Why Fluent Meshing, by hand
Tested on 21/10/2026 with D1_A: Gmsh fails to build a volume from the 85k-triangle surface (the wall cannot be parametrised), TetGen rejects it (self-intersections), fTetWild works but takes about 10 min and slightly alters the surface. The standard route is therefore **Fluent Meshing**, which also makes the prism layers needed for WSS. No BDF is needed: write the mesh as `.msh.h5`.

**A BDF also works (checked 31/10/2026).** Fluent imports a Nastran BDF of tetrahedra (*File > Import > Nastran > Bulkdata*, as in the class protocol, `docs/agents/02-fluent-pipeline-L3L4.md` of the course folder). The BDF carries no boundary names: Fluent creates one wall zone, and the openings are recovered by separating the exterior faces by angle (70 degrees) and matching each flat cap to the centre in the openings JSON. `tools/fluent-setup/setup_steady_cow.py` does this automatically and then sets up and runs the steady case. **Current route (01/11/2026), all by script:** `tools/volume-mesh/gmsh_mesh.py` cleans the surface, `tools/fluent-meshing/make_zoned_stl.py` names the zones, `tools/fluent-meshing/watertight_mesh.py` runs the Fluent Meshing Watertight workflow with the settings below (5 prism layers, tetrahedral fill because poly fills are refused), and `tools/fluent-setup/setup_steady_cow.py --poly` sets up and solves. The steps below are the same settings done by hand. (`tools/volume-mesh/make_volume_mesh.py` writes a tetrahedral BDF with fTetWild; it is an unvalidated fallback.)

## Steps in Fluent Meshing (same settings for all six models)
1. Open Fluent Meshing, 3D, double precision, **Watertight Geometry** workflow.
2. Import all zone STLs of the model together, units **mm**. Each file becomes a face zone with its name.
3. "Describe Geometry": fluid region only, no voids. Skip capping (caps exist).
4. "Update Boundaries": inlets → `velocity-inlet`, outlets → `pressure-outlet`, `wall` → `wall`.
5. Surface mesh: min size 0.2 mm, max 0.8 mm, growth rate 1.2, curvature refinement on.
6. Improve the surface mesh until Describe Geometry reports no free or multi-connected faces.
7. Boundary layers: **5 layers**, first height about 0.05 mm, growth 1.2.
8. Volume mesh: poly-hexcore or tetrahedral, **at most 500k cells** (Student limit is 1 M, the deck says 500k).
9. Check: minimum orthogonal quality above 0.1, maximum skewness below 0.9.
10. Switch to solver, save `<ID>_volume-mesh_fluent-meshing_YYYYMMDD.msh.h5` in `models/<ID>/2_volume-mesh/` with a `NOTES.md` (settings, cell count, quality numbers).
11. Mesh independence: three mesh sizes on **one** model (for example D1_R), compare WSS and pressure at the apex.

## Fluent set-up (summary; values and sources in [03](03-parameters.md))
Pressure-based, steady, laminar, rigid wall, no-slip. Blood: Carreau, ρ = 1060 kg/m³, μ0 = 0.056, μ∞ = 0.0035 Pa·s, λ = 3.313 s, n = 0.3568. Mesh scaled from mm to m. Inlets: velocity normal to each cap, **same uniform velocity at every inlet**, total flow 9.9 mL/s (a developed parabolic profile is an optional sensitivity run, see [BC/velocity-profile.md](../BC/velocity-profile.md)). Outlets: pressure outlets, 0 Pa gauge. Residuals below 1e-5, mass imbalance below 0.1 %. Confirm irreversible Fluent actions with the owner of the model.

| Model pair | Inlet areas (mm²): ICA_L + ICA_R + BA | Total | Inlet velocity |
|---|---|---|---|
| D1 (A and R) | 21.30 + 16.44 + 3.26 | 41.00 | **0.241 m/s** |
| D2 (A and R) | 13.68 + 16.80 + 9.30 | 39.78 | **0.249 m/s** |

The R models have the same inlets as their A models. For H1 and H2 measure the inlet areas from the zone STLs and use U = 9.9e-6 m³/s ÷ ΣA.

## Hand back
Commit the step to `main` with a message like `D1_A volume-mesh: Fluent Meshing, 412k cells, min orthogonal quality 0.21`, as described in [09](09-repo-workflow.md) (`git pull --rebase` first). Report the cell count and quality numbers in the message and in `NOTES.md`. Anything unusual (a missing PComA, a boundary that would not mesh) goes in `NOTES.md`.

## Fixed by the project (do not change)
Rigid wall, steady, laminar, Carreau blood, pressure outlets at 0 Pa gauge, 9.9 mL/s split by inlet area. See [05](05-open-decisions.md) for the known limitations of these choices.
