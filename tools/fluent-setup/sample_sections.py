"""Sample the solved flow on a cross-section plane at every station along the vessels (velocity, pressure).

Usage (Python with ansys-fluent-core): python tools/fluent-setup/sample_sections.py <MODEL> <case.cas.h5> <stations.json> <out.npz>
stations.json comes from tools/postproc/make_stations.py (centre point in mm, unit tangent, radius in mm, ring frame).
For each station a plane perpendicular to the tangent is cut through the solution. The plane also cuts neighbouring
vessels, so only the connected piece of the cut that holds the facet nearest the centre, within 2.5 radii, is kept.
Saved per station (flat arrays, `station` = index into the stations list):
  station, x, y, z (facet centroid, mm), area (mm2), u, v, w (velocity, m/s), p (static pressure, Pa),
  pt (total pressure, Pa), wall_dist is not stored (the radial position is computed in velocity_analysis.py).
Reads case and data only; nothing is solved or saved. 48 planes per request; planes are not deleted.
"""
import json, sys
import numpy as np
import ansys.fluent.core as pf

model, case, st_json, out = sys.argv[1:5]
ST = json.load(open(st_json))["stations"]
s = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=4, ui_mode="no_gui")
s.settings.file.read_case_data(file_name=case)
srf = s.settings.results.surfaces
fd = s.fields.field_data
FIELDS = ("x-velocity", "y-velocity", "z-velocity", "pressure", "total-pressure")
rec = {k: [] for k in ("station", "x", "y", "z", "area", "u", "v", "w", "p", "pt")}
B = 48
for b0 in range(0, len(ST), B):
    names = []
    for k in range(b0, min(b0 + B, len(ST))):
        x = ST[k]; nm = f"st{k}"
        srf.plane_surface.create(name=nm)
        pl = srf.plane_surface[nm]
        pl.method = "point-and-normal"; pl.point = list(np.array(x["point_mm"]) * 1e-3); pl.normal = list(x["tangent"])
        names.append((k, nm))
    sids = fd.surfaces()
    ids = {k: sids[nm]["surface_id"][0] for k, nm in names}
    geo = fd.get_field_data(pf.SurfaceFieldDataRequest(surfaces=list(ids.values()),
                                                       data_types=[pf.SurfaceDataType.Vertices, pf.SurfaceDataType.FacesConnectivity]))
    val = {f: fd.get_field_data(pf.ScalarFieldDataRequest(surfaces=list(ids.values()), field_name=f, node_value=False)) for f in FIELDS}
    for k, nm in names:
        i = ids[k]; g = geo[i]
        try:
            v = np.asarray(g.vertices).reshape(-1, 3) * 1000.0
            faces = [np.asarray(f, dtype=np.int64) for f in g.connectivity]
            cen = np.array([v[f].mean(0) for f in faces])
            ar = np.array([0.5 * np.linalg.norm(np.cross(v[f] - v[f][0], np.roll(v[f] - v[f][0], -1, 0)).sum(0)) for f in faces])
            vals = {f: np.asarray(val[f][i]).ravel() for f in FIELDS}
            p0 = np.array(ST[k]["point_mm"]); R = ST[k]["radius_mm"]
            parent = list(range(len(v)))

            def root(a):
                while parent[a] != a:
                    parent[a] = parent[parent[a]]; a = parent[a]
                return a
            for f in faces:
                for c in f[1:]:
                    ra, rb = root(int(f[0])), root(int(c))
                    if ra != rb: parent[rb] = ra
            comp = np.array([root(int(f[0])) for f in faces])
            seed = comp[np.argmin(np.linalg.norm(cen - p0, axis=1))]
            keep = (comp == seed) & (np.linalg.norm(cen - p0, axis=1) < 2.5 * R + 0.5)
            rec["station"].append(np.full(keep.sum(), k)); rec["x"].append(cen[keep, 0]); rec["y"].append(cen[keep, 1]); rec["z"].append(cen[keep, 2])
            rec["area"].append(ar[keep])
            for key, f in (("u", "x-velocity"), ("v", "y-velocity"), ("w", "z-velocity"), ("p", "pressure"), ("pt", "total-pressure")):
                rec[key].append(vals[f][keep])
        except Exception as e:
            print("station", k, ST[k]["seg"], "failed:", str(e)[:80])
    print("done", min(b0 + B, len(ST)), "of", len(ST), flush=True)
np.savez_compressed(out, **{k: np.concatenate(v) if v else np.array([]) for k, v in rec.items()})
print("SAVED", out)
s.exit()
