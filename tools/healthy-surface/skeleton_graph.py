"""Voxel skeleton graph of a vessel surface (generalises tools/surface-remesh/skeleton.py + graphlib.py).

build(stl, pitch) -> dict(pts, rad, G): G = networkx graph on skeleton voxels, edge weight w (mm), rad = distance
to the wall (mm). Largest connected piece of the surface only.
CLI: python skeleton_graph.py <surface.stl> <out.pkl> [pitch=0.3] [png]  -> also a labelled plot of the junctions
and ends, used to read the landmarks (ICA termini, basilar tip, inlet ends) by eye.
"""
import sys, pickle
import numpy as np, trimesh, networkx as nx
from scipy import ndimage as ndi
from skimage.morphology import skeletonize


def build(stl, pitch=0.3):
    m = trimesh.load(stl, force="mesh")
    m = max(m.split(only_watertight=False), key=lambda p: len(p.faces))
    vox = m.voxelized(pitch).fill(); occ = vox.matrix.copy(); org = vox.transform[:3, 3]
    dt = ndi.distance_transform_edt(np.pad(occ, 1))[1:-1, 1:-1, 1:-1] * pitch
    sk = skeletonize(occ)
    idx = np.argwhere(sk); pts = org + idx * pitch; rad = dt[tuple(idx.T)]
    lut = {tuple(i): k for k, i in enumerate(idx)}
    G = nx.Graph()
    for k, i in enumerate(idx):
        for d in [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]:
            j = lut.get((i[0] + d[0], i[1] + d[1], i[2] + d[2]))
            if j is not None and j > k:
                G.add_edge(k, j, w=float(np.linalg.norm(pts[k] - pts[j])))
    G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    return dict(pts=pts, rad=rad, G=G, pitch=pitch)


def reduced(G):
    """Graph of junctions/ends joined by skeleton paths (edge attrs: path, L, r)."""
    R = nx.Graph(); seen = set()
    for n in [n for n in G if G.degree(n) != 2]:
        for nb in G[n]:
            if (n, nb) in seen: continue
            path = [n, nb]; seen.add((n, nb))
            while G.degree(path[-1]) == 2:
                path.append([x for x in G[path[-1]] if x != path[-2]][0])
            seen.add((path[-1], path[-2]))
            R.add_edge(path[0], path[-1], path=path, L=sum(G[path[k]][path[k + 1]]["w"] for k in range(len(path) - 1)))
    return R


if __name__ == "__main__":
    stl, out = sys.argv[1], sys.argv[2]; pitch = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
    s = build(stl, pitch); pickle.dump(s, open(out, "wb"))
    pts, rad, G = s["pts"], s["rad"], s["G"]
    print("skeleton nodes", G.number_of_nodes(), "ends", sum(1 for n in G if G.degree(n) == 1))
    if len(sys.argv) > 4:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        nodes = np.array(list(G)); thick = [n for n in G if G.degree(n) == 1 and rad[n] >= 0.9]
        fig, axs = plt.subplots(1, 2, figsize=(26, 13))
        for a, (i, j) in zip(axs, [(0, 1), (0, 2)]):
            a.scatter(pts[nodes, i], pts[nodes, j], s=2, c=rad[nodes], cmap="viridis", vmax=2.5)
            for n in thick:
                a.plot(pts[n, i], pts[n, j], "rx"); a.text(pts[n, i], pts[n, j], f"{tuple(np.round(pts[n]).astype(int))} r{rad[n]:.1f}", fontsize=6)
            a.set_aspect("equal"); a.grid(alpha=.3); a.set_xlabel("xyz"[i]); a.set_ylabel("xyz"[j])
        plt.tight_layout(); plt.savefig(sys.argv[4], dpi=70)
