"""Make a hand-edited CFD surface (Meshmixer or similar) CFD-ready again, keeping the edits along the vessels.

Hand edits tend to damage what the meshing chain relies on: holes, caps that are no longer flat, straight extensions
that are dented or shortened. The openings JSON of the surface before the edit says where every opening should be.

    python fix_edited_surface.py <edited.stl> <openings_before_edit.json> <out.stl> <out_openings.json>
                                 [--reference before_edit.stl] [--keep 0.5]

1. repair: largest piece, non-manifold edges and vertices, holes closed (pymeshlab, holes up to 200 edges)
1b. with --reference (the surface before the edit): an outlet whose section near the extension root lost more than
   10 % of its area in the edit (vessel pinched or thinned) gets the pre-edit geometry back there: boolean union with
   the reference inside a 2 r cylinder from the cap to 4 mm beyond the root (pymeshlab boolean, so only material is
   added; edits elsewhere are kept)
2. each opening: the straight extension is cut off `--keep` mm beyond its root (the plane where it was first cut),
   looking only at the faces of that extension (connected to the cap, inside a 1.8 r cylinder, so a vessel that passes
   close by is not touched), and rebuilt straight from that section up to the original cap plane, with a flat cap.
   Same axis and cap position as before the edit.
3. thin walls, narrow gaps and self-intersections erased and refilled (as make_cfd_surface final_cleanup and
   fix_self_intersections, caps protected); a round that would cut off a thin vessel is redone without the marks
   around it
4. openings JSON rewritten with the new areas and diameters (names, centres and normals unchanged)
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, trimesh, networkx as nx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "surface-remesh"))
from make_cfd_surface import repair, fix_self_intersections, thin_or_gap_faces, erase_and_fill   # noqa: E402
from scipy.spatial import cKDTree                                           # noqa: E402
from stage2 import boundary_edges, loops_from_edges                         # noqa: E402
from stage3 import poly_area                                                # noqa: E402


def extension_faces(M, c, ax, r, E, t_cut):
    """Faces of the straight extension of one opening: inside the cylinder beyond t_cut, connected to the cap."""
    fc = M.triangles_center; t = (fc - c) @ ax; rr = np.linalg.norm(fc - c - np.outer(t, ax), axis=1)
    cand = (t > t_cut - 1.0) & (t < 0.5) & (rr < 1.8 * r)
    idx = np.where(cand)[0]
    if not len(idx): return np.zeros(len(M.faces), bool)
    adj = M.face_adjacency; k = cand[adj].all(1)
    G = nx.Graph(); G.add_nodes_from(idx); G.add_edges_from(adj[k])
    seed = idx[np.argmax(t[idx])]                    # the face closest to the cap plane
    out = np.zeros(len(M.faces), bool); out[list(nx.node_connected_component(G, seed))] = True
    return out


def section_area(M, fm, org, ax):
    """Area of the largest closed section of the selected faces by the plane (org, ax)."""
    br = trimesh.Trimesh(M.vertices, M.faces[fm], process=False)
    try:
        sec = br.section(plane_origin=org, plane_normal=ax)
        if sec is None: return 0.0
        pl, _ = sec.to_planar(); return float(max(p.area for p in pl.polygons_full)) if len(pl.polygons_full) else 0.0
    except Exception:
        return 0.0


def close_all_holes(M):
    import pymeshlab as pml
    ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(M.vertices, M.faces))
    ms.meshing_close_holes(maxholesize=200, newfaceselected=False, selfintersection=False)
    m = ms.current_mesh(); return trimesh.Trimesh(m.vertex_matrix(), m.face_matrix(), process=True)


def boolean(a, b, op):
    import pymeshlab as pml
    ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(a.vertices, a.faces)); ms.add_mesh(pml.Mesh(b.vertices, b.faces))
    getattr(ms, "generate_boolean_" + op)(first_mesh=0, second_mesh=1)
    m = ms.current_mesh(); return trimesh.Trimesh(m.vertex_matrix(), m.face_matrix(), process=True)


def restore_from_reference(M, ref, ops, keep=0.5, ratio=0.9, beyond=4.0):
    for op in ops:
        if op["type"] != "outlet": continue
        c = np.array(op["centre_mm"]); ax = np.array(op["outward_normal"]); r = op["equivalent_diameter_mm"] / 2
        E = op["straight_extension_mm"]; org = c - ax * (E - keep)
        a_ed = section_area(M, extension_faces(M, c, ax, r, E, -E + keep), org, ax)
        a_rf = section_area(ref, extension_faces(ref, c, ax, r, E, -E + keep), org, ax)
        if a_ed >= ratio * a_rf: continue
        L = E + beyond; cyl = trimesh.creation.cylinder(radius=2.0 * r, height=L, sections=48)
        T = trimesh.geometry.align_vectors([0, 0, 1], ax); T[:3, 3] = c - ax * (L / 2 - 0.2); cyl.apply_transform(T)
        v0 = M.volume; M = boolean(M, boolean(ref, cyl, "intersection"), "union")
        print(f"   {op['name']:16s} section at the root {a_ed:.2f} mm2 vs {a_rf:.2f} before the edit: restored "
              f"(+{M.volume - v0:.1f} mm3), watertight {M.is_watertight}")
    return M


def safe_cleanup(S, caps, rounds=2, tries=4):
    """final_cleanup of make_cfd_surface, but a thin vessel is never cut off: if erasing the marked faces splits the
    surface, the marks within 3 mm of the piece that would be lost are dropped and the round is redone."""
    for k in range(rounds):
        mark = thin_or_gap_faces(S)
        cc = S.triangles_center; guard = np.zeros(len(S.faces), bool)
        for c, ax, r in caps:
            guard |= (np.abs((cc - c) @ ax) < 0.6) & (np.linalg.norm(cc - c, axis=1) < 1.5 * r)
        mark &= ~guard
        for _ in range(tries):
            print(f"clean-up: {int(mark.sum())} thin-wall or narrow-gap faces (round {k})")
            if not mark.any(): return S
            T = erase_and_fill(S, mark, protect=guard)
            parts = T.split(only_watertight=False)
            lost = [q for q in parts if len(q.faces) < max(len(p.faces) for p in parts)]
            if sum(len(q.faces) for q in lost) < 50: break
            d, _ = cKDTree(np.vstack([q.vertices for q in lost])).query(cc)
            print(f"   would cut off {sum(len(q.faces) for q in lost)} faces: marks near them dropped")
            mark &= d > 3.0
        else:
            return S
        S = repair(T.vertices, T.faces)
    return S


def rebuild(M, op, keep=0.5, h=0.45, min_ratio=0.9, max_deeper=0.0):
    c = np.array(op["centre_mm"]); ax = np.array(op["outward_normal"]); ax /= np.linalg.norm(ax)
    r = op["equivalent_diameter_mm"] / 2; E = op["straight_extension_mm"]; t_cut = -E + keep
    # an edit can also pinch the vessel at the root: move the cut deeper (0.5 mm steps, up to max_deeper mm beyond the
    # root) until the section keeps at least min_ratio of the original opening area
    for _ in range(int(max_deeper / 0.5) + 1):
        fm = extension_faces(M, c, ax, r, E, t_cut)
        sec = section_area(M, fm, c + ax * t_cut, ax)
        if sec >= min_ratio * op["area_mm2"] or t_cut <= -E - max_deeper: break
        t_cut -= 0.5
    rest = trimesh.Trimesh(M.vertices, M.faces[~fm], process=False); br = trimesh.Trimesh(M.vertices, M.faces[fm], process=False)
    rest.remove_unreferenced_vertices(); br.remove_unreferenced_vertices()
    org = c + ax * t_cut
    sl = trimesh.intersections.slice_mesh_plane(br, plane_normal=-ax, plane_origin=org, cap=False)
    cur = trimesh.util.concatenate([rest, sl]); cur.merge_vertices()
    cur = max(cur.split(only_watertight=False), key=lambda p: len(p.faces))
    loops = loops_from_edges(boundary_edges(cur.faces))
    on = [lp for lp in loops if np.abs((cur.vertices[lp] - org) @ ax).max() < 1e-3]
    assert len(on) == 1, (op["name"], "cut loops", len(on), "all loops", len(loops))
    lp = on[0]; V = [v for v in cur.vertices]; F = [list(f) for f in cur.faces]
    P = cur.vertices[lp]; A = poly_area(P, ax)
    L = -t_cut; n = max(2, int(np.ceil(L / h))); hh = L / n; prev = list(lp)
    for k in range(1, n + 1):
        ring = []
        for q in lp:
            V.append(cur.vertices[q] + ax * (k * hh)); ring.append(len(V) - 1)
        for i in range(len(lp)):
            a0, b0 = prev[i], prev[(i + 1) % len(lp)]; a1, b1 = ring[i], ring[(i + 1) % len(lp)]
            F.append([b0, a0, a1]); F.append([b0, a1, b1])
        prev = ring
    ci = len(V); cen = np.mean([V[q] for q in prev], axis=0); V.append(cen)
    for i in range(len(prev)): F.append([prev[(i + 1) % len(prev)], prev[i], ci])
    N = trimesh.Trimesh(np.array(V), np.array(F), process=False); N.merge_vertices()
    if N.volume < 0: N.invert()
    print(f"   {op['name']:16s} cut {-t_cut:.1f} mm from the cap (extension was {E:.1f}), faces replaced {int(fm.sum()):5d}, "
          f"section area {A:.2f} mm2 (before edit {op['area_mm2']})")
    return N, dict(op, straight_extension_mm=round(float(L), 1), centre_mm=[round(float(v), 3) for v in cen], area_mm2=round(float(A), 3),
                   equivalent_diameter_mm=round(float(2 * np.sqrt(A / np.pi)), 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl"); ap.add_argument("openings"); ap.add_argument("out"); ap.add_argument("out_openings")
    ap.add_argument("--reference", help="surface before the edit (restores outlets the edit pinched)")
    ap.add_argument("--keep", type=float, default=0.5, help="mm of the old extension kept beyond its root")
    a = ap.parse_args()
    meta = json.load(open(a.openings)); ops = meta["openings"]
    M = trimesh.load(a.stl, force="mesh")
    print(f"input: faces {len(M.faces)} watertight {M.is_watertight}")
    M = repair(M.vertices, M.faces); M = close_all_holes(M); print(f"holes closed: watertight {M.is_watertight}")
    if a.reference:
        M = restore_from_reference(M, trimesh.load(a.reference, force="mesh"), ops, a.keep)
    new = []
    for op in ops:
        M, o2 = rebuild(M, op, a.keep); new.append(o2)
    M = repair(M.vertices, M.faces)
    caps = [(np.array(o["centre_mm"]), np.array(o["outward_normal"]), o["equivalent_diameter_mm"] / 2) for o in new]
    M = safe_cleanup(M, caps); M = fix_self_intersections(M, caps)
    for o in new:
        c = np.array(o["centre_mm"]); ax = np.array(o["outward_normal"])
        cap = (np.abs((M.vertices[M.faces] - c) @ ax).max(1) < 0.03) & (M.face_normals @ ax > 0.95) & \
              (np.linalg.norm(M.triangles_center - c, axis=1) < o["equivalent_diameter_mm"] * 1.2)
        o["cap_faces"] = int(cap.sum()); o["cap_area_check_mm2"] = round(float(M.area_faces[cap].sum()), 3)
    M.export(a.out)
    meta = dict(meta, openings=new, fixed_from=Path(a.stl).name, fix_recipe="tools/healthy-surface/fix_edited_surface.py")
    json.dump(meta, open(a.out_openings, "w"), indent=2)
    print(f"wrote {a.out}: faces {len(M.faces)} watertight {M.is_watertight} volume {M.volume / 1000:.3f} mL")
    for o in new: print(f"   {o['name']:16s} D {o['equivalent_diameter_mm']:.2f} area {o['area_mm2']:.2f} cap faces {o['cap_faces']} cap area {o['cap_area_check_mm2']}")


if __name__ == "__main__":
    main()
