"""Rebuild a vessel surface as a smooth implicit surface: fills bites and necks, removes flaps, keeps the flat caps.

For a CFD surface damaged by hand editing (H2, 12/11/2026: bitten vessel ends, ragged necks, flaps). Steps:
1. signed distance of the surface on a grid (`--h`, default 0.2 mm): voxel distance transform, exact point-to-triangle
   distance within 2 h + 0.2 mm of the wall (keeps thin gaps between vessels open)
2. centrelines: voxel skeleton of the surface; spurs shorter than their junction radius + 1.5 mm removed. Radius per
   node = median distance to the wall vertices assigned to it (an equivalent radius, not the inscribed one), then a
   running median along each vessel (+-`--window` mm) so a bite or a neck does not lower it; coordinates smoothed
   (Gaussian, 1 mm)
3. two tube fields from the centrelines (union of round cones between centreline points):
   inner tube = `--fill` x radius (default 0.9), outer tube = `--trim` x radius + `--trim-add` mm (defaults 1.5, 0.3)
   field = max( min(surface, inner tube), outer tube ): material is added where the wall dips inside the inner tube
   (bites, necks) and removed where it sticks out beyond the outer tube (flaps).
4. each opening: a cylinder of `--fill` x the opening's radius along the whole straight extension (fills notches
   there) and one of the full radius from 2 mm inside to 2 mm outside the cap plane are added, then
   the field is smoothed (Gaussian, `--sigma` mm) and cut by the cap plane, so caps stay flat with the same area
5. marching cubes, 0.4 mm remesh with features kept (stage4.remesh), repair; each extension re-sliced 0.6 mm below
   its cap and closed flat (sharp rim), remeshed again at 0.4 mm; openings JSON (areas from the section just below each cap)

    python smooth_rebuild.py <in.stl> <openings.json> <out.stl> <out_openings.json> [--h 0.2] [--sigma 0.25]
                             [--fill 0.9] [--trim 1.5] [--window 2.5]
H2 (12/11/2026): --sigma 0.2 --trim 1.3
Full tube reconstruction (H1, 15/11/2026): --fill 1 --trim 1 --trim-add 0 gives field = tube field, i.e. the whole
surface is rebuilt from the centrelines and the smoothed radius (--window, --r-smooth); calibre jumps are removed.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, trimesh, networkx as nx
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage import measure

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "surface-remesh"))
from skeleton_graph import reduced                       # noqa: E402
from fill_dents import skeleton_mesh                     # noqa: E402
from stage2 import assign_vertices                       # noqa: E402
from stage4 import remesh                                # noqa: E402
from make_cfd_surface import repair                      # noqa: E402


def surface_sdf(M, org, shape, h):
    occ = M.voxelized(h).fill(); m = occ.matrix; o = occ.transform[:3, 3]
    g = np.zeros(shape, bool); off = np.round((o - org) / h).astype(int)
    sl = tuple(slice(max(0, off[i]), min(shape[i], off[i] + m.shape[i])) for i in range(3))
    sm = tuple(slice(sl[i].start - off[i], sl[i].stop - off[i]) for i in range(3))
    g[sl] = m[sm]
    sdf = (ndi.distance_transform_edt(~g) - ndi.distance_transform_edt(g)).astype(np.float32) * h
    # trimesh's filled voxels include every voxel the wall touches, so the voxel surface sits about h/2 outside the
    # real wall: shift the field by the measured excess (occupied volume - mesh volume) / wall area
    shift = (g.sum() * h ** 3 - M.volume) / M.area
    print(f"voxel surface offset corrected: {shift:.3f} mm")
    sdf += np.float32(shift)
    # exact distance near the wall (closest point on the triangles), so gaps of a few tenths of a mm between vessels
    # separated by hand stay open at this grid size; sign from the closest face's normal
    band = np.argwhere(np.abs(sdf) < 2 * h + 0.2); X = org + band * h
    d = np.empty(len(band), np.float32)
    for s in range(0, len(X), 200000):
        cp, dist, tri = trimesh.proximity.closest_point(M, X[s:s + 200000])
        sg = np.sign(np.einsum("ij,ij->i", X[s:s + 200000] - cp, M.face_normals[tri]))
        sg[sg == 0] = 1; d[s:s + 200000] = sg * dist
    sdf[tuple(band.T)] = d
    print(f"exact distance at {len(band)} grid points near the wall")
    return sdf


def centrelines(M, window, r_smooth=0.0):
    pts, rad, G = skeleton_mesh(M, 0.25)
    while True:   # spurs
        R = reduced(G); cut = []
        for u, v, e in R.edges(data=True):
            if (R.degree(u) == 1) == (R.degree(v) == 1): continue
            j = v if R.degree(u) == 1 else u
            if e["L"] < rad[j] + 1.5: cut += [n for n in e["path"] if n != j]
        if not cut: break
        G.remove_nodes_from(cut)
    nodes = np.array(list(G)); a = nodes[assign_vertices(M.vertices, pts[nodes], rad[nodes])]
    dist = np.linalg.norm(M.vertices - pts[a], axis=1)
    req = rad.copy()
    order = np.argsort(a); sa = a[order]; sd = dist[order]; b = np.r_[0, np.flatnonzero(np.diff(sa)) + 1, len(sa)]
    for i in range(len(b) - 1): req[sa[b[i]]] = max(rad[sa[b[i]]], float(np.median(sd[b[i]:b[i + 1]])))
    paths = []
    for u, v, e in reduced(G).edges(data=True):
        p = np.array(e["path"]); P = pts[p]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        r = np.array([np.median(req[p][np.abs(s - si) <= window]) for si in s])
        if r_smooth > 0 and len(p) > 2:   # then a Gaussian average along the vessel: no steps left by the median
            r = np.array([np.average(r, weights=np.exp(-0.5 * ((s - si) / r_smooth) ** 2)) for si in s])
        if len(p) > 4:   # smooth the interior points, keep the ends (junctions) fixed
            Ps = np.array([np.average(P, axis=0, weights=np.exp(-0.5 * ((s - si) / 1.0) ** 2)) for si in s])
            Ps[0], Ps[-1] = P[0], P[-1]; P = Ps
        paths.append((P, r))
    return paths


def tube_field(paths, org, shape, h, factor, add, k):
    """Union (hard minimum) of round cones along the centrelines, radius factor * r + add. (A log-sum-exp smooth union
    inflated the tubes: consecutive cones overlap, so it lowered the field by about k log n.) The Gaussian smoothing
    of the final field rounds the junctions."""
    acc = np.full(shape, 1e3, np.float32)
    for P, r in paths:
        rr = factor * r + add
        for i in range(len(P) - 1):
            a, b, ra, rb = P[i], P[i + 1], rr[i], rr[i + 1]
            pad = max(ra, rb) + 4 * k + h
            lo = np.maximum(np.floor((np.minimum(a, b) - pad - org) / h).astype(int), 0)
            hi = np.minimum(np.ceil((np.maximum(a, b) + pad - org) / h).astype(int) + 1, shape)
            if (hi <= lo).any(): continue
            gx, gy, gz = [org[d] + h * np.arange(lo[d], hi[d]) for d in range(3)]
            X = np.stack(np.meshgrid(gx, gy, gz, indexing="ij"), -1)
            ab = b - a; L2 = max(ab @ ab, 1e-12); t = np.clip(((X - a) @ ab) / L2, 0, 1)
            d = np.linalg.norm(X - (a + t[..., None] * ab), axis=-1) - (ra + t * (rb - ra))
            sub = acc[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
            np.minimum(sub, d.astype(np.float32), out=sub)
    return acc


def cylinder_field(c, ax, r, org, shape, h, t0=-2.0, t1=2.0):
    """SDF of a capped cylinder along ax from t0 to t1 around centre c (local box only); +inf elsewhere."""
    f = np.full(shape, np.inf, np.float32)
    ends = [c + ax * t0, c + ax * t1]; pad = r + 1.0
    lo = np.maximum(np.floor((np.minimum(*ends) - pad - org) / h).astype(int), 0)
    hi = np.minimum(np.ceil((np.maximum(*ends) + pad - org) / h).astype(int) + 1, shape)
    gx, gy, gz = [org[d] + h * np.arange(lo[d], hi[d]) for d in range(3)]
    X = np.stack(np.meshgrid(gx, gy, gz, indexing="ij"), -1); t = (X - c) @ ax
    rad = np.linalg.norm(X - c - t[..., None] * ax, axis=-1)
    f[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]] = np.maximum(rad - r, np.maximum(t0 - t, t - t1))
    return f


def section_near(T, p, ax):
    """Area of the section polygon of T by the plane (p, ax) that is closest to p."""
    from shapely.geometry import Point
    pl, Mx = T.section(plane_origin=p, plane_normal=ax).to_2D()
    q = trimesh.transform_points(p[None], np.linalg.inv(Mx))[0][:2]
    return float(min(pl.polygons_full, key=lambda g: g.distance(Point(q))).area)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl"); ap.add_argument("openings"); ap.add_argument("out"); ap.add_argument("out_openings")
    ap.add_argument("--h", type=float, default=0.2); ap.add_argument("--sigma", type=float, default=0.25)
    ap.add_argument("--fill", type=float, default=0.9); ap.add_argument("--trim", type=float, default=1.5)
    ap.add_argument("--window", type=float, default=2.5)
    ap.add_argument("--trim-add", type=float, default=0.3, help="mm added to the outer tube radius")
    ap.add_argument("--r-smooth", type=float, default=0.0,
                    help="Gaussian sigma (mm) for the radius along each vessel after the running median (0 = off)")
    a = ap.parse_args()
    meta = json.load(open(a.openings)); ops = meta["openings"]
    M = trimesh.load(a.stl, force="mesh"); h = a.h
    org = M.bounds[0] - 3.0; shape = tuple(np.ceil((M.bounds[1] + 3.0 - org) / h).astype(int) + 1)
    print(f"grid {shape} at {h} mm")
    S = surface_sdf(M, org, shape, h)
    paths = centrelines(M, a.window, a.r_smooth); print(f"centrelines: {len(paths)} vessel segments")
    Tin = tube_field(paths, org, shape, h, a.fill, 0.0, 0.3)
    Tout = tube_field(paths, org, shape, h, a.trim, a.trim_add, 1.0)
    added = (Tin < 0) & (S > 0); removed = (S < 0) & (Tout > 0)
    print(f"bites/necks filled: {added.sum() * h ** 3:.1f} mm3; flaps trimmed: {removed.sum() * h ** 3:.1f} mm3")
    F = np.maximum(np.minimum(S, Tin), Tout)
    for o in ops:   # carry each extension 2 mm past its cap so smoothing does not round the cap edge
        c = np.array(o["centre_mm"]); ax = np.array(o["outward_normal"]); r = o["equivalent_diameter_mm"] / 2
        F = np.minimum(F, cylinder_field(c, ax, r, org, shape, h))
        # fill notches in the straight extension itself (the centreline tubes stop short of the cap)
        F = np.minimum(F, cylinder_field(c, ax, a.fill * r, org, shape, h, t0=-o["straight_extension_mm"], t1=0.0))
    F = ndi.gaussian_filter(F, a.sigma / h)
    for o in ops:   # flat caps: cut by each cap plane near its extension
        c = np.array(o["centre_mm"]); ax = np.array(o["outward_normal"]); r = o["equivalent_diameter_mm"] / 2
        cyl = cylinder_field(c, ax, 1.6 * r, org, shape, h, t0=-0.5, t1=6.0)
        near = np.isfinite(cyl) & (cyl < 0)
        idx = np.argwhere(near); X = org + idx * h; t = (X - c) @ ax
        F[tuple(idx.T)] = np.maximum(F[tuple(idx.T)], t.astype(np.float32))
    V, Fc, _, _ = measure.marching_cubes(F, 0.0, spacing=(h, h, h)); V += org
    T = trimesh.Trimesh(V, Fc[:, ::-1], process=True)
    T = max(T.split(only_watertight=False), key=lambda p: len(p.faces))
    if T.volume < 0: T.invert()
    print(f"marching cubes: faces {len(T.faces)} watertight {T.is_watertight} volume {T.volume / 1000:.3f} mL")
    V2, F2 = remesh(T.vertices, T.faces, 0.4)
    T = repair(V2, F2)
    # marching cubes bevels the cap rim over about one voxel: cut each extension 0.6 mm below its cap and close it
    # flat again (fix_edited_surface.rebuild), so the cap is sharp and covers the whole lumen
    from fix_edited_surface import rebuild
    for o in ops:
        T, _ = rebuild(T, o, keep=max(o["straight_extension_mm"] - 0.6, 0.5))
    T = repair(T.vertices, T.faces)
    V3, F3 = remesh(T.vertices, T.faces, 0.4)   # the re-slice leaves slivers; features (cap rims) are kept
    T = repair(V3, F3)
    new = []
    for o in ops:   # opening area = section 0.3 mm below the cap (cap-face counts miss the remeshed rim)
        c = np.array(o["centre_mm"]); ax = np.array(o["outward_normal"])
        A = section_near(T, c - 0.3 * ax, ax)
        new.append(dict(o, area_mm2=round(A, 3), equivalent_diameter_mm=round(2 * np.sqrt(A / np.pi), 3)))
        print(f"   {o['name']:16s} area {A:6.2f} mm2 (before {o['area_mm2']})")
    T.export(a.out)
    meta = dict(meta, openings=new, faces=len(T.faces), watertight=bool(T.is_watertight), volume_mL=round(T.volume / 1000, 4),
                rebuilt_with=f"tools/healthy-surface/smooth_rebuild.py (h {h}, sigma {a.sigma}, fill {a.fill}, trim {a.trim}, "
                             f"trim-add {a.trim_add}, window {a.window}, r-smooth {a.r_smooth})")
    json.dump(meta, open(a.out_openings, "w"), indent=2)
    print(f"wrote {a.out}: faces {len(T.faces)} watertight {T.is_watertight} volume {T.volume / 1000:.3f} mL")


if __name__ == "__main__":
    main()
