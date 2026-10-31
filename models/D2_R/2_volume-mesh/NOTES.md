# D2_R volume-mesh candidate — 31/10/2026

Gmsh (4.15.2) tetrahedral mesh of `../1_surface/` surface: `D2_R_volume-mesh_gmsh_candidate_20261031.bdf` (249,852 tetrahedra), generated with the same script as D2_A (`D2_R_volume-mesh_gmsh_candidate_20261031.geo`: Delaunay, facet-overlap tolerance 1e-8, one volume `vessel_lumen`, no boundary names, no prism layers). Zones are recovered in Fluent from the openings JSON by `tools/fluent-setup/setup_steady_cow.py`.

**Unvalidated candidate.** Minimum orthogonal quality 9.3e-04, maximum aspect ratio 125 (criteria: above 0.1 and skewness below 0.9, plus prism layers). Replace with a Fluent Meshing mesh before any result is used.
