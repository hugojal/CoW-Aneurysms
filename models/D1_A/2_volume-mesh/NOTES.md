# D1_A volume-mesh candidate — 31/10/2026

Gmsh (4.15.2) tetrahedral mesh of `../1_surface/` surface (repaired copy, see below): `D1_A_volume-mesh_gmsh_candidate_20261031.bdf` (267,848 (surface repaired first) tetrahedra), generated with the same script as D2_A (`D1_A_volume-mesh_gmsh_candidate_20261031.geo`: Delaunay, facet-overlap tolerance 1e-8, one volume `vessel_lumen`, no boundary names, no prism layers). Zones are recovered in Fluent from the openings JSON by `tools/fluent-setup/setup_steady_cow.py`.

**Unvalidated candidate.** Minimum orthogonal quality 5.1e-04, maximum aspect ratio 3303 (criteria: above 0.1 and skewness below 0.9, plus prism layers). Replace with a Fluent Meshing mesh before any result is used.

## Surface repair
Gmsh stopped with "a segment and a facet intersect". The surface `D1_A_surface-remesh_20261020.stl` has 4 self-intersecting faces. They were selected in MeshLab (pymeshlab), the selection grown by two rings, deleted, and the hole closed (hole refinement edge 0.4 mm); the second pass found 0 intersections. Result `D1_A_volume-mesh_gmsh-input-repaired_20261031.stl`: watertight, 84,956 faces (was 84,984), volume 5.091 mL (was 5.09). The openings are untouched.
