"""Centrelines, bifurcation angles and diameters of the main Circle of Willis bifurcations of one model.

Usage (project venv): python tools/postproc/bifurcation_angles.py <MODEL> <surface.stl> <openings.json> <out.json> [--png out.png]
       [--lean 'MCA bifurcation R'] [--reach 3]   (--lean: aneurysm site; reports which daughter the aneurysm points towards)
1. voxelise the surface (0.3 mm), skeletonise it, keep the vessel radius at every skeleton point (distance transform)
2. shortest paths on the skeleton from each inlet to the outlets; a bifurcation is where two paths from the same
   inlet part ways:
     ICA terminus X : inlet_ICA_X -> outlet_MCA_X_1   vs   inlet_ICA_X -> nearest outlet_ACA_*
     MCA bifurcation X: the first point where the paths from inlet_ICA_X to the outlet_MCA_X_* part ways
     basilar tip    : inlet_BA -> outlet_PCA_L_1   vs   inlet_BA -> outlet_PCA_R_1
3. directions measured from one parent radius past the junction to 3 mm further, along the parent (backwards)
   and both daughters; bifurcation angle = angle between the two daughters; each daughter's angle to the
   continuation of the parent is also given (the smaller one is the "smaller-angle daughter" of Guo et al.)
4. diameters = 2 x median radius 1-4 mm along each vessel
Names L/R follow the openings JSON (position based, not checked by an expert).
"""
import argparse, json
import numpy as np
import trimesh
import networkx as nx
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

ap = argparse.ArgumentParser()
ap.add_argument("model"); ap.add_argument("stl"); ap.add_argument("openings"); ap.add_argument("out")
ap.add_argument("--png"); ap.add_argument("--lean", help="bifurcation name of the aneurysm site, e.g. 'MCA bifurcation R'"); ap.add_argument("--pitch", type=float, default=0.3); ap.add_argument("--reach", type=float, default=3.0)
a = ap.parse_args()

m = trimesh.load(a.stl)
vox = m.voxelized(a.pitch).fill()
occ = vox.matrix
org = vox.transform[:3, 3]
dt = ndi.distance_transform_edt(occ) * a.pitch
sk = skeletonize(occ)
idx = np.argwhere(sk)
pts = org + idx * a.pitch
rad = dt[tuple(idx.T)]
lut = {tuple(i): k for k, i in enumerate(idx)}
G = nx.Graph()
for k, i in enumerate(idx):
    for d in [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) > (0, 0, 0)]:
        j = lut.get((i[0] + d[0], i[1] + d[1], i[2] + d[2]))
        if j is not None:
            G.add_edge(k, j, weight=float(np.linalg.norm(pts[k] - pts[j])))
G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
nodes = np.array(sorted(G.nodes))

ops = {o["name"]: o for o in json.load(open(a.openings))["openings"]}


def node_of(name):
    o = ops[name]
    # a point one radius inside the cap, then the nearest skeleton node
    p = np.array(o["centre_mm"]) - np.array(o["outward_normal"]) * (o["straight_extension_mm"] * 0.5)
    return int(nodes[np.argmin(np.linalg.norm(pts[nodes] - p, axis=1))])


def path(s, t):
    return nx.shortest_path(G, node_of(s), node_of(t), weight="weight")


def split(p1, p2):
    k = 0
    while k < min(len(p1), len(p2)) and p1[k] == p2[k]:
        k += 1
    return k - 1  # index of the last common node


def walk(p, start, sign):
    """Points along path p from index start, forwards (+1) or backwards (-1), with arc length."""
    seq = p[start::sign] if sign > 0 else p[start::-1]
    xyz = pts[seq]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xyz, axis=0), axis=1))]
    return xyz, s, rad[seq]


def direction(p, start, sign, r0):
    xyz, s, _ = walk(p, start, sign)
    i0 = np.searchsorted(s, r0); i1 = np.searchsorted(s, r0 + a.reach)
    i1 = min(i1, len(s) - 1); i0 = min(i0, i1 - 1) if i1 > 0 else 0
    v = xyz[i1] - xyz[i0]
    return v / np.linalg.norm(v)


def diameter(p, start, sign):
    _, s, r = walk(p, start, sign)
    sel = (s > 1.0) & (s < 4.0)
    return float(2 * np.median(r[sel] if sel.any() else r[:5]))


def angle(u, v):
    return float(np.degrees(np.arccos(np.clip(u @ v, -1, 1))))


