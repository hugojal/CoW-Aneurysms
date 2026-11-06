"""CFD-ready surface for a healthy model, with the same recipe as the diseased models (tools/surface-remesh/README.md).

Usage (project venv, from the repo root):
  python tools/healthy-surface/make_cfd_surface.py <MODEL> <input.stl> <landmarks.json> <outdir> <DATE> [--pitch 0.3] [--png]

landmarks.json (source frame, mm; read off the skeleton with skeleton_graph.py / find_landmarks.py):
  {"hubs": [[ICA terminus], [ICA terminus], [basilar tip]],
   "inlets": {"ICA": [[stump], [stump]], "BA": [stump]}}
The ICA and BA "stumps" are the flat ends of the segmentation where each inlet vessel enters.

Steps (numbers as in tools/surface-remesh/README.md):
 1. skeleton of the surface (voxel pitch 0.3 mm, finer than the 0.4 mm of D1/D2 so thin communicating arteries stay
    connected)
 2. prune dead-end twigs (mean radius < 0.75 mm, or shorter than 4 mm and thinner than 1.8 mm), iteratively; the three
    inlet trunks are protected
 3. crop: keep every vessel within 45 mm of path length from the three ring hubs (+ 6 mm margin for a clean slice),
    plus the inlet trunks
 4. planar cuts perpendicular to each vessel, position/orientation chosen for the most circular section
    (stage2.refine_cut); inlets are cut 3 mm inside the segmentation's own flat end
 5. straight extensions: 5 diameters for inlets, 3 diameters for outlets, flat caps; outlets below 1.2 mm equivalent
    diameter closed flat (stage3.finish)
 6. small holes left by pruned twigs closed flat (stage3.finish)
 7. ring frame: origin = centroid of the hubs, ring plane = x-y, +z superior (the inlets are inferior), +x towards the
    ICA terminus with the larger source x, +y = z x x (posterior: the basilar tip is checked to be at +y)
 8. isotropic remesh 0.4 mm, features above 30 deg kept, reprojected (stage4.remesh)
Writes <outdir>/<MODEL>_surface-remesh_<DATE>.stl and <MODEL>_openings_<DATE>.json (same format as D1/D2).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, trimesh, networkx as nx
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "surface-remesh"))
from skeleton_graph import build as skeleton, reduced          # noqa: E402
from stage2 import refine_cut, assign_vertices                   # noqa: E402  (D-model functions, unchanged)
from stage3 import finish                                         # noqa: E402
from stage4 import remesh                                         # noqa: E402

R_TWIG, DD, MARGIN = 0.75, 45.0, 6.0
R_OUT = 0.6   # frontier vessels thinner than this (skeleton radius) are closed flat, as in D1/D2 (0.75 at pitch 0.4)


def plen(pts, p):
    return float(np.linalg.norm(np.diff(pts[p], axis=0), axis=1).sum()) if len(p) > 1 else 0.0


def crop(pts, rad, G, hubs, stumps):
    """stumps: list of (kind, node, hub). Returns kept nodes, distance and predecessor paths from the hubs, trunks."""
    G = G.copy()
    for u, v, d in G.edges(data=True):          # path cost favours the lumen centre of thick vessels
        d["c"] = d["w"] / max(min(rad[u], rad[v]), 0.3)
    trunks = [nx.shortest_path(G, s, h, weight="c") for _, s, h in stumps]
    protected = set().union(*trunks) | set(hubs)
    while True:                                  # step 2: iterative twig pruning
        R = reduced(G); prune = []
        for u, v, d in R.edges(data=True):
            if not (R.degree(u) == 1 or R.degree(v) == 1): continue
            leaf = u if R.degree(u) == 1 else v; junc = v if leaf == u else u
            p = d["path"]; r = float(rad[p].mean())
            if leaf in protected or (set(p) - {junc}) & protected: continue
            if r < R_TWIG or (d["L"] < 4.0 and r < 1.8):
                prune.append([n for n in p if n != junc])
        if not prune: break
        for p in prune: G.remove_nodes_from([n for n in p if n in G])
    G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    for n in protected: assert n in G, ("protected node lost", n)
    dist, pred = {}, {}
    for h in hubs:                               # step 3: path distance from the nearest hub
        d, pth = nx.single_source_dijkstra(G, h, weight="w")
        for n, v in d.items():
            if n not in dist or v < dist[n]: dist[n] = v; pred[n] = pth[n]
    keep = {n for n, v in dist.items() if v <= DD + MARGIN} | protected
    keep = set(max(nx.connected_components(G.subgraph(keep)), key=len))
    return G, keep, dist, pred, trunks, protected


def repair(V, F):
    """Remove non-manifold edges/vertices left by the slices and close the holes this opens (pymeshlab)."""
    import pymeshlab as pml
    ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(V, F))
    for _ in range(3):
        ms.meshing_repair_non_manifold_edges(method=0); ms.meshing_repair_non_manifold_vertices()
        ms.meshing_close_holes(maxholesize=60, newfaceselected=False, selfintersection=False)
        t = trimesh.Trimesh(ms.current_mesh().vertex_matrix(), ms.current_mesh().face_matrix(), process=True)
        if t.is_watertight: break
    trimesh.repair.fix_normals(t)
    print(f"repair: watertight {t.is_watertight}, faces {len(t.faces)}")
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("stl"); ap.add_argument("landmarks"); ap.add_argument("outdir"); ap.add_argument("date")
    ap.add_argument("--pitch", type=float, default=0.3); ap.add_argument("--png", action="store_true")
    a = ap.parse_args()
    lm = json.load(open(a.landmarks)); out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    s = skeleton(a.stl, a.pitch); pts, rad, G0 = s["pts"], s["rad"], s["G"]
    nodes = np.array(list(G0)); tree = cKDTree(pts[nodes]); nn = lambda p: int(nodes[tree.query(np.asarray(p, float))[1]])
    hubs = [nn(h) for h in lm["hubs"]]
    ica_st = [nn(p) for p in lm["inlets"]["ICA"]]; ba_st = nn(lm["inlets"]["BA"])
    near_hub = lambda st: min(hubs[:2], key=lambda h: np.linalg.norm(pts[h] - pts[st]))
    stumps = [("inlet_ICA", st, near_hub(st)) for st in ica_st] + [("inlet_BA", ba_st, hubs[2])]
    G, keep, dist, pred, trunks, protected = crop(pts, rad, G0, hubs, stumps)
    print(f"skeleton {G0.number_of_nodes()} nodes, after pruning {G.number_of_nodes()}, kept {len(keep)}")

    m = trimesh.load(a.stl, force="mesh"); m = max(m.split(only_watertight=False), key=lambda p: len(p.faces))
    asg = assign_vertices(m.vertices, pts, rad)
    km = np.zeros(len(pts), bool); km[list(keep)] = True
    K = trimesh.Trimesh(m.vertices, m.faces[km[asg[m.faces]].all(1)], process=False); K.remove_unreferenced_vertices()
    K = max(K.split(only_watertight=False), key=lambda p: len(p.faces))
    Gk = G.subgraph(keep)

    cuts = []
    front = [n for n in keep if dist.get(n, 1e9) <= DD and n not in protected
             and any(dist.get(nb, 1e9) > DD and nb not in protected for nb in G[n])]
    groups = []
    for n in sorted(front, key=lambda n: -rad[n]):
        for g in groups:
            if np.linalg.norm(pts[g[0]] - pts[n]) < 4.0: g.append(n); break
        else: groups.append([n])
    for g in groups:
        n = g[0]
        if rad[n] < R_OUT: continue
        best = refine_cut(K, pts, rad, pred[n], n, rad[n])
        if best is None:
            p = pred[n]; q = p[max(0, len(p) - 10)]; ax = pts[n] - pts[q]; ax /= np.linalg.norm(ax); org = pts[n].copy(); info = "fallback"
        else:
            _, org, ax, tb, w, ratio = best; info = f"t={tb:.1f} w={w:.0f} ratio={ratio:.2f}"
        print(f"   outlet node {np.round(pts[n], 1)} r={rad[n]:.2f} {info}")
        cuts.append(("outlet", org, ax, n, rad[n]))
    for kind, st, h in stumps:                   # inlets: 3 mm inside the flat end, path ordered inside -> outside
        p = nx.shortest_path(Gk, h, st, weight="w")
        k = len(p) - 1
        while k > 0 and plen(pts, p[k:]) < 3.0: k -= 1
        best = refine_cut(K, pts, rad, p[:k + 1], p[k], rad[p[k]])
        if best is None:
            q = p[max(0, k - 10)]; ax = pts[p[k]] - pts[q]; ax /= np.linalg.norm(ax); org = pts[p[k]].copy(); info = "fallback"
        else:
            _, org, ax, tb, w, ratio = best; info = f"t={tb:.1f} w={w:.0f} ratio={ratio:.2f}"
        print(f"   {kind} at {np.round(org, 1)} r={rad[p[k]]:.2f} {info}")
        cuts.append((kind, org, ax, p[k], rad[p[k]]))

    cur, planes = K, []
    for kind, org, ax, n, r in cuts:             # slice each branch near its cut, keep the inner side
        near = nx.single_source_dijkstra_path_length(Gk, n, cutoff=9.0, weight="w")
        nm = np.zeros(len(pts), bool); nm[list(near)] = True
        fm = nm[assign_vertices(cur.vertices, pts, rad)[cur.faces]].any(1)
        fm &= np.linalg.norm(cur.triangles_center - org, axis=1) < (4 * r + 8)
        rest = trimesh.Trimesh(cur.vertices, cur.faces[~fm], process=False); br = trimesh.Trimesh(cur.vertices, cur.faces[fm], process=False)
        rest.remove_unreferenced_vertices(); br.remove_unreferenced_vertices()
        sl = trimesh.intersections.slice_mesh_plane(br, plane_normal=-ax, plane_origin=org, cap=False)
        cur = trimesh.util.concatenate([rest, sl]); cur.merge_vertices()
        planes.append(dict(kind=kind, origin=org, axis=ax, node=n, r=float(r)))
    cur = max(cur.split(only_watertight=False), key=lambda p: len(p.faces))
    M, openings, filled = finish(cur, planes)
    print(f"capped: faces {len(M.faces)} watertight {M.is_watertight} openings {len(openings)} holes closed flat {filled}")

    # step 7: ring frame
    H = pts[hubs]; ica = sorted([0, 1], key=lambda i: H[i, 0]); o = H.mean(0)
    z = np.cross(H[ica[1]] - H[ica[0]], H[2] - H[ica[0]]); z /= np.linalg.norm(z)
    inl = np.array([op["centre_cut"] for op in openings if op["kind"].startswith("inlet")]).mean(0)
    if (inl - o) @ z > 0: z = -z
    x = H[ica[1]] - H[ica[0]]; x -= z * (x @ z); x /= np.linalg.norm(x); y = np.cross(z, x); R = np.vstack([x, y, z])
    T = lambda X: (np.asarray(X) - o) @ R.T
    if T(H[2])[1] < 0:   # source anterior is +y: turn 180 deg about z so the basilar tip is posterior (+y); x then
        R = np.vstack([-x, -y, z])   # points to the ICA with the SMALLER source x (stated in the JSON frame note)
        T = lambda X: (np.asarray(X) - o) @ R.T
        flipped = True
    else:
        flipped = False
    V2, F2 = remesh(T(M.vertices), M.faces, 0.4)
    S = repair(V2, F2)

    names, cnt, ops = [], {}, []
    for op in openings:
        c = T(op["centre_end"]); ax = R @ op["axis"]; xx, yy, _ = c
        pl = min(planes, key=lambda q: np.linalg.norm(q["origin"] - op["centre_cut"]))
        if op["kind"] == "inlet_ICA": nm_ = "inlet_ICA_L" if xx > 0 else "inlet_ICA_R"
        elif op["kind"] == "inlet_BA": nm_ = "inlet_BA"
        else:   # name by the hub the branch is closest to (path length): basilar tip -> PCA; ICA terminus -> ACA (midline) or MCA
            hub = pred[pl["node"]][0]; xc = T(pts[pl["node"]])[0]
            side = "L" if xc > 0 else "R"
            base = f"outlet_PCA_{side}" if hub == hubs[2] else ("outlet_ACA" if abs(xc) < 10 else f"outlet_MCA_{side}")
            cnt[base] = cnt.get(base, 0) + 1; nm_ = f"{base}_{cnt[base]}"
        cap = (np.abs((S.vertices[S.faces] - c) @ ax).max(1) < 0.03) & (S.face_normals @ ax > 0.95) & \
              (np.linalg.norm(S.triangles_center - c, axis=1) < op["diameter"] * 1.2)
        ops.append(dict(name=nm_, type="inlet" if nm_.startswith("inlet") else "outlet", centre_mm=[round(float(v), 3) for v in c],
                        outward_normal=[round(float(v), 4) for v in ax], equivalent_diameter_mm=round(float(op["diameter"]), 3),
                        area_mm2=round(float(op["area"]), 3), straight_extension_mm=round(float(op["ext_len"]), 1), cap_faces=int(cap.sum())))
    ops.sort(key=lambda q: q["name"])
    for q in ops: print(f"   {q['name']:15s} D={q['equivalent_diameter_mm']:.2f} mm  cap faces {q['cap_faces']}  end {q['centre_mm']}")
    stl = out / f"{a.model}_surface-remesh_{a.date}.stl"; S.export(stl)
    meta = dict(case=a.model, source=str(Path(a.stl).as_posix()), units="mm",
                frame="ring frame: origin = centroid of both ICA termini and basilar tip; ring plane = x-y; +x towards the ICA "
                      "terminus with larger source x; +z superior (inlets below); +y = z cross x (posterior, basilar tip at +y). "
                      "Right-handed. L/R labels assume +x = patient left (unverified, as for D1/D2).",
                faces=len(S.faces), vertices=len(S.vertices), watertight=bool(S.is_watertight), volume_mL=round(S.volume / 1000, 3),
                surface_area_mm2=round(float(S.area), 1), mean_edge_mm=round(float(S.edges_unique_length.mean()), 3),
                small_holes_closed_flat=filled, openings=ops,
                transform_from_source_frame=dict(origin_mm=[round(float(v), 4) for v in o], rotation_rows=np.round(R, 6).tolist(),
                                                 note="p_aligned = (p_source - origin) @ R.T"),
                landmarks_source_frame=lm, x_flipped_to_put_basilar_posterior=flipped, recipe="tools/healthy-surface/make_cfd_surface.py (D1/D2 recipe, pitch %.2f mm)" % a.pitch)
    (out / f"{a.model}_openings_{a.date}.json").write_text(json.dumps(meta, indent=2))
    print(f"wrote {stl}: faces {len(S.faces)} watertight {S.is_watertight} volume {S.volume / 1000:.3f} mL")
    if a.png:
        import pyvista as pv
        pv.OFF_SCREEN = True
        mesh = pv.wrap(S); p = pv.Plotter(shape=(1, 3), window_size=(2400, 800))
        for i, v in enumerate(("xy", "xz", "yz")):
            p.subplot(0, i); p.add_mesh(mesh, color="w", smooth_shading=True)
            for q in ops:
                p.add_point_labels([q["centre_mm"]], [q["name"]], font_size=10, point_color="red" if q["type"] == "inlet" else "blue")
            getattr(p, "view_" + v)(); p.add_text(f"{a.model} {v}", font_size=10)
        p.screenshot(out / f"{a.model}_surface-remesh_preview_{a.date}.png")


if __name__ == "__main__":
    main()
