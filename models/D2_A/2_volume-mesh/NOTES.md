# D2_A volume-mesh candidate — 31/10/2026

Made by `tools/volume-mesh/gmsh_mesh.py` from `../1_surface/` (see `D2_A_volume-mesh_gmsh-poly-ready_20261031_report.json`):
- Surface clean-up: vertices closer than 0.03 mm merged (micro-edges of 0.0005 mm gave tetrahedra of quality 1e-4), isotropic remesh at 0.4 mm with sharp edges kept (35 degrees, surface deviation at most 0.02 mm). Result `D2_A_volume-mesh_gmsh-poly-ready_20261031.stl`: 84,344 faces, watertight, volume 4.754 mL (input 4.757 mL), worst triangle quality 0.22.
- Gmsh 4.15.2, Delaunay, facet-overlap tolerance 1e-8: 253,506 tetrahedra, Nastran BDF `D2_A_volume-mesh_gmsh-poly-ready_20261031.bdf`. No boundary names and no prism layers.
- In Fluent the tetrahedra are converted to **polyhedra** (`setup_steady_cow.py --poly`): minimum orthogonal quality 0.151, maximum aspect ratio 28. (Tetrahedra alone: about 1e-3 to 1e-5.)

**Candidate, not accepted:** quality passes (orthogonal quality above 0.1) but there are **no prism layers** (project recipe: 5), maximum skewness has not been read, and there is no mesh-independence check. A Fluent Meshing mesh with prism layers should replace it.
