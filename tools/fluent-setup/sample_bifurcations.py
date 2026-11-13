"""Sample the solved flow at every bifurcation (velocity and pressure in front of the apex, flow in each branch).

Usage (Python with ansys-fluent-core): python tools/fluent-setup/sample_bifurcations.py <MODEL> <case.cas.h5> <bif.json> <roi.json> <out.json> [--only "Name,Name"]
  bif.json = <MODEL>_results_bifurcation-angles_*.json (junction, directions, diameters)
  roi.json = results/comparison/roi_metrics_<tag>.json (apex points)
Reads case and data only (nothing is solved or saved). For each bifurcation:
  impingement point = 0.5 parent radius in front of the apex, against the bisector of the daughters:
                      velocity magnitude, static and total pressure (point surface)
  parent / daughter flow = plane perpendicular to each branch (parent: 2 parent radii upstream; daughters: 1 parent
                      radius + 3 daughter radii downstream), integrated over the connected piece of the cut that holds
                      the branch centre, within 2.5 radii (the plane also cuts other vessels). flow_check_ok = the daughters
                      add up to the parent within 10 % and both flow away from the junction; otherwise do not use the split
"""
import json, sys
import numpy as np
import ansys.fluent.core as pf

model, case, bif_json, roi_json, out_json = sys.argv[1:6]
# --only "Name A,Name B": sample only these bifurcations and merge into an existing out_json (a Fluent session that
# crashes part-way, H2 13/11/2026, can be resumed bifurcation by bifurcation; results are written after each one)
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
B = json.load(open(bif_json))["bifurcations"]
ROI = json.load(open(roi_json))[model]["bifurcations"]
RHO = 1060.0

s = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=4, ui_mode="no_gui")
s.settings.file.read_case_data(file_name=case)
srf = s.settings.results.surfaces
fd = s.fields.field_data


def sid(name):
    return fd.surfaces()[name]["surface_id"][0]


def scalars(name, field):
    i = sid(name)
    r = fd.get_field_data(pf.ScalarFieldDataRequest(surfaces=[i], field_name=field, node_value=False))
    return np.asarray(r[i] if i in r else list(r.values())[0]).ravel()


def plane_flow(name, p_mm, n, radius_mm):
    srf.plane_surface.create(name=name)
    pl = srf.plane_surface[name]
    pl.method = "point-and-normal"; pl.point = list(p_mm * 1e-3); pl.normal = list(n)
    i = sid(name)
    g = fd.get_field_data(pf.SurfaceFieldDataRequest(surfaces=[i], data_types=[pf.SurfaceDataType.Vertices, pf.SurfaceDataType.FacesConnectivity]))
    g = g[i] if i in g else list(g.values())[0]
    v = np.asarray(g.vertices).reshape(-1, 3) * 1000.0
    faces = [np.asarray(f, dtype=np.int64) for f in g.connectivity]
    cen = np.array([v[f].mean(0) for f in faces])
    av = np.array([0.5 * np.cross(v[f], np.roll(v[f], -1, 0)).sum(0) for f in faces]) * 1e-6  # m2, signed
    vel = np.c_[scalars(name, "x-velocity"), scalars(name, "y-velocity"), scalars(name, "z-velocity")]
    # keep the whole connected piece of the cut that contains the facet nearest the branch centre (the plane also
    # cuts other vessels; a fixed radius clips sections whose centre is off the centreline)
    parent = list(range(len(v)))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for f in faces:
        for b in f[1:]:
            ra, rb = root(int(f[0])), root(int(b))
            if ra != rb:
                parent[rb] = ra
    comp = np.array([root(int(f[0])) for f in faces])
    seed = comp[np.argmin(np.linalg.norm(cen - p_mm, axis=1))]
    keep = (comp == seed) & (np.linalg.norm(cen - p_mm, axis=1) < radius_mm)
    flux = RHO * (vel[keep] * av[keep]).sum(1)
    sgn = np.sign((av[keep] @ n).sum()) or 1.0  # orient area vectors along n
    return float(sgn * flux.sum()), int(keep.sum())


import os
out = json.load(open(out_json)) if ONLY and os.path.exists(out_json) else {}
for k, (name, x) in enumerate(B.items()):
    if ONLY and name not in ONLY: continue
    J = np.array(x["point_mm"]); d = x["directions"]; dm = x["diameters_mm"]
    labels = [q for q in d if q != "parent_back"]
    d1, d2, back = np.array(d[labels[0]]), np.array(d[labels[1]]), np.array(d["parent_back"])
    bis = (d1 + d2) / np.linalg.norm(d1 + d2)
    r = dm["parent"] / 2
    apex = np.array(ROI[name]["apex_mm"])
    imp = apex - 0.5 * r * bis
    pn = f"imp{k}"
    srf.point_surface.create(name=pn); srf.point_surface[pn].point = list(imp * 1e-3)
    rec = {"impingement_point_mm": [round(float(c), 2) for c in imp]}
    for f, key in (("velocity-magnitude", "velocity_m_s"), ("pressure", "static_pressure_pa"), ("total-pressure", "total_pressure_pa")):
        try:
            rec[key] = round(float(scalars(pn, f)[0]), 4)
        except Exception as e:  # point outside the fluid
            rec[key] = None; rec["note"] = str(e)[:80]
    flows = {}
    qp, np_ = plane_flow(f"par{k}", J + back * 2 * r, -back, 2.5 * r)  # flow towards the junction
    flows["parent"] = qp
    for j, (lab, dv) in enumerate(((labels[0], d1), (labels[1], d2))):
        rd = dm[lab] / 2
        q, _ = plane_flow(f"d{k}_{j}", J + dv * (r + 3 * rd), dv, 2.5 * rd)
        flows[lab] = q
    rec["mass_flow_kg_s"] = {kk: round(vv, 8) for kk, vv in flows.items()}
    tot = flows[labels[0]] + flows[labels[1]]
    rec["daughter_share_percent"] = {lab: round(100 * flows[lab] / tot, 1) if tot else None for lab in labels}
    rec["daughters_vs_parent"] = round(tot / qp, 3) if qp else None
    rec["flow_check_ok"] = bool(qp and abs(tot / qp - 1) <= 0.1 and min(flows[labels[0]], flows[labels[1]]) > 0)
    out[name] = rec
    print(model, name, json.dumps(rec))
    json.dump(out, open(out_json, "w"), indent=2)
json.dump(out, open(out_json, "w"), indent=2)
s.exit()
