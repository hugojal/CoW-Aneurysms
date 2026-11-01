"""Export the wall surface (vertices, faces) with WSS and pressure, and every opening's flow, from a solved case.

Run with the Python that has ansys-fluent-core (mcp/.venv of the course folder):
  python tools/postproc/export_wall_fields.py <case.cas.h5> <out.npz>
The .npz holds: vertices (m), faces (list of vertex-index arrays, padded with -1), wss (Pa, per face),
pressure (Pa, per face). It is read by plot_results.py.
"""
import sys
import numpy as np
import ansys.fluent.core as pf

case, out = sys.argv[1], sys.argv[2]
s = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=4, ui_mode="no_gui")
s.settings.file.read_case_data(file_name=case)
fd = s.fields.field_data
sid = fd.surfaces()["wall"]["surface_id"][0]


def first(r):
    return r[sid] if sid in r else list(r.values())[0]


geo = first(fd.get_field_data(pf.SurfaceFieldDataRequest(
    surfaces=[sid], data_types=[pf.SurfaceDataType.Vertices, pf.SurfaceDataType.FacesConnectivity])))
verts = np.asarray(geo.vertices).reshape(-1, 3)
conn = geo.connectivity
faces = [np.asarray(f, dtype=np.int64) for f in conn]
nmax = max(len(f) for f in faces)
F = -np.ones((len(faces), nmax), dtype=np.int64)
for i, f in enumerate(faces):
    F[i, :len(f)] = f
vals = {}
for field in ("wall-shear", "pressure"):
    r = first(fd.get_field_data(pf.ScalarFieldDataRequest(surfaces=[sid], field_name=field, node_value=False)))
    vals[field] = np.asarray(r).ravel()
np.savez_compressed(out, vertices=verts, faces=F, wss=vals["wall-shear"], pressure=vals["pressure"])
print("EXPORTED", out, verts.shape, F.shape, vals["wall-shear"].shape)
s.exit()
