"""CFD-ready surface for a healthy model, with the same recipe as the diseased models (tools/surface-remesh/README.md).

Usage (project venv, from the repo root):
  python tools/healthy-surface/make_cfd_surface.py <MODEL> <input.stl> <landmarks.json> <outdir> <DATE> [--pitch 0.3] [--png]

landmarks.json (source frame, mm; read off the skeleton with skeleton_graph.py / find_landmarks.py):
  {"hubs": [[ICA terminus], [ICA terminus], [basilar tip]],
   "inlets": {"ICA": [[stump], [stump]], "BA": [stump]}}
The ICA and BA "stumps" are the flat ends of the segmentation where each inlet vessel enters, or a point inside the
vessel (everything beyond it is dropped; H1: on the basilar above the vertebral junction).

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
RAD = None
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
    t0 = trimesh.Trimesh(V, F, process=True); parts = t0.split(only_watertight=False)
    if len(parts) > 1:   # fragments left by removed branches
        print(f"repair: kept the largest of {len(parts)} pieces (dropped {sum(len(q.faces) for q in parts) - max(len(q.faces) for q in parts)} faces)")
        t0 = max(parts, key=lambda q: len(q.faces))
    ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(t0.vertices, t0.faces))
    for _ in range(3):
        ms.meshing_repair_non_manifold_edges(method=0); ms.meshing_repair_non_manifold_vertices()
        ms.meshing_close_holes(maxholesize=60, newfaceselected=False, selfintersection=False)
        t = trimesh.Trimesh(ms.current_mesh().vertex_matrix(), ms.current_mesh().face_matrix(), process=True)
        if t.is_watertight: break
    trimesh.repair.fix_normals(t)
    print(f"repair: watertight {t.is_watertight}, faces {len(t.faces)}")
    return t


def group_frontier(front, G, pts, rad, same_vessel_mm=6.0):
    """Group frontier nodes that belong to the same vessel: joined within same_vessel_mm along the skeleton.
    (A plain distance rule merged the two touching A2s into one cut through both.)"""
    groups = []
    for n in sorted(front, key=lambda n: -rad[n]):
        for g in groups:
            if n in g[1]: g[0].append(n); break
        else:
            groups.append(([n], nx.single_source_dijkstra_path_length(G, n, cutoff=same_vessel_mm, weight="w")))
    return [g[0] for g in groups]


def refine_retry(K, pts, rad, path, n, steps=(0.0, 3.0, 6.0, 9.0, 12.0), ok=(0.75, 1.3)):
    """refine_cut, moved upstream in 3 mm steps until the section is round (area ratio within ok); where two vessels
    touch, the plane otherwise cuts both."""
    best_all = None
    for back in steps:
        k = len(path) - 1
        while k > 0 and plen(pts, path[k:]) < back: k -= 1
        if k < 4: break
        b = refine_cut(K, pts, rad, path[:k + 1], path[k], rad[path[k]])
        if b is None: continue
        if ok[0] <= b[5] <= ok[1]: return b, back
        if best_all is None or abs(np.log(b[5])) < abs(np.log(best_all[0][5])): best_all = (b, back)
    return best_all if best_all else (None, 0.0)


def sheet_faces(M, tmin, min_faces=6):
    """Faces of thin sheets (segmentation ribbons and webs): wall-to-wall thickness, measured by a ray cast inward
    from each face, below tmin mm. Isolated thin faces (fewer than min_faces connected) are ignored."""
    o = M.triangles_center - 1e-3 * M.face_normals
    th = np.full(len(M.faces), np.inf)
    # Keep ray batches small: trimesh's Rtree broad phase can allocate a very
    # large candidate array for dense vascular surfaces on Windows.
    batch = 1000
    for s in range(0, len(o), batch):
        sl = slice(s, s + batch)
        loc, ri, _ = M.ray.intersects_location(o[sl], -M.face_normals[sl], multiple_hits=False)
        th[s + ri] = np.linalg.norm(loc - o[sl][ri], axis=1)
    thin = th < tmin
    if not thin.any(): return thin
    sub = np.where(thin)[0]
    adj = M.face_adjacency; keep = thin[adj].all(1); Gs = nx.Graph(); Gs.add_nodes_from(sub); Gs.add_edges_from(adj[keep])
    out = np.zeros(len(M.faces), bool)
    for comp in nx.connected_components(Gs):
        if len(comp) >= min_faces: out[list(comp)] = True
    return out


def break_extra_loops(G, keep, hubs, dist, ring_mm=20.0, min_len=10.0):
    """Vessels that touch in the segmentation form closed loops outside the Circle of Willis. For every cycle of the
    kept graph whose nodes are all further than ring_mm from the hubs (so not the ring itself), remove the thinnest
    vessel segment of that cycle. Returns the new kept set and the number of loops broken."""
    keep = set(keep); n_broken = 0
    for _ in range(50):
        Gk = G.subgraph(keep); R = reduced(Gk)
        loop = None
        for cyc in nx.cycle_basis(R):   # skip the small cycles the voxel skeleton makes inside thick vessels
            L = sum(R[u][v]["L"] for u, v in zip(cyc, cyc[1:] + cyc[:1]) if R.has_edge(u, v))
            if L >= min_len and all(dist.get(n, 0) > ring_mm for n in cyc): loop = cyc; break
        if loop is None: return keep, n_broken
        segs = [(u, v) for u, v in zip(loop, loop[1:] + loop[:1]) if R.has_edge(u, v)]
        best = min(segs, key=lambda e: float(np.mean(RAD[R[e[0]][e[1]]["path"]])))
        body = set(R[best[0]][best[1]]["path"]) - {best[0], best[1]}
        if not body:   # adjacent junctions: drop one end instead
            body = {best[0]} if R.degree(best[0]) <= R.degree(best[1]) else {best[1]}
        keep -= body; n_broken += 1
    return keep, n_broken


def prune_side_branches(G, keep, outlet_nodes, protected, dist):
    """Remove, iteratively, every dead-end branch of the kept graph that holds no outlet cut and no inlet trunk
    (secondary vessels and frontier vessels too thin for an outlet). Dead ends lying wholly beyond 45 mm are the
    margin behind an outlet cut and stay: the cut plane slices them away."""
    keep = set(keep); hold = set(outlet_nodes) | set(protected)
    while True:
        R = reduced(G.subgraph(keep)); drop = set()
        for u, v, d in R.edges(data=True):
            if not (R.degree(u) == 1 or R.degree(v) == 1): continue
            junc = v if R.degree(u) == 1 else u
            body = set(d["path"]) - {junc}
            if body & hold or min(dist.get(n, 0) for n in body) > DD: continue
            drop |= body
        if not drop: return keep
        keep -= drop


def flat_patch_faces(cur, planes, M):
    """Faces of M that finish() closed with a flat fan: holes that are not cuts, and cuts below 1.2 mm."""
    from stage2 import boundary_edges, loops_from_edges
    from stage3 import poly_area
    cents = []
    for lp in loops_from_edges(boundary_edges(cur.faces)):
        P = cur.vertices[lp]
        pl = [q for q in planes if np.abs((P - q["origin"]) @ q["axis"]).max() < 1e-3]
        if not pl or (not pl[0]["kind"].startswith("inlet") and 2 * np.sqrt(poly_area(P, pl[0]["axis"]) / np.pi) < 1.2):
            cents.append(P.mean(0))
    if not cents: return np.zeros(len(M.faces), bool)
    d, _ = cKDTree(np.array(cents)).query(M.vertices)
    return (d < 1e-6)[M.faces].any(1)


def erase_and_fill(M, fmask, rings=1, steps=60, protect=None):
    """Meshmixer-style erase and fill, done locally: delete the flat patches plus `rings` rings of faces around them,
    close each hole (pymeshlab), then fair only the new vertices (Laplacian, the old surface stays fixed). The global
    0.4 mm remesh afterwards gives the patch the same edge length as the rest."""
    if not fmask.any(): return M
    import pymeshlab as pml
    F = M.faces; sel = fmask.copy()
    for _ in range(rings):   # one ring = every face sharing a vertex with the selection
        vs = np.zeros(len(M.vertices), bool); vs[F[sel].ravel()] = True; sel = vs[F].any(1)
        if protect is not None: sel &= ~protect
    keepF = F[~sel]; nold = len(M.vertices)
    ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(M.vertices, keepF))
    ms.meshing_close_holes(maxholesize=1000, selfintersection=False, refinehole=True, refineholeedgelen=pml.PureValue(0.4))
    m = ms.current_mesh(); V, F2 = m.vertex_matrix().copy(), m.face_matrix()
    # vertices on the kept faces stay; all others (new ones from the hole refinement) are faired
    old = np.zeros(len(V), bool)
    k = cKDTree(M.vertices[np.unique(keepF)]); d, _ = k.query(V); old = d < 1e-9
    E = trimesh.Trimesh(V, F2, process=False).edges_unique; nb = np.bincount(E.ravel(), minlength=len(V)).astype(float)
    for _ in range(steps):
        acc = np.zeros_like(V); np.add.at(acc, E[:, 0], V[E[:, 1]]); np.add.at(acc, E[:, 1], V[E[:, 0]])
        V[~old] = (acc / np.maximum(nb, 1)[:, None])[~old]
    out = trimesh.Trimesh(V, F2, process=True)
    print(f"erase and fill: {int(fmask.sum())} flat-patch faces + {rings} rings replaced ({int((~old).sum())} new vertices), watertight {out.is_watertight}")
    return out


def thin_or_gap_faces(M, tmin=0.6, gmin=0.3):
    """Faces whose wall-to-wall thickness (ray inward) is below tmin, or whose clearance to another part of the
    surface (ray outward) is below gmin: thin sheets, and vessels pressed against each other or against an extension.
    Both give degenerate cells after the polyhedra conversion."""
    out = np.zeros(len(M.faces), bool)
    for sgn, lim in ((-1.0, tmin), (1.0, gmin)):
        o = M.triangles_center + sgn * 1e-3 * M.face_normals; d = sgn * M.face_normals
        batch = 1000
        for s in range(0, len(o), batch):
            sl = slice(s, s + batch)
            loc, ri, _ = M.ray.intersects_location(o[sl], d[sl], multiple_hits=False)
            out[s + ri[np.linalg.norm(loc - o[sl][ri], axis=1) < lim]] = True
    return out


def final_cleanup(S, caps, rounds=2):
    """Last pass on the finished surface: erase and fill thin walls and narrow gaps (caps protected)."""
    for k in range(rounds):
        mark = thin_or_gap_faces(S)
        cc = S.triangles_center; guard = np.zeros(len(S.faces), bool)
        for c, ax, r in caps:
            guard |= (np.abs((cc - c) @ ax) < 0.6) & (np.linalg.norm(cc - c, axis=1) < 1.5 * r)
        mark &= ~guard
        print(f"final clean-up: {int(mark.sum())} thin-wall or narrow-gap faces (round {k})")
        if not mark.any(): break
        S = erase_and_fill(S, mark, protect=guard); S = repair(S.vertices, S.faces)
    return S


def fix_self_intersections(S, caps, radius=1.2, rounds=3):
    """Touching vessels leave self-intersections or near-contacts that give degenerate cells after the polyhedra
    conversion. Erase and fill the wall within `radius` mm of every self-intersecting face (caps protected)."""
    import pymeshlab as pml
    for k in range(rounds):
        ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(S.vertices, S.faces))
        ms.compute_selection_by_self_intersections_per_face()
        bad = ms.current_mesh().face_selection_array()
        if not bad.any():
            print(f"self-intersections: none (round {k})"); return S
        cc = S.triangles_center; d, _ = cKDTree(cc[bad]).query(cc); mark = d < radius
        guard = np.zeros(len(S.faces), bool)
        for c, ax, r in caps:
            guard |= (np.abs((cc - c) @ ax) < 0.6) & (np.linalg.norm(cc - c, axis=1) < 1.5 * r)
        print(f"self-intersections: {int(bad.sum())} faces, erase and fill {int((mark & ~guard).sum())} (round {k})")
        S = erase_and_fill(S, mark & ~guard, protect=guard)
        S = repair(S.vertices, S.faces)
    return S


def smooth_joints(S, joints, steps):
    """Smooth transition between each vessel and its straight extension: Taubin smoothing (no shrinkage) of the wall
    from 2 radii inside the vessel to 1 radius along the extension, within 1.8 radii of the axis. The cap and the rest
    of the extension are not touched, so the opening stays flat and keeps its area."""
    V = S.vertices; sel = np.zeros(len(V), bool)
    for c, ax, r in joints:
        tt = (V - c) @ ax; rr = np.linalg.norm(V - c - np.outer(tt, ax), axis=1)
        sel |= (tt > -2.0 * r) & (tt < 1.0 * r) & (rr < 1.8 * r)
    E = S.edges_unique; nb = np.bincount(E.ravel(), minlength=len(V)).astype(float)
    def lap(X):   # umbrella operator: mean of the neighbours minus the vertex
        acc = np.zeros_like(X); np.add.at(acc, E[:, 0], X[E[:, 1]]); np.add.at(acc, E[:, 1], X[E[:, 0]])
        return acc / nb[:, None] - X
    X = V.copy(); m_ = sel[:, None]
    for _ in range(steps):   # Taubin lambda/mu: smooths without shrinking; only the selected vertices move
        X = X + 0.5 * lap(X) * m_
        X = X - 0.53 * lap(X) * m_
    out = trimesh.Trimesh(X, S.faces, process=False)
    print(f"joint smoothing: {int(sel.sum())} vertices, {steps} Taubin steps, watertight {out.is_watertight}")
    return out


def main():
    global DD, RAD
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("stl"); ap.add_argument("landmarks"); ap.add_argument("outdir"); ap.add_argument("date")
    ap.add_argument("--pitch", type=float, default=0.3); ap.add_argument("--png", action="store_true")
    ap.add_argument("--crop-length", type=float, default=DD,
                    help="outlet path distance from the CoW hubs in mm (default 45, project recipe)")
    ap.add_argument("--r-out", type=float, default=R_OUT, help="minimum skeleton radius of a frontier vessel that becomes an outlet")
    ap.add_argument("--diagnose-only", action="store_true",
                    help="report all outlet-frontier candidates and stop before surface cuts/cleanup")
    ap.add_argument("--keep-side-branches", action="store_true",
                    help="keep dead-end branches that end inside the crop (closed flat, as D1/D2); default: remove them")
    ap.add_argument("--sheet", type=float, default=0.6, help="erase and fill surface sheets thinner than this (mm, 0 = off)")
    ap.add_argument("--joint-smooth", type=int, default=30, help="Taubin steps on the vessel-extension joints (0 = off)")
    a = ap.parse_args()
    DD = a.crop_length
    lm = json.load(open(a.landmarks)); out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    s = skeleton(a.stl, a.pitch); pts, rad, G0 = s["pts"], s["rad"], s["G"]
    nodes = np.array(list(G0)); tree = cKDTree(pts[nodes]); nn = lambda p: int(nodes[tree.query(np.asarray(p, float))[1]])
    hubs = [nn(h) for h in lm["hubs"]]
    ica_st = [nn(p) for p in lm["inlets"]["ICA"]]; ba_st = nn(lm["inlets"]["BA"])
    near_hub = lambda st: min(hubs[:2], key=lambda h: np.linalg.norm(pts[h] - pts[st]))
    stumps = [("inlet_ICA", st, near_hub(st)) for st in ica_st] + [("inlet_BA", ba_st, hubs[2])]
    # a stump may sit inside a vessel (e.g. on the basilar above the vertebral junction): drop what lies beyond it
    G0 = G0.copy()
    for _, st, h in stumps:
        if G0.degree(st) < 2: continue
        H_ = G0.copy(); H_.remove_node(st)
        far = [c for c in nx.connected_components(H_) if not (set(hubs) & c)]
        G0.remove_nodes_from(set().union(*far) if far else set())
        print(f"   stump {np.round(pts[st], 1)} inside a vessel: {sum(len(c) for c in far)} skeleton nodes beyond it removed")
    G, keep, dist, pred, trunks, protected = crop(pts, rad, G0, hubs, stumps)
    print(f"skeleton {G0.number_of_nodes()} nodes, after pruning {G.number_of_nodes()}, kept {len(keep)}")

    front = [n for n in keep if dist.get(n, 1e9) <= DD and n not in protected
             and any(dist.get(nb, 1e9) > DD and nb not in protected for nb in G[n])]
    groups = group_frontier(front, G, pts, rad)
    RAD = rad
    if not a.keep_side_branches:
        keep, nb_ = break_extra_loops(G, keep, hubs, dist)
        print(f"   loops outside the ring broken: {nb_}")
        front = [n for n in keep if dist.get(n, 1e9) <= DD and n not in protected
                 and any(dist.get(nb, 1e9) > DD and nb not in protected for nb in G[n])]
        groups = group_frontier(front, G, pts, rad)
    print(f"   outlet frontier candidates: {len(groups)} (r-out threshold {a.r_out:.2f} mm)")
    for i, g in enumerate(groups, 1):
        n = g[0]
        root = pred[n][0]
        hub_i = next((j for j, h in enumerate(hubs) if h == root), -1)
        print(f"      {i:02d}: xyz={np.round(pts[n], 1)} r={rad[n]:.2f} mm  hub={hub_i} path={dist.get(n, np.nan):.1f} mm  {'KEEP' if rad[n] >= a.r_out else 'below threshold'}")
    if a.diagnose_only:
        return
    groups = [g for g in groups if rad[g[0]] >= a.r_out]
    if not a.keep_side_branches:   # secondary vessels: dead ends with no outlet are removed, not closed flat
        keep = prune_side_branches(G, keep, {g[0] for g in groups}, protected, dist)
        print(f"   side branches removed: kept {len(keep)} skeleton nodes")

    m = trimesh.load(a.stl, force="mesh"); m = max(m.split(only_watertight=False), key=lambda p: len(p.faces))
    asg = assign_vertices(m.vertices, pts, rad)
    km = np.zeros(len(pts), bool); km[list(keep)] = True
    K = trimesh.Trimesh(m.vertices, m.faces[km[asg[m.faces]].all(1)], process=False); K.remove_unreferenced_vertices()
    K = max(K.split(only_watertight=False), key=lambda p: len(p.faces))
    Gk = G.subgraph(keep)

    cuts = []
    for g in groups:
        n = g[0]
        best, back = refine_retry(K, pts, rad, pred[n], n)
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
    fm = flat_patch_faces(cur, planes, M)
    if a.sheet > 0:
        sh = sheet_faces(M, a.sheet); print(f"   thin sheets (< {a.sheet} mm wall to wall): {int(sh.sum())} faces")
        fm |= sh
    # never erase the straight extensions or their caps (the openings must keep their exact area)
    cc = M.triangles_center; guard = np.zeros(len(M.faces), bool)
    for op in openings:
        ax = op["axis"]; r = op["diameter"] / 2; c0 = op["centre_cut"]
        tt = (cc - c0) @ ax; rr = np.linalg.norm(cc - c0 - np.outer(tt, ax), axis=1)
        guard |= (tt > -0.5 * r) & (tt < op["ext_len"] + 0.1) & (rr < 1.5 * r)
    print(f"   faces protected on extensions: {int((fm & guard).sum())} of {int(fm.sum())} marked")
    M = erase_and_fill(M, fm & ~guard, protect=guard)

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
    if a.joint_smooth:
        S = smooth_joints(S, [(T(op["centre_cut"]), R @ op["axis"], op["diameter"] / 2) for op in openings], a.joint_smooth)

    caps_ = [(T(op["centre_end"]), R @ op["axis"], op["diameter"] / 2) for op in openings]
    S = final_cleanup(S, caps_)
    S = fix_self_intersections(S, caps_)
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
        cap_area = float(S.area_faces[cap].sum())
        ops.append(dict(name=nm_, type="inlet" if nm_.startswith("inlet") else "outlet", centre_mm=[round(float(v), 3) for v in c],
                        outward_normal=[round(float(v), 4) for v in ax], equivalent_diameter_mm=round(float(op["diameter"]), 3),
                        area_mm2=round(cap_area, 3), section_area_mm2=round(float(op["area"]), 3),
                        straight_extension_mm=round(float(op["ext_len"]), 1), cap_faces=int(cap.sum())))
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
                landmarks_source_frame=lm, x_flipped_to_put_basilar_posterior=flipped, crop_length_mm=DD,
                recipe="tools/healthy-surface/make_cfd_surface.py (crop %.1f mm, pitch %.2f mm)" % (DD, a.pitch))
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