def bifurcation(name, pa, pb, labels):
    k = split(pa, pb)
    j = pa[k]
    r0 = float(rad[j])
    par = direction(pa, k, -1, r0)        # pointing back towards the inlet
    d1 = direction(pa, k, +1, r0); d2 = direction(pb, k, +1, r0)
    res = dict(point_mm=[round(float(x), 2) for x in pts[j]],
               bifurcation_angle_deg=round(angle(d1, d2), 1),
               daughter_angles_to_parent_deg={labels[0]: round(angle(d1, -par), 1), labels[1]: round(angle(d2, -par), 1)},
               diameters_mm={"parent": round(diameter(pa, k, -1), 2), labels[0]: round(diameter(pa, k, +1), 2),
                             labels[1]: round(diameter(pb, k, +1), 2)})
    da = res["daughter_angles_to_parent_deg"]
    res["smaller_angle_daughter"] = min(da, key=da.get)
    res["directions"] = {"parent_back": [round(float(x), 4) for x in par], labels[0]: [round(float(x), 4) for x in d1],
                         labels[1]: [round(float(x), 4) for x in d2]}
    return name, res


out = {"model": a.model, "surface": a.stl.split("/")[-1], "pitch_mm": a.pitch, "reach_mm": a.reach, "bifurcations": {}}
aca = [n for n in ops if n.startswith("outlet_ACA")]
for X in ("L", "R"):
    mca = sorted(n for n in ops if n.startswith(f"outlet_MCA_{X}"))
    ica = f"inlet_ICA_{X}"
    pm = path(ica, mca[0])
    pa_ = min((path(ica, n) for n in aca), key=len)
    nm, r = bifurcation(f"ICA terminus {X}", pm, pa_, ("MCA", "ACA (A1)"))
    out["bifurcations"][nm] = r
    if len(mca) < 2:   # one MCA outlet: the MCA bifurcation lies outside the model (H2)
        out.setdefault("not_in_model", []).append(f"MCA bifurcation {X} (one MCA outlet)")
        continue
    paths = [path(ica, n) for n in mca]
    best = None
    for i in range(len(paths)):
        for k in range(i + 1, len(paths)):
            s_ = split(paths[i], paths[k])
            if best is None or s_ < best[0]:
                best = (s_, i, k)
    nm, r = bifurcation(f"MCA bifurcation {X}", paths[best[1]], paths[best[2]], (f"M2 to {mca[best[1]][7:]}", f"M2 to {mca[best[2]][7:]}"))
    out["bifurcations"][nm] = r
pl = path("inlet_BA", sorted(n for n in ops if n.startswith("outlet_PCA_L"))[0])
pr = path("inlet_BA", sorted(n for n in ops if n.startswith("outlet_PCA_R"))[0])
nm, r = bifurcation("Basilar tip", pl, pr, ("PCA L (P1)", "PCA R (P1)"))
out["bifurcations"][nm] = r
# which daughter the aneurysm leans towards (angle between junction->aneurysm centre and each daughter)
if "aneurysm_centre_mm" in json.load(open(a.openings)) and a.lean:
    c = np.array(json.load(open(a.openings))["aneurysm_centre_mm"])
    v = out["bifurcations"][a.lean]
    w = c - np.array(v["point_mm"]); w /= np.linalg.norm(w)
    v["aneurysm_direction_to_daughters_deg"] = {k: round(float(np.degrees(np.arccos(np.clip(w @ np.array(d), -1, 1)))), 1)
                                                for k, d in v["directions"].items() if k != "parent_back"}
    out["aneurysm_site"] = a.lean
json.dump(out, open(a.out, "w"), indent=2)
for k, v in out["bifurcations"].items():
    print(f"{a.model:5s} {k:18s} angle {v['bifurcation_angle_deg']:6.1f}  daughters {v['daughter_angles_to_parent_deg']}  d {v['diameters_mm']}")

if a.png:
    import pyvista as pv
    pv.OFF_SCREEN = True
    p = pv.Plotter(window_size=(1300, 1100))
    p.add_mesh(pv.wrap(m), color="lightgrey", opacity=0.35)
    p.add_points(pts[nodes], color="black", point_size=2, render_points_as_spheres=True)
    for k, v in out["bifurcations"].items():
        p.add_point_labels(np.array([v["point_mm"]]), [f"{k}: {v['bifurcation_angle_deg']:.0f} deg"], font_size=14,
                           point_color="red", point_size=14, always_visible=True)
    p.view_xy(); p.screenshot(a.png); p.close()
