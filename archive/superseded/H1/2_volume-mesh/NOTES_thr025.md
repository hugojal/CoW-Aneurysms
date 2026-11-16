# H1 volume mesh — Fluent Meshing, 15/11/2026

Input: `../1_surface/H1_surface-remesh_zones_thr025_20261115.stl` (mm), the candidate surface documented in the previous step. Fluent 2026 R1 / PyFluent 0.43.0, Watertight Geometry workflow, tetrahedral fill, 3 uniform prism layers on walls, surface size 0.45–1.2 mm, curvature 24°, prism first height 0.04 mm and growth 1.2.

Selected output: `H1_volume-mesh_fluent-meshing_3layers_first004_thr025_20261115.msh.h5` — 375,262 cells, minimum orthogonal quality 0.112684, maximum volume-cell skewness 0.887316, 1 fluid cell zone and all 10 named boundary zones imported. The surface-mesh maximum skewness was 0.78543477. Fluent `mesh.check()` passed. This is below the 500k cell cap, above the minimum orthogonal quality threshold of 0.1, and below the maximum skewness threshold of 0.9.

An earlier dated attempt, `H1_volume-mesh_fluent-meshing_3layers_thr025_20261115.msh.h5`, used a 0.05 mm first prism height and produced 372,551 cells with minimum orthogonal quality 0.099602; it fails the project's >0.1 criterion and is superseded by the 0.04 mm candidate. It is retained as an audit trail.

No solver iterations or CFD simulation were run. The setup-only Fluent case and its mesh checks are recorded in `../3_fluent-setup/NOTES.md`.
