"""Cut a false bridge between two touching vessels (e.g. two A2s that touch distal to the AComm) and close both walls.

The bridge is the skeleton link (between two junctions) nearest to --at. The wall faces assigned to its interior
skeleton nodes, plus `--rings` rings around them, are deleted. Each of the holes this leaves on the two vessels is
closed (pymeshlab, refined to 0.4 mm), the new vertices are faired, and the patch and 1 mm around it get a light
Taubin smoothing.

    python cut_bridge.py <in.stl> <out.stl> --at X Y Z [--at X Y Z ...] [--rings 2] [--allow-end]
--allow-end: the link may also end free (a dead-end vessel, e.g. a non-CoW branch to remove; H2 SCAs, 14/11/2026).
Check afterwards that the link is gone (skeleton loops) and that no other vessel was touched.
"""
import argparse, sys
from pathlib import Path
import numpy as np, trimesh, networkx as nx
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "surface-remesh"))
from skeleton_graph import reduced                       # noqa: E402
from fill_dents import skeleton_mesh, taubin             # noqa: E402
from stage2 import assign_vertices                       # noqa: E402
from make_cfd_surface import erase_and_fill, repair      # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl"); ap.add_argument("out")
    ap.add_argument("--at", type=float, nargs=3, action="append", required=True)
    ap.add_argument("--rings", type=int, default=2)
    ap.add_argument("--allow-end", action="store_true", help="also links with a free end (remove a dead-end vessel)")
    a = ap.parse_args()
    M = trimesh.load(a.stl, force="mesh")
    pts, rad, G = skeleton_mesh(M, 0.25)
    nodes = np.array(list(G)); asg = nodes[assign_vertices(M.vertices, pts[nodes], rad[nodes])]
    mark = np.zeros(len(M.faces), bool)
    for p in a.at:
        p = np.array(p)
        best = None
        for u, v, e in reduced(G).edges(data=True):
            if not a.allow_end and (G.degree(u) < 3 or G.degree(v) < 3): continue   # a bridge joins two junctions
            d = np.linalg.norm(pts[e["path"]] - p, axis=1).min()
            if best is None or d < best[0]: best = (d, u, v, e)
        d, u, v, e = best
        inner = [n for n in e["path"] if n not in (u, v) or G.degree(n) == 1]
        print(f"bridge near {p}: {pts[u].round(1)} - {pts[v].round(1)}, length {e['L']:.1f} mm, mean radius "
              f"{rad[e['path']].mean():.2f} mm, {d:.1f} mm from the given point")
        nm = np.zeros(len(pts), bool); nm[inner] = True
        mark |= nm[asg[M.faces]].any(1)
    print(f"faces on the bridge: {int(mark.sum())}")
    T = erase_and_fill(M, mark, rings=a.rings, steps=80)
    T = repair(T.vertices, T.faces)
    # light smoothing of the patches
    d, _ = cKDTree(M.vertices[np.unique(M.faces[mark])]).query(T.vertices)
    T = trimesh.Trimesh(taubin(T.vertices, T.faces, d < 1.5, 15), T.faces, process=False)
    T = repair(T.vertices, T.faces)
    T.export(a.out)
    print(f"wrote {a.out}: faces {len(T.faces)} watertight {T.is_watertight} volume {T.volume / 1000:.3f} mL")


if __name__ == "__main__":
    main()
