"""Split a cleaned, watertight surface into named zones and write one multi-solid ASCII STL for Fluent Meshing.

A triangle belongs to an opening when it lies in that opening's cap plane (normal parallel to the opening normal,
distance below 0.05 mm) within 1.5 equivalent radii of its centre; everything else is `wall`.
Usage: python tools/fluent-meshing/make_zoned_stl.py <clean.stl> <openings.json> <out_zones.stl>
"""
import json, sys
import numpy as np, trimesh

src, op_json, out = sys.argv[1], sys.argv[2], sys.argv[3]
t = trimesh.load(src)
ops = json.load(open(op_json))["openings"]
c, n = t.triangles_center, t.face_normals
label = np.array(["wall"] * len(t.faces), dtype=object)
for o in ops:
    ctr, nrm, r = np.array(o["centre_mm"]), np.array(o["outward_normal"]), o["equivalent_diameter_mm"] / 2
    d_plane = np.abs((c - ctr) @ nrm)
    d_ctr = np.linalg.norm(c - ctr, axis=1)
    sel = (np.abs(n @ nrm) > 0.99) & (d_plane < 0.05) & (d_ctr < 1.5 * r)
    label[sel] = o["name"]
    area = t.area_faces[sel].sum()
    print(f"{o['name']:16s} {sel.sum():5d} faces  area {area:6.3f} mm2 (JSON {o['area_mm2']:.3f})")
with open(out, "w") as f:
    for name in sorted(set(label)):
        idx = np.where(label == name)[0]
        f.write(f"solid {name}\n")
        for i in idx:
            nn = n[i]; f.write(f" facet normal {nn[0]:.6e} {nn[1]:.6e} {nn[2]:.6e}\n  outer loop\n")
            for v in t.vertices[t.faces[i]]:
                f.write(f"   vertex {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
            f.write("  endloop\n endfacet\n")
        f.write(f"endsolid {name}\n")
print("wall faces", int((label == "wall").sum()), "->", out)
