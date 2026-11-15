"""Steady Carreau CFD set-up of one CoW model in Fluent (PyFluent, no GUI).

Steps (same as the class recipe, done by script):
  1. import the volume mesh (Nastran BDF) and scale mm -> m
  2. separate the exterior faces by angle, identify every opening by comparing its
     centroid with the centres in the surface openings JSON, rename and set zone types
  3. blood = Carreau (docs/03-parameters.md), laminar, steady, rigid wall
  4. inlets: velocity inlets with the same mean velocity U = Q / sum(A_inlet), Q = 9.9 mL/s,
     uniform or (--profile parabolic) a developed laminar profile with the same mean, read from a point-profile file
     outlets: pressure outlets, 0 Pa gauge
  5. solve, report mass balance and WSS, save case and data

Usage (from the repo root, with a Python that has ansys-fluent-core, e.g. the one in mcp/.venv):
  python tools/fluent-setup/setup_steady_cow.py D2_A models/D2_A/2_volume-mesh/<file>.bdf \
      models/D2_A/1_surface/D2_A_openings_20261020.json models/D2_A/3_fluent-setup --iterations 800
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import ansys.fluent.core as pf

Q_TOTAL = 9.9e-6  # m3/s, total inflow (docs/03-parameters.md)
CARREAU = dict(zero=0.056, inf=0.0035, lam=3.313, n=0.3568)  # Pa s, Pa s, s, -
RHO = 1060.0


def identify_zones(s, openings, tol_mm=1.5):
    """Map every exterior zone to an opening name (or 'wall') by centroid distance."""
    fd = s.fields.field_data
    info = fd.surfaces()
    si = s.settings.results.report.surface_integrals
    names = [n for n in s.settings.setup.boundary_conditions.wall.keys()]
    mapping, areas = {}, {}
    for n in names:
        sid = info[n]["surface_id"][0] if n in info else None
        if sid is None:
            s.tui.surface.zone_surface(n, n)
            sid = fd.surfaces()[n]["surface_id"][0]
        r = fd.get_field_data(pf.SurfaceFieldDataRequest(surfaces=[sid], data_types=[pf.SurfaceDataType.Vertices]))
        obj = r[sid] if sid in r else list(r.values())[0]
        v = np.asarray(getattr(obj, "data", getattr(obj, "vertices", obj))).reshape(-1, 3)
        centroid = v.mean(axis=0) * 1000.0  # mm
        areas[n] = si.get_area(surface_names=[n])[n] * 1e6  # mm2
        best, dist = None, 1e9
        for o in openings:
            d = float(np.linalg.norm(centroid - np.array(o["centre_mm"])))
            if d < dist:
                best, dist = o["name"], d
        mapping[n] = (best if dist < tol_mm else "wall", dist, areas[n])
    return mapping


def parabolic_profiles(s, inlets, U, path):
    """Write a Fluent point profile with a developed laminar (parabolic) velocity at every inlet face.

    Shape: u = k * d (2 D - d) / D^2, with d the distance of the face centre to the rim of the inlet (capped at D) and
    D the equivalent radius sqrt(A / pi). On a circle this is exactly Poiseuille, u = 2 U (1 - r^2 / R^2); on a
    non-circular cut it is still zero on the whole rim. k is set so the area-averaged velocity is U (the flow rate of
    the uniform case), so the flow per inlet does not change.
    """
    fd = s.fields.field_data
    info = fd.surfaces()
    blocks, summary = [], {}
    for zn in inlets:
        sid = info[zn]["surface_id"][0]
        r = fd.get_field_data(pf.SurfaceFieldDataRequest(
            surfaces=[sid], data_types=[pf.SurfaceDataType.Vertices, pf.SurfaceDataType.FacesConnectivity]))
        geo = r[sid] if sid in r else list(r.values())[0]
        v = np.asarray(geo.vertices).reshape(-1, 3)
        faces = [np.asarray(f, dtype=np.int64) for f in geo.connectivity]
        cen = np.array([v[f].mean(0) for f in faces])
        area = np.array([0.5 * np.linalg.norm(np.cross(v[f], np.roll(v[f], -1, 0)).sum(0)) for f in faces])
        edges = {}
        for f in faces:
            for e in zip(f, np.roll(f, -1)):
                e = tuple(sorted(e)); edges[e] = edges.get(e, 0) + 1
        seg = np.array([e for e, k in edges.items() if k == 1])
        p0, p1 = v[seg[:, 0]], v[seg[:, 1]]  # rim edges

        def rim_distance(p):
            t = np.clip(((p - p0) * (p1 - p0)).sum(1) / ((p1 - p0) ** 2).sum(1), 0, 1)
            return np.linalg.norm(p0 + t[:, None] * (p1 - p0) - p, axis=1).min()

        d = np.array([rim_distance(p) for p in cen])
        D = np.sqrt(area.sum() / np.pi)  # equivalent radius (the largest face-centre distance underestimates it)
        dd = np.minimum(d, D)
        f = dd * (2 * D - dd) / D ** 2
        k = U / ((f * area).sum() / area.sum())
        vel = k * f
        summary[zn] = dict(faces=len(faces), area_mm2=float(area.sum() * 1e6), R_eq_mm=float(D * 1e3),
                           max_rim_distance_mm=float(d.max() * 1e3), u_max=float(vel.max()),
                           u_mean=float((vel * area).sum() / area.sum()), u_max_over_mean=float(vel.max() / U))
        cols = "\n".join(f"({name}\n" + "\n".join(f"{x:.9e}" for x in col) + ")" for name, col in
                         (("x", cen[:, 0]), ("y", cen[:, 1]), ("z", cen[:, 2]), ("vel", vel)))
        blocks.append(f"((prof_{zn} point {len(faces)})\n{cols}\n)")
    Path(path).write_text("\n".join(blocks) + "\n")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("bdf")
    ap.add_argument("openings")
    ap.add_argument("outdir")
    ap.add_argument("--iterations", type=int, default=800)
    ap.add_argument("--cores", type=int, default=4)
    ap.add_argument("--angle", default="70")
    ap.add_argument("--tag", default="")
    ap.add_argument("--poly", action="store_true", help="convert the tetrahedra to polyhedra (lifts the minimum orthogonal quality)")
    ap.add_argument("--setup-only", action="store_true", help="configure and save the case without initialization or solver iterations")
    ap.add_argument("--profile", choices=("uniform", "parabolic"), default="uniform",
                    help="inlet velocity shape; both carry the same flow per inlet (docs/03, BC/velocity-profile.md)")
    ap.add_argument("--profile-dir", default="BC/profiles", help="where the parabolic profile file is written")
    a = ap.parse_args()
    bdf, outdir = Path(a.bdf).resolve(), Path(a.outdir).resolve()
    openings = json.load(open(a.openings))["openings"]
    outdir.mkdir(parents=True, exist_ok=True)

    s = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=a.cores,
                         ui_mode="no_gui", cwd=str(outdir))
    transcript = outdir / f"{a.model}_fluent-setup_transcript{a.tag}.txt"
    transcript.unlink(missing_ok=True)  # Fluent silently keeps an existing transcript instead of overwriting it
    s.tui.file.start_transcript(str(transcript))
    if bdf.name.endswith(".msh.h5"):
        # Fluent Meshing mesh: already in m, zones already named from the zoned STL
        s.settings.file.read_mesh(file_name=str(bdf))
        for z in list(s.settings.setup.cell_zone_conditions.fluid.keys()):
            if z != "fluid":
                s.tui.mesh.modify_zones.zone_name(z, "fluid")
        for z in list(s.settings.setup.boundary_conditions.wall.keys()):
            if z != "wall":
                s.tui.mesh.modify_zones.zone_name(z, "wall")
        s.tui.mesh.check()
        s.tui.mesh.quality()
    else:
        s.tui.file.import_.nastran.bulkdata(str(bdf))
        s.tui.mesh.scale(0.001, 0.001, 0.001)
        s.tui.mesh.check()
        s.tui.mesh.quality()

        # zones
        s.tui.mesh.modify_zones.sep_face_zone_angle("default_exterior-1", a.angle)
        mapping = identify_zones(s, openings)
        for k, v in sorted(mapping.items(), key=lambda kv: kv[1][0]):
            print("ZONEMAP", k, v)
        found = {v[0] for v in mapping.values()} - {"wall"}
        missing = {o["name"] for o in openings} - found
        if missing:
            print("MISSING OPENINGS", missing)
            s.exit()
            sys.exit(1)
        walls = [k for k, v in mapping.items() if v[0] == "wall"]
        for k, v in mapping.items():
            if v[0] != "wall":
                s.tui.mesh.modify_zones.zone_name(k, v[0])
        if len(walls) > 1:
            s.tui.mesh.modify_zones.merge_zones(*walls)  # merges into the first
        s.tui.mesh.modify_zones.zone_name(walls[0], "wall")
        for o in openings:
            t = "velocity-inlet" if o["type"] == "inlet" else "pressure-outlet"
            s.tui.define.boundary_conditions.modify_zones.zone_type(o["name"], t)

    if a.poly:
        s.tui.mesh.polyhedra.convert_domain()
        s.tui.mesh.check()
        s.tui.mesh.quality()

    # the BDF cell zone is imported as a solid: change it to fluid (class step 11)
    if not bdf.name.endswith(".msh.h5"):
        s.tui.define.boundary_conditions.modify_zones.zone_type("solid-1", "fluid")

    # physics
    s.settings.setup.models.viscous.model = "laminar"
    s.settings.setup.general.solver.type = "pressure-based"
    s.settings.setup.general.solver.time = "steady"
    mat = s.settings.setup.materials.fluid["air"]
    mat.name = "blood"
    mat = s.settings.setup.materials.fluid["blood"]
    mat.density.option = "constant"
    mat.density.value = RHO
    mat.viscosity.option = "carreau"
    print("CARREAU KIDS", mat.viscosity.carreau.child_names)
    c = mat.viscosity.carreau
    for name, val in (("time_constant", CARREAU["lam"]), ("power_law_index", CARREAU["n"]),
                      ("shape_parameter", 2.0), ("zero_shear_viscosity", CARREAU["zero"]),
                      ("infinite_shear_viscosity", CARREAU["inf"])):
        child = getattr(c, name)
        if hasattr(child, "value"):
            child.value = val
        else:
            setattr(c, name, val)
    print("CARREAU SET", c.get_state())
    for z in s.settings.setup.cell_zone_conditions.fluid.keys():
        s.settings.setup.cell_zone_conditions.fluid[z].material = "blood"

    # boundary conditions
    # measure the inlet area on the mesh actually solved (the polyhedra conversion changes the caps slightly)
    si_ = s.settings.results.report.surface_integrals
    a_in = 0.0
    for o in openings:
        if o["type"] == "inlet":
            zn = o["name"].lower()
            s.tui.surface.zone_surface("area_" + zn, zn)
            a_in += si_.get_area(surface_names=["area_" + zn])["area_" + zn]  # m2
    U = Q_TOTAL / a_in
    print(f"INLET AREA {a_in*1e6:.3f} mm2  U = {U:.4f} m/s")
    inlets = [o["name"].lower() for o in openings if o["type"] == "inlet"]
    if a.profile == "parabolic":
        prof = Path(a.profile_dir).resolve() / f"{a.model}_inlet-profile_parabolic{a.tag}.prof"
        prof.parent.mkdir(parents=True, exist_ok=True)
        for zn, v in parabolic_profiles(s, inlets, U, prof).items():
            print("PROFILE", zn, json.dumps(v))
        s.tui.file.read_profile(str(prof))
    for o in openings:
        if o["type"] == "inlet":
            zn = o["name"].lower()
            bc = s.settings.setup.boundary_conditions.velocity_inlet[zn]
            bc.momentum.velocity_specification_method = "Magnitude, Normal to Boundary"
            if a.profile == "parabolic":
                bc.momentum.velocity_magnitude = {"option": "profile", "profile_name": f"prof_{zn}", "field_name": "vel"}
                print("INLET BC", zn, bc.momentum.velocity_magnitude.get_state())
            else:
                bc.momentum.velocity_magnitude.value = U
        else:
            bc = s.settings.setup.boundary_conditions.pressure_outlet[o["name"].lower()]
            bc.momentum.gauge_pressure.value = 0

    # solver (class recipe: coupled, Green-Gauss node based, 2nd order)
    sol = s.settings.solution
    sol.methods.p_v_coupling.flow_scheme = "Coupled"
    sol.methods.gradient_scheme = "green-gauss-node-based"
    sol.methods.discretization_scheme = {"pressure": "second-order", "mom": "second-order-upwind"}
    for r in ("continuity", "x-velocity", "y-velocity", "z-velocity"):
        sol.monitor.residual.equations[r].absolute_criteria = 1e-5
    case = outdir / f"{a.model}_fluent-setup_steady-carreau{a.tag}.cas.h5"
    s.settings.file.write(file_type="case", file_name=str(case))

    if a.setup_only:
        print("SETUP ONLY: case saved without initialization or solver iterations")
        print("SAVED", case)
        s.exit()
        return

    sol.initialization.hybrid_initialize()
    sol.run_calculation.iterate(iter_count=a.iterations)
    s.settings.file.write(file_type="case-data", file_name=str(case))  # keep the solution before any report

    # report (printed to the transcript): flow through every opening, WSS and pressure on the wall
    s.settings.results.report.fluxes.mass_flow(zones=[o["name"].lower() for o in openings], write_to_file=False)
    s.tui.surface.zone_surface("wall_surf", "wall")
    r = s.tui.report.surface_integrals
    for field in ("wall-shear", "pressure"):
        r.area_weighted_avg("wall_surf", "()", field, "no")
        r.facet_max("wall_surf", "()", field, "no")
    s.tui.mesh.quality()
    s.settings.file.write(file_type="case-data", file_name=str(case))
    print("SAVED", case)
    s.exit()


if __name__ == "__main__":
    main()
