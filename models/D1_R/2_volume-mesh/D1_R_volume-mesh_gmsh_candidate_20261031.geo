// ------------------------------------------------------------
// Malla volumetrica (tetraedros) a partir de la malla superficial STL
// Input: D1_R_volume-mesh_gmsh-input-repaired_20261031.stl (repository-relative path)
// Output: D1_R_volume-mesh_gmsh_candidate_20261031.bdf (Nastran Bulk Data)
// Usage: gmsh D1_R_volume-mesh_gmsh_candidate_20261031.geo -3 -o D1_R_volume-mesh_gmsh_candidate_20261031.bdf
// ------------------------------------------------------------

// Tolerancia del solape de facetas: la malla STL tiene dos triangulos casi
// coplanares (diedro ~1e-4 deg) que Gmsh rechaza con el valor por defecto (0.1 deg)
Mesh.AngleToleranceFacetOverlap = 1e-8;

Mesh.Algorithm3D = 1;        // Delaunay
Mesh.Optimize = 1;           // optimizacion de tetraedros
Mesh.OptimizeNetgen = 1;     // optimizacion Netgen (mejora calidad, no toca la frontera)

// Formato de salida: Nastran BDF, campos grandes (full precision en coordenadas)
Mesh.Format = 31;            // 31 = .bdf
Mesh.BdfFieldFormat = 2;     // 0 libre, 1 pequeno (8 car.), 2 grande (16 car.)
Mesh.SaveAll = 0;            // solo exporta los grupos fisicos

// Geometria a partir de la malla STL (una sola superficie cerrada -> un volumen)
Merge "D1_R_volume-mesh_gmsh-input-repaired_20261031.stl";
Surface Loop(1) = {1};
Volume(1) = {1};

// Grupo fisico: solo se exportan tetraedros (CTETRA) del volumen
Physical Volume("vessel_lumen", 1) = {1};

