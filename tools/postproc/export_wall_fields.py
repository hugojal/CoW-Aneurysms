"""Export the wall surface (vertices, faces) with WSS and pressure from a solved case.

Run with the Python that has ansys-fluent-core (mcp/.venv of the course folder):
  python tools/postproc/export_wall_fields.py <case.cas.h5> <out.npz>
The .npz holds: vertices (m), faces (list of vertex-index arrays, padded with -1), wss (Pa, per face),
pressure (Pa, per face). It is read by plot_results.py.
"""
import sys
import numpy as np
import ansys.fluent.core as pf

def export_wall_fields(session, case, out):
    """Export one solved case using an existing Fluent solver session."""
    session.settings.file.read_case_data(file_name=str(case))
    fd = session.fields.field_data
    sid = fd.surfaces()["wall"]["surface_id"][0]

    def first(result):
        return result[sid] if sid in result else next(iter(result.values()))

    geo = first(fd.get_field_data(pf.SurfaceFieldDataRequest(
        surfaces=[sid], data_types=[pf.SurfaceDataType.Vertices, pf.SurfaceDataType.FacesConnectivity])))
    vertices = np.asarray(geo.vertices).reshape(-1, 3)
    connectivity = geo.connectivity
    faces = -np.ones((len(connectivity), max(map(len, connectivity))), dtype=np.int64)
    for i, face in enumerate(connectivity):
        faces[i, :len(face)] = face
    values = {}
    for field in ("wall-shear", "pressure"):
        request = pf.ScalarFieldDataRequest(surfaces=[sid], field_name=field, node_value=False)
        values[field] = np.asarray(first(fd.get_field_data(request))).ravel()
    np.savez_compressed(out, vertices=vertices, faces=faces, wss=values["wall-shear"], pressure=values["pressure"])
    print("EXPORTED", out, vertices.shape, faces.shape, values["wall-shear"].shape)


if __name__ == "__main__":
    case, out = sys.argv[1:]
    session = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=4, ui_mode="no_gui")
    try:
        export_wall_fields(session, case, out)
    finally:
        session.exit()
