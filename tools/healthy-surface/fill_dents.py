"""Find and fill dents ("bites") in a vessel surface, then smooth: for hand-edited or rough CFD surfaces.

A dent is wall that sits closer to the centreline than the vessel's own radius just before and after it. The radius is
the inscribed radius of the voxel skeleton, smoothed along each vessel with a running median (window +-W mm). A
running median ignores a short narrowing, so a bite shorter than about W stands out. Oval sections are not flagged,
because the inscribed radius is the smallest one.

Per pass:
1. skeleton (pitch 0.25 mm); for each vessel path between junctions, rf = max(own radius, running median); nodes within
   (junction radius + 1 mm) of a junction are skipped (the inscribed radius jumps there)
2. every wall vertex assigned to a skeleton node (stage2.assign_vertices) with distance < `--ratio` * rf is a dent
   vertex: pushed out along (vertex - node) to rf
3. Taubin smoothing (lambda 0.5, mu -0.53) on the dent vertices and 1.5 mm around them; caps and straight extensions
   are never moved (openings JSON)
Then a light global Taubin (`--global-steps`, off the extensions) takes out faceting left by the edit.

    python fill_dents.py <in.stl> <openings.json> <out.stl> [--passes 3] [--window 2.5] [--ratio 0.85]
                         [--global-steps 10] [--report-only]
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, trimesh, networkx as nx
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "surface-remesh"))
from skeleton_graph import reduced   # noqa: E402
from stage2 import assign_vertices   # noqa: E402
from scipy import ndimage as ndi     # noqa: E402
from skimage.morphology import skeletonize   # noqa: E402


def skeleton_mesh(M, pitch):
    vox = M.voxelized(pitch).fill(); occ = vox.matrix.copy(); org = vox.transform[:3, 3]
    dt = ndi.distance_transform_edt(np.pad(occ, 1))[1:-1, 1:-1, 1:-1] * pitch
    idx = np.argwhere(skeletonize(occ)); pts = org + idx * pitch; rad = dt[tuple(idx.T)]
    lut = {tuple(i): k for k, i in enumerate(idx)}; G = nx.Graph()
    offs = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
    for k, i in enumerate(idx):
        for d in offs:
            j = lut.get((i[0] + d[0], i[1] + d[1], i[2] + d[2]))
            if j is not None and j > k: G.add_edge(k, j, w=float(np.linalg.norm(pts[k] - pts[j])))
    return pts, rad, G


def filtered_radius(pts, rad, G, window):
    rf = rad.copy(); valid = np.zeros(len(pts), bool)
    junc = [n for n in G if G.degree(n) > 2]
    jt = cKDTree(pts[junc]) if junc else None
    for u, v, e in reduced(G).edges(data=True):
        p = np.array(e["path"]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts[p], axis=0), axis=1))]
        if s[-1] < 1.0: continue
        for i, n in enumerate(p):
            w = (s > s[i] - window) & (s < s[i] + window)
            rf[n] = max(rad[n], float(np.median(rad[p[w]])))
        valid[p] = True
    if jt is not None:   # skip the neighbourhood of junctions
        for n in junc:
            near = cKDTree(pts).query_ball_point(pts[n], rad[n] + 1.0); valid[near] = False
    ends = [n for n in G if G.degree(n) == 1]
    for n in ends:
        near = cKDTree(pts).query_ball_point(pts[n], rad[n] + 1.0); valid[near] = False
    return rf, valid


def taubin(V, F, move, steps, lam=0.5, mu=-0.53):
    E = trimesh.Trimesh(V, F, process=False).edges_unique; nb = np.bincount(E.ravel(), minlength=len(V)).astype(float)
    V = V.copy()
    for _ in range(steps):
        for f in (lam, mu):
            acc = np.zeros_like(V); np.add.at(acc, E[:, 0], V[E[:, 1]]); np.add.at(acc, E[:, 1], V[E[:, 0]])
            L = acc / np.maximum(nb, 1)[:, None] - V; V[move] += f * L[move]
    return V


def frozen_vertices(M, ops):
    """Vertices on the caps and straight extensions (never moved)."""
    fr = np.zeros(len(M.vertices), bool)
    for o in ops:
        c = np.array(o["centre_mm"]); ax = np.array(o["outward_normal"]); r = o["equivalent_diameter_mm"] / 2
        t = (M.vertices - c) @ ax; rr = np.linalg.norm(M.vertices - c - np.outer(t, ax), axis=1)
        fr |= (t > -o["straight_extension_mm"] + 0.3) & (t < 0.1) & (rr < 1.8 * r)
    return fr


def dents(M, pitch, window, ratio, fr):
    pts, rad, G = skeleton_mesh(M, pitch)
    rf, valid = filtered_radius(pts, rad, G, window)
    nodes = np.array(list(G)); a = nodes[assign_vertices(M.vertices, pts[nodes], rad[nodes])]
    d = np.linalg.norm(M.vertices - pts[a], axis=1)
    bad = valid[a] & (d < ratio * rf[a]) & ~fr
    return bad, a, d, pts, rf


def report(M, bad, d, rf, a):
    if not bad.any(): print("   no dents"); return
    P = M.vertices[bad]; depth = (rf[a] - d)[bad]
    from scipy.cluster.hierarchy import fcluster, linkage
    L = fcluster(linkage(P, "single"), 1.5, "distance") if len(P) > 1 else np.array([1])
    rows = []
    for k in np.unique(L):
        q = L == k; rows.append((depth[q].max(), P[q].mean(0), q.sum(), np.ptp(P[q], 0).max() if q.sum() > 1 else 0))
    for dm, c, n, sp in sorted(rows, key=lambda r: -r[0])[:25]:
        print(f"   dent at {np.round(c, 1)}: {n} vertices, {sp:.1f} mm long, up to {dm:.2f} mm deep")
    print(f"   {len(rows)} dents, {int(bad.sum())} vertices")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl"); ap.add_argument("openings"); ap.add_argument("out")
    ap.add_argument("--passes", type=int, default=3); ap.add_argument("--window", type=float, default=2.5)
    ap.add_argument("--ratio", type=float, default=0.85); ap.add_argument("--pitch", type=float, default=0.25)
    ap.add_argument("--global-steps", type=int, default=10); ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    ops = json.load(open(a.openings))["openings"]
    M = trimesh.load(a.stl, force="mesh")
    for k in range(a.passes):
        fr = frozen_vertices(M, ops)
        bad, asg, d, pts, rf = dents(M, a.pitch, a.window, a.ratio, fr)
        print(f"pass {k}:"); report(M, bad, d, rf, asg)
        if a.report_only or not bad.any(): break
        V = M.vertices.copy(); u = (V[bad] - pts[asg[bad]]) / np.maximum(d[bad], 1e-9)[:, None]
        V[bad] = pts[asg[bad]] + u * rf[asg[bad]][:, None]
        near = cKDTree(V[bad]).query(V)[0] < 1.5
        V = taubin(V, M.faces, near & ~fr, 20)
        M = trimesh.Trimesh(V, M.faces, process=False)
    if a.report_only: return
    if a.global_steps:
        fr = frozen_vertices(M, ops)
        M = trimesh.Trimesh(taubin(M.vertices, M.faces, ~fr, a.global_steps), M.faces, process=False)
    M.export(a.out)
    print(f"wrote {a.out}: faces {len(M.faces)} watertight {M.is_watertight} volume {M.volume / 1000:.3f} mL")


if __name__ == "__main__":
    main()
