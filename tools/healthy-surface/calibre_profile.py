"""Calibre along every vessel of a surface: where does the lumen jump (thin - thick - thin)?

For each vessel segment between junctions of the surface skeleton, the local radius (median distance from the
centreline point to its wall vertices) is compared with the vessel's own running median over +-4 mm. A "jump" is a
point whose radius differs from that median by more than --tol (default 25 %). Segments shorter than 3 mm and the
2 mm next to each junction (where the wall flares) are skipped.

    python calibre_profile.py <surface.stl> [<surface2.stl> ...] [--tol 0.25] [--png out.png]
Prints per surface: number of segments, points checked, share of points that jump, the worst ratio, and the
coefficient of variation of the radius along each vessel (median over vessels). With --png, plots radius against
path length for the 8 longest vessels of each surface.
"""
import argparse, sys
from pathlib import Path
import numpy as np, trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "surface-remesh"))
from skeleton_graph import reduced          # noqa: E402
from fill_dents import skeleton_mesh        # noqa: E402
from stage2 import assign_vertices          # noqa: E402


def profiles(M):
    pts, rad, G = skeleton_mesh(M, 0.25)
    nodes = np.array(list(G)); a = nodes[assign_vertices(M.vertices, pts[nodes], rad[nodes])]
    dist = np.linalg.norm(M.vertices - pts[a], axis=1)
    req = rad.copy()
    o = np.argsort(a); sa = a[o]; sd = dist[o]; b = np.r_[0, np.flatnonzero(np.diff(sa)) + 1, len(sa)]
    for i in range(len(b) - 1): req[sa[b[i]]] = float(np.median(sd[b[i]:b[i + 1]]))
    out = []
    for u, v, e in reduced(G).edges(data=True):
        p = np.array(e["path"]); P = pts[p]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if s[-1] < 3: continue
        out.append((s, req[p]))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("stl", nargs="+")
    ap.add_argument("--tol", type=float, default=0.25); ap.add_argument("--png")
    a = ap.parse_args(); allp = {}
    for f in a.stl:
        M = trimesh.load(f, force="mesh"); P = profiles(M); allp[f] = P
        n = jumps = 0; worst = 1.0; cvs = []
        for s, r in P:
            keep = (s > 2) & (s < s[-1] - 2)
            if keep.sum() < 3: continue
            med = np.array([np.median(r[np.abs(s - si) <= 4]) for si in s])
            q = r[keep] / med[keep]; n += len(q); jumps += int((np.abs(q - 1) > a.tol).sum())
            worst = max(worst, float(np.max(np.maximum(q, 1 / q)))); cvs.append(float(np.std(r[keep]) / np.mean(r[keep])))
        print(f"{Path(f).name}: {len(P)} segments, {n} points, jumps >{a.tol:.0%}: {jumps} ({jumps / max(n, 1):.1%}), "
              f"worst ratio {worst:.2f}, median CV along a vessel {np.median(cvs):.3f}")
    if a.png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, len(allp), figsize=(6 * len(allp), 4), squeeze=False)
        for k, (f, P) in enumerate(allp.items()):
            for s, r in sorted(P, key=lambda x: -x[0][-1])[:8]: ax[0, k].plot(s, 2 * r, lw=1)
            ax[0, k].set_title(Path(f).name, fontsize=8); ax[0, k].set_xlabel("path length (mm)")
            ax[0, k].set_ylabel("local diameter (mm)")
        fig.tight_layout(); fig.savefig(a.png, dpi=110); print("wrote", a.png)


if __name__ == "__main__":
    main()
