"""Reopen a branch that the surface pipeline closed with a flat cap, and turn it into a new outlet.

Used for the second A2 of AN213 (D2_A, D2_R), which stage 2 cut and closed about 8 mm above the AComA.
1. find the flat cap near --seed (largest planar patch, its normal is the vessel axis)
2. cut the vessel by a plane 0.5-2.5 mm below the cap (most circular section, as in stage2.refine_cut),
   only inside a cylinder of radius --radius around the axis so neighbouring vessels are not touched
3. add a straight prism of the cut section, --ext diameters long, closed with a flat cap (same rule as the other outlets)
4. write the new surface and a copy of the openings JSON with the new opening appended
Pass --plane (printed by a first run) to cut D2_R at exactly the same plane as D2_A, so one openings JSON fits both.

Usage: python tools/surface-remesh/reopen_branch.py <in.stl> <openings_in.json> <out.stl> <openings_out.json>
       --seed x y z --name outlet_ACA_2 [--radius 2.0] [--ext 3] [--plane ox oy oz nx ny nz]
"""
import argparse, json
import numpy as np
import pyvista as pv  # only for the section search
import trimesh

ap = argparse.ArgumentParser()
ap.add_argument("stl"); ap.add_argument("op_in"); ap.add_argument("out"); ap.add_argument("op_out")
ap.add_argument("--seed", type=float, nargs=3, required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--radius", type=float, default=2.0)
ap.add_argument("--ext", type=float, default=3.0)
ap.add_argument("--plane", type=float, nargs=6)
a = ap.parse_args()

t = trimesh.load(a.stl)
c, n, A = t.triangles_center, t.face_normals, t.area_faces
seed = np.array(a.seed)


def section(mesh, o, nn):
    """Closed section loop of the vessel crossing the axis at o: (area, perimeter, centroid)."""
    sl = pv.wrap(mesh).slice(normal=nn, origin=o).connectivity()
    best = None
    for rid in np.unique(sl.point_data["RegionId"]):
        part = sl.extract_points(sl.point_data["RegionId"] == rid, adjacent_cells=False).extract_surface(algorithm="dataset_surface")
        P = part.points; cc = P.mean(0)
        if best is None or np.linalg.norm(cc - o) < best[0]:
            L = part.lines.reshape(-1, 3)[:, 1:]
            area = 0.5 * abs((np.cross(P[L[:, 0]] - cc, P[L[:, 1]] - cc) @ nn).sum())
            per = np.linalg.norm(P[L[:, 0]] - P[L[:, 1]], axis=1).sum()
            best = (np.linalg.norm(cc - o), area, per, cc)
    return best[1:]


if a.plane:
    o, nn = np.array(a.plane[:3]), np.array(a.plane[3:]); nn /= np.linalg.norm(nn)
else:
    near = np.where(np.linalg.norm(c - seed, axis=1) < 1.5)[0]
    best = None
    for i in near:
        sel = np.where((np.linalg.norm(c - c[i], axis=1) < 2.0) & (n @ n[i] > 0.995) & (np.abs((c - c[i]) @ n[i]) < 0.03))[0]
        # a cap is compact; the flat strips on the sides of the straight extensions are not
        compact = np.linalg.norm(c[sel] - c[sel].mean(0), axis=1).max() < 1.3 * np.sqrt(A[sel].sum() / np.pi)
        if compact and (best is None or A[sel].sum() > best[0]):
            best = (A[sel].sum(), c[sel].mean(0), n[i])
    cap_area, cap_c, nn = best
    print(f"closed cap found: area {cap_area:.2f} mm2, centre {np.round(cap_c, 2)}, normal {np.round(nn, 3)}")
    cand = []
    for off in np.arange(0.5, 2.51, 0.25):
        area, per, cc = section(t, cap_c - off * nn, nn)
        cand.append((4 * np.pi * area / per ** 2, off, area, cc))
        print(f"  section {off:.2f} mm below cap: area {area:.2f} mm2, circularity {cand[-1][0]:.3f}")
    # shallowest section that is round (keeps as much of the real vessel as possible)
    circ, off, area, o = next((x for x in cand if x[0] >= 0.95), max(cand))
    print(f"cut {off:.2f} mm below the cap (circularity {circ:.3f})")
print("PLANE", " ".join(f"{v:.5f}" for v in (*o, *nn)))

# 2. take the stub end as one connected piece (faces just below the plane up to the closed end, inside the axis
#    cylinder), slice it at the plane and keep the rest of the surface untouched
d = c - o
pd = d @ nn
radial = np.linalg.norm(d - np.outer(pd, nn), axis=1)
cand = np.where((pd > -0.8) & (radial < a.radius) & (pd < 6.0))[0]
candset = set(cand.tolist())
adj = [(i, j) for i, j in t.face_adjacency if i in candset and j in candset]
comps = trimesh.graph.connected_components(adj, nodes=cand)
top = cand[np.argmax(pd[cand] - radial[cand])]  # on the closed end, near the axis
stub = next(cc_ for cc_ in comps if top in cc_)
rest = t.submesh([np.setdiff1d(np.arange(len(t.faces)), stub)], append=True)
cut = trimesh.intersections.slice_mesh_plane(t.submesh([stub], append=True), plane_normal=-nn, plane_origin=o)
kept = trimesh.util.concatenate([rest, cut])
kept.merge_vertices(digits_vertex=6)
# open boundary = edges used by one face only
eu = kept.edges_sorted
uniq, cnt = np.unique(eu, axis=0, return_counts=True)
E = uniq[cnt == 1]
loops = trimesh.graph.connected_components(E)
for k, lp in enumerate(loops):
    q = kept.vertices[lp]
    print(f"  open loop {k}: {len(q)} points, centre {np.round(q.mean(0), 2)}, max off-plane {np.abs((q - o) @ nn).max():.3f} mm")
assert len(loops) == 1 and np.abs((kept.vertices[loops[0]] - o) @ nn).max() < 1e-3, "expected one planar open loop"

# order the loop
nbr = {}
for i, j in E:
    nbr.setdefault(i, []).append(j); nbr.setdefault(j, []).append(i)
loop = [E[0, 0]]; prev = None
while True:
    nxt = [k for k in nbr[loop[-1]] if k != prev][0]
    if nxt == loop[0]:
        break
    prev = loop[-1]; loop.append(nxt)
ring = kept.vertices[loop]
ring = ring - np.outer((ring - o) @ nn, nn)  # exactly on the plane
cc = ring.mean(0)
area = 0.5 * abs((np.cross(ring - cc, np.roll(ring, -1, 0) - cc) @ nn).sum())
deq = 2 * np.sqrt(area / np.pi)

# 3. straight prism + flat cap
L = a.ext * deq
nseg = int(np.ceil(L / 0.4))
V = [ring + k * L / nseg * nn for k in range(nseg + 1)]
verts = np.vstack(V + [cc + L * nn])
m = len(ring); F = []
for k in range(nseg):
    for i in range(m):
        p0, p1 = k * m + i, k * m + (i + 1) % m
        q0, q1 = p0 + m, p1 + m
        F += [[p0, p1, q1], [p0, q1, q0]]
ctr = len(verts) - 1
for i in range(m):
    F.append([nseg * m + i, nseg * m + (i + 1) % m, ctr])
prism = trimesh.Trimesh(verts, np.array(F), process=False)
out = trimesh.util.concatenate([kept, prism])
out.merge_vertices(digits_vertex=5)
out.remove_unreferenced_vertices()
trimesh.repair.fix_normals(out)
print(f"new opening {a.name}: eq d {deq:.3f} mm, area {area:.3f} mm2, extension {L:.2f} mm; "
      f"watertight {out.is_watertight}, volume {out.volume / 1000:.4f} mL (before {t.volume / 1000:.4f})")
assert out.is_watertight
out.export(a.out)

j = json.load(open(a.op_in))
j["openings"] = [x for x in j["openings"] if x["name"] != a.name]
j["openings"].append({"name": a.name, "type": "outlet", "centre_mm": [round(float(v), 3) for v in cc + L * nn],
                      "outward_normal": [round(float(v), 4) for v in nn], "equivalent_diameter_mm": round(float(deq), 3),
                      "area_mm2": round(float(area), 3), "straight_extension_mm": round(float(L), 2), "cap_faces": m,
                      "note": "reopened with tools/surface-remesh/reopen_branch.py (was closed flat by stage 2)"})
j["reopened_branches"] = sorted(set(j.get("reopened_branches", []) + [a.name]))
json.dump(j, open(a.op_out, "w"), indent=2)
