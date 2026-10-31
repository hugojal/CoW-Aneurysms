"""Surface clean-up + Gmsh tetrahedral mesh of one model, written as a Nastran BDF.

0. merge vertices closer than 0.03 mm (micro edges)
1. (optional, --repair) remove self-intersections with pymeshfix, needed for D1_A and D1_R
2. isotropic remesh at 0.4 mm with sharp edges kept (removes sliver triangles that give tetrahedra of quality ~1e-5)
3. Gmsh Delaunay tetrahedra, facet-overlap tolerance 1e-8, one physical volume
Fluent then converts the tetrahedra to polyhedra (setup_steady_cow.py --poly), which lifts the minimum orthogonal quality above 0.1.

Usage: python tools/volume-mesh/gmsh_mesh.py <MODEL> <surface.stl> <out_prefix> [--repair]
Writes <out_prefix>.stl (input to Gmsh), <out_prefix>.bdf and <out_prefix>_report.json
"""
import argparse, json
from pathlib import Path
import numpy as np
import pymeshlab as pm
import trimesh
import gmsh


def tri_quality(t):
    v = t.vertices[t.faces]
    e = np.stack([np.linalg.norm(v[:, 1] - v[:, 0], axis=1), np.linalg.norm(v[:, 2] - v[:, 1], axis=1), np.linalg.norm(v[:, 0] - v[:, 2], axis=1)], 1)
    return 4 * np.sqrt(3) * t.area_faces / (e ** 2).sum(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("stl"); ap.add_argument("out")
    ap.add_argument("--repair", action="store_true"); ap.add_argument("--edge", type=float, default=0.4)
    a = ap.parse_args()
    out = Path(a.out)
    rep = {"model": a.model, "input": Path(a.stl).name, "input_volume_mL": trimesh.load(a.stl).volume / 1000}
    ms = pm.MeshSet(); ms.load_new_mesh(a.stl)
    # collapse micro edges (a few vertices 0.0005 mm apart give tetrahedra of quality ~1e-4)
    ms.meshing_merge_close_vertices(threshold=pm.PureValue(0.03))
    ms.meshing_remove_duplicate_faces()
    ms.meshing_repair_non_manifold_edges(method=0)
    ms.meshing_repair_non_manifold_vertices()
    if a.repair:
        import pymeshfix
        ms.compute_selection_by_self_intersections_per_face()
        rep["self_intersecting_faces_before_repair"] = ms.current_mesh().selected_face_number()
        m = ms.current_mesh(); fx = pymeshfix.MeshFix(m.vertex_matrix(), m.face_matrix()); fx.repair()
        fm = np.asarray(fx.faces); fm = fm.reshape(-1, 4)[:, 1:] if fm.ndim == 1 else fm
        ms = pm.MeshSet(); ms.add_mesh(pm.Mesh(np.asarray(fx.points), fm))
    ms.meshing_isotropic_explicit_remeshing(iterations=6, targetlen=pm.PureValue(a.edge), featuredeg=35, adaptive=False,
                                            checksurfdist=True, maxsurfdist=pm.PureValue(0.02), reprojectflag=True)
    ms.compute_selection_by_self_intersections_per_face()
    rep["self_intersections_after"] = ms.current_mesh().selected_face_number()
    stl = out.with_suffix(".stl"); ms.save_current_mesh(str(stl), binary=True)
    t = trimesh.load(str(stl)); q = tri_quality(t)
    rep.update(faces=len(t.faces), watertight=bool(t.is_watertight), volume_mL=t.volume / 1000,
               triangles_quality_below_0_1=int((q < 0.1).sum()), min_triangle_quality=float(q.min()))
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Mesh.AngleToleranceFacetOverlap", 1e-8); gmsh.option.setNumber("Mesh.Algorithm3D", 1)
    gmsh.option.setNumber("Mesh.Optimize", 1); gmsh.option.setNumber("Mesh.OptimizeNetgen", 1)
    gmsh.option.setNumber("Mesh.Format", 31); gmsh.option.setNumber("Mesh.BdfFieldFormat", 2); gmsh.option.setNumber("Mesh.SaveAll", 0)
    gmsh.merge(str(stl))
    surf = [e[1] for e in gmsh.model.getEntities(2)]
    loop = gmsh.model.geo.addSurfaceLoop(surf); vol = gmsh.model.geo.addVolume([loop]); gmsh.model.geo.synchronize()
    gmsh.model.addPhysicalGroup(3, [vol], 1, "vessel_lumen")
    gmsh.model.mesh.generate(3)
    rep["tetrahedra"] = int(len(gmsh.model.mesh.getElementsByType(4)[0]))
    gmsh.write(str(out.with_suffix(".bdf"))); gmsh.finalize()
    Path(str(out) + "_report.json").write_text(json.dumps(rep, indent=2)); print(json.dumps(rep))


if __name__ == "__main__":
    main()
