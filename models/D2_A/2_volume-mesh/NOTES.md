# D2_A volume-mesh candidate notes

Date: 31/10/2026

## Files and provenance

- `D2_A_volume-mesh_gmsh_candidate_20261031.geo`: Gmsh geometry/script file supplied by the model owner. Its STL input path was made repository-relative and points to `../1_surface/D2_A_surface-remesh_20261020.stl`.
- `D2_A_volume-mesh_gmsh_candidate_20261031.bdf`: supplied Nastran Bulk Data volume mesh.
- The supplied `.geo` identifies Gmsh as the generator. Its exact version and execution settings beyond those encoded in the file were not provided.

## Recorded mesh counts

- 65,702 `GRID` nodes.
- 252,746 `CTETRA` elements.

## Validation status

This is an **unvalidated candidate**, not an accepted project volume-mesh step. The project recipe specifies Fluent Meshing, a `.msh.h5` deliverable, no more than 500,000 cells, minimum orthogonal quality above 0.1, maximum skewness below 0.9, and boundary-layer cells for wall-shear-stress work. These quality metrics and boundary-layer requirements have not been verified for this BDF. The `.geo` exports the physical volume; named inlet/outlet face zones and their compatibility with the project Fluent setup have not been checked.

Before using it for CFD, import it into the agreed Fluent workflow, confirm units and zone names, inspect connectivity and cell quality, and decide with the project team whether this Gmsh BDF can be accepted or should remain an exploratory candidate. Do not report the D2_A volume-mesh step as complete until the project's acceptance checks are met.
