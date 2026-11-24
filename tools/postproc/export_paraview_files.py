"""Write the solved flow of each model as small ParaView files kept in git, one folder per model.

Usage (mcp venv: pyvista, vtk): python tools/postproc/export_paraview_files.py [--models H1 H2 D1_A ...]
Input : results/comparison/flow/volume/<M>.case (node velocity, from tools/fluent-setup/export_volume_field.py; git-ignored),
        models/<M>/4_results/<M>_results_wall-fields_*.npz (wall WSS and pressure of the same run),
        openings JSON, results/comparison/velocity/angles_<M>_reach3.json, results/comparison/flow/sac_frame.json.
Output: models/<M>/4_results/paraview/
  <M>_flow-volume_<run>.vtu   whole fluid volume (Fluent polyhedral mesh), point array Velocity (m/s), metres.
                              LZMA-compressed with 32-bit ids so each file stays under the 50 MB repository limit (docs/09).
  <M>_wall_<run>.vtp          wall surface, cell arrays WSS (Pa) and Pressure (Pa, static, relative to the 0 Pa outlets).
  <M>_seed-points.vtp         labelled points (point array Label, field data names) for seeding: inlet centres 1 mm inside,
                              the ICA end L and MCA split R bifurcation points, and in D1/D2 the aneurysm neck and sac centre.
  <M>_ensight_<run>.zip       the original Fluent EnSight Gold export (<M>.encas, .case, .geo, .vel; node Velocity only), LZMA-zipped
                              (30-31 MB for D1/D2). Unzip into one folder and open <M>.encas in ParaView. --ensight-only writes just this.
Same steady runs as the reports: D1/D2 round 4 (01/11/2026), H1 tube-rebuild mca-split and H2 mca-split (16/11/2026).
"""
import argparse, glob, json, os, zipfile
from pathlib import Path
import numpy as np
import pyvista as pv
import vtk

REPO = Path(__file__).resolve().parents[2]
VOL = REPO / "results/comparison/flow/volume"
RUN = {"D1_A": "round4_20261101", "D1_R": "round4_20261101", "D2_A": "round4_20261101", "D2_R": "round4_20261101",
       "H1": "tube-rebuild_mca-split_20261116", "H2": "mca-split_20261116"}
OPEN = {"D1_A": "D1_A/1_surface/D1_A_openings_20261020.json", "D1_R": "D1_A/1_surface/D1_A_openings_20261020.json",
        "D2_A": "D2_A/1_surface/D2_A_openings_aca2-open_20261101.json", "D2_R": "D2_R/1_surface/D2_R_openings_aca2-open_20261101.json",
        "H1": "H1/1_surface/H1_openings_tube-rebuild_mca-split_20261116.json", "H2": "H2/1_surface/H2_openings_mca-split_20261116.json"}
ap = argparse.ArgumentParser(); ap.add_argument("--models", nargs="+", default=list(RUN)); ap.add_argument("--ensight-only", action="store_true"); a = ap.parse_args()
FR = json.loads((REPO / "results/comparison/flow/sac_frame.json").read_text())

for m in a.models:
    out = REPO / "models" / m / "4_results" / "paraview"; out.mkdir(parents=True, exist_ok=True)
    # EnSight set as exported by Fluent, zipped (the .geo alone is 7-98 MB)
    with zipfile.ZipFile(out / f"{m}_ensight_{RUN[m]}.zip", "w", zipfile.ZIP_LZMA) as zf:
        for ext in (".encas", ".case", ".geo", ".vel"): zf.write(VOL / f"{m}{ext}", arcname=f"{m}{ext}")
    print(m, "ensight zip", round(os.path.getsize(out / f"{m}_ensight_{RUN[m]}.zip") / 1e6, 1), "MB", flush=True)
    if a.ensight_only: continue
    # volume
    g = pv.get_reader(str(VOL / f"{m}.case")).read().combine()
    g.point_data["Velocity"] = np.asarray(g.point_data["Velocity"], np.float32)
    f = out / f"{m}_flow-volume_{RUN[m]}.vtu"
    w = vtk.vtkXMLUnstructuredGridWriter(); w.SetFileName(str(f)); w.SetInputData(g); w.SetIdTypeToInt32(); w.SetHeaderTypeToUInt32()
    w.SetDataModeToAppended(); w.EncodeAppendedDataOff(); w.SetCompressorTypeToLZMA(); w.SetCompressionLevel(9); w.Write()
    print(m, "volume", round(os.path.getsize(f) / 1e6, 1), "MB", flush=True)
    # wall
    wf = sorted(glob.glob(str(REPO / "models" / m / "4_results" / f"{m}_results_wall-fields_*round4*.npz")))[-1]
    z = np.load(wf); V = z["vertices"].astype(np.float32); F = z["faces"]
    if np.abs(V).max() > 1: V = V * 1e-3          # mm -> m, same frame as the volume
    cells = []
    for row in F:
        r = row[row >= 0]; cells.append(np.r_[len(r), r])
    wall = pv.PolyData(V, np.concatenate(cells).astype(np.int64))
    wall.cell_data["WSS"] = z["wss"].astype(np.float32); wall.cell_data["Pressure"] = z["pressure"].astype(np.float32)
    fw = out / f"{m}_wall_{RUN[m]}.vtp"; wall.save(str(fw), compression="lzma")
    # seed points
    pts, labels = [], []
    for o in json.loads((REPO / "models" / OPEN[m]).read_text())["openings"]:
        if o["type"] == "inlet":
            pts.append((np.array(o["centre_mm"]) - np.array(o["outward_normal"])) * 1e-3); labels.append(o["name"] + " (1 mm inside)")
    A = json.loads((REPO / "results/comparison/velocity" / f"angles_{m}_reach3.json").read_text())["bifurcations"]
    for b in ("ICA terminus L", "MCA bifurcation R"):
        pts.append(np.array(A[b]["point_mm"]) * 1e-3); labels.append(b + " (bifurcation point)")
    if m[:2] in ("D1", "D2"):
        S = FR["sac"][m[:2] + "_A"]; pts += [np.array(S["neck_centre_m"]), np.array(S["centre_m"])]
        labels += [m[:2] + " aneurysm neck", m[:2] + " sac centre" + (" (no sac in R)" if m.endswith("_R") else "")]
    sp = pv.PolyData(np.array(pts, np.float32)); sp.point_data["Label"] = np.arange(len(pts))
    fa = vtk.vtkStringArray(); fa.SetName("LabelNames")
    for s in labels: fa.InsertNextValue(s)
    sp.GetFieldData().AddArray(fa); sp.save(str(out / f"{m}_seed-points.vtp"))
    print(m, "wall", round(os.path.getsize(fw) / 1e6, 1), "MB; seeds:", "; ".join(f"{i}={s}" for i, s in enumerate(labels)), flush=True)
