"""Restore one vessel branch from the segmentation and open it as a new outlet.

For a branch that the scripted surface or a later edit closed, thinned or dropped (H2, 13/11/2026: the second left
M2, MCA_L_2). Steps:
1. skeleton of the segmentation (voxel pitch 0.3 mm), moved to the ring frame with the transform in the openings JSON
2. branch centreline = shortest skeleton path from the node nearest --start to the node nearest --cut, smoothed
   (Gaussian, 1 mm); the tube starts --skip mm after --start so the junction keeps its own shape
3. calibre: section of the segmentation perpendicular to the centreline every sample, equivalent diameter
   D = 2 sqrt(A / pi), then a running median over +-`--window` mm (sections that also cut a touching vessel are outliers)
4. tube = union of round cones along the centreline with that radius (implicit field, marching cubes, 0.2 mm grid);
   straight extension = cylinder of the radius at the cut, `--ext` diameters long, along the end tangent, from 1 mm
   inside the cut to the cap
5. `--clear R`: first everything of the surface inside a cylinder of radius R from the cut plane to 2 mm beyond the
   cap is removed (an old closed stump that bends away from the new extension would stick out of it)
6. both are added to the surface (pymeshlab boolean union) and the new outlet is added to the openings JSON
   (centre = cap centre, outward normal, equivalent diameter, straight_extension_mm)
The result is NOT finished: the union leaves a sharp joint and an open-ended cap. Run smooth_rebuild.py on it next
(it blends the joint, holds the calibre and cuts every cap flat at its plane).

    python restore_branch.py <in.stl> <openings.json> <segmentation.stl> <out.stl> <out_openings.json>
                             --name outlet_MCA_L_2 --start X Y Z --cut X Y Z [--skip 3] [--window 3] [--ext 3] [--clear 0]
Points are in the ring frame (mm).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, trimesh, networkx as nx
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import Point
from skimage import measure

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from skeleton_graph import build                                   # noqa: E402
from smooth_rebuild import tube_field                              # noqa: E402
from make_cfd_surface import repair                                # noqa: E402
from fix_edited_surface import boolean                             # noqa: E402


def section_d(M, p, t):
    """Equivalent diameter of the section loop of M that contains p (plane through p, normal t)."""
    sec = M.section(plane_origin=p, plane_normal=t)
    if sec is None: return np.nan
    pl, to3 = sec.to_2D(); q = (np.linalg.inv(to3) @ np.r_[p, 1])[:2]
    for g in pl.polygons_full:
        if g.contains(Point(q)): return 2 * np.sqrt(g.area / np.pi)
    return np.nan


def main():
    ap = argparse.ArgumentParser()
    for k in ("stl", "openings", "segmentation", "out", "out_openings"): ap.add_argument(k)
    ap.add_argument("--name", required=True)
    ap.add_argument("--start", type=float, nargs=3, required=True); ap.add_argument("--cut", type=float, nargs=3, required=True)
    ap.add_argument("--skip", type=float, default=3.0); ap.add_argument("--window", type=float, default=3.0)
    ap.add_argument("--clear", type=float, default=0.0, help="radius (mm) of the cylinder cleared beyond the cut")
    ap.add_argument("--ext", type=float, default=3.0, help="extension length in diameters (outlets: 3, as D1/D2)")
    a = ap.parse_args()
    M = trimesh.load(a.stl, force="mesh"); J = json.load(open(a.openings))
    Tr = J["transform_from_source_frame"]; o = np.array(Tr["origin_mm"]); R = np.array(Tr["rotation_rows"])
    seg = trimesh.load(a.segmentation, force="mesh"); seg = trimesh.Trimesh((seg.vertices - o) @ R.T, seg.faces)

    S = build(a.segmentation, 0.3); P = (S["pts"] - o) @ R.T; G = S["G"]
    W = nx.Graph(); W.add_weighted_edges_from((u, v, float(np.linalg.norm(P[u] - P[v]))) for u, v in G.edges())
    nodes = np.array(list(G)); near = lambda p: nodes[np.argmin(np.linalg.norm(P[nodes] - np.array(p), axis=1))]
    pth = nx.shortest_path(W, near(a.start), near(a.cut), weight="weight")
    X = gaussian_filter1d(P[pth], 1.0 / 0.3, axis=0, mode="nearest")
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    t = np.gradient(X, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    D = np.array([section_d(seg, X[i], t[i]) for i in range(len(X))])
    Dm = np.array([np.nanmedian(D[np.abs(s - si) <= a.window]) for si in s])
    print(f"branch {s[-1]:.1f} mm, {len(X)} points; segmentation D (running median) "
          f"{Dm.min():.2f}-{Dm.max():.2f} mm, at the cut {Dm[-1]:.2f} mm")
    for si, di, dm in list(zip(s, D, Dm))[::4]: print(f"   s {si:5.1f}  D {di:.2f}  median {dm:.2f}")

    # tube along the branch
    keep = s >= a.skip; Xt, rt = X[keep], Dm[keep] / 2
    h = 0.2; pad = rt.max() + 1.5; org = Xt.min(0) - pad; shape = np.ceil((Xt.max(0) + pad - org) / h).astype(int) + 1
    F = tube_field([(Xt, rt)], org, shape, h, 1.0, 0.0, 0.0)
    v, f, _, _ = measure.marching_cubes(F, 0.0, spacing=(h, h, h)); tube = trimesh.Trimesh(v + org, f[:, ::-1])
    if tube.volume < 0: tube.invert()
    # straight extension
    tend = X[-1] - X[np.searchsorted(s, s[-1] - 2.0)]; tend /= np.linalg.norm(tend)
    r = float(Dm[-1] / 2); L = a.ext * 2 * r
    cyl = trimesh.creation.cylinder(radius=r, segment=[X[-1] - tend, X[-1] + L * tend], sections=64)
    piece = boolean(tube, cyl, "union")
    if a.clear > 0:
        box = trimesh.creation.cylinder(radius=a.clear, segment=[X[-1], X[-1] + (L + 2) * tend], sections=64)
        V0 = M.volume; M = boolean(M, box, "difference")
        print(f"cleared beyond the cut: {(V0 - M.volume):.1f} mm3")
    N = boolean(M, piece, "union")
    if not N.is_watertight: N = repair(N.vertices, N.faces)
    print(f"union: faces {len(N.faces)} watertight {N.is_watertight} volume {N.volume / 1000:.3f} mL "
          f"(was {M.volume / 1000:.3f})")
    N.export(a.out)
    cap = X[-1] + L * tend
    J["openings"] = [op for op in J["openings"] if op["name"] != a.name] + [dict(
        name=a.name, type="outlet", centre_mm=[round(float(c), 3) for c in cap],
        outward_normal=[round(float(c), 4) for c in tend], equivalent_diameter_mm=round(2 * r, 3),
        area_mm2=round(np.pi * r * r, 3), straight_extension_mm=round(L, 1),
        restored_from_segmentation=dict(start=a.start, cut=a.cut, centreline_mm=round(float(s[-1]), 1)))]
    json.dump(J, open(a.out_openings, "w"), indent=1)
    print(f"wrote {a.out} and {a.out_openings}: {a.name} D {2 * r:.2f} mm, cap at {cap.round(2)}, extension {L:.1f} mm")


if __name__ == "__main__":
    main()
