"""Make the files needed to remove an aneurysm in Meshmixer, plus a script-made candidate for comparison.

Uses the IntrA expert annotation (annotated/ad/<case>-_norm.ad: per-point label 0 = vessel, 1 = aneurysm dome,
2 = neck line) transferred to the processed model (common ring frame).

Labels are transferred only where the point is within 0.9 mm and its normal agrees with the face normal (dot > 0.5).
Outputs in ../inputs_for_meshmixer/ :
  <case>_dome_selection.stl            only the labelled dome faces (what to remove)
  <case>_dome_removed_with_hole.stl    the processed model with the dome faces deleted (open neck, import this in Meshmixer)
  <case>_neck_markers.csv              centres of the neck-line faces, in the ring frame (mm)
Outputs in ../candidate_script/ :
  <case>_filled_raw.stl                hole closed by MeshLab hole filling + Taubin smoothing of the patch (input of finish_removed.py)
Run from a scratch folder. Needs numpy, scipy, trimesh, pymeshlab, rtree.
"""
import sys, json, os, numpy as np, trimesh, pymeshlab as pml
from scipy.spatial import cKDTree

ROOT = "C:/Users/hugoj/Desktop/UNI/3er/MOs/Project/"
PROC = ROOT + "geometry/meshmixer_processed/"
AD = ROOT + "data/diseased/IntrA/IntrA/annotated/ad/"
OUT = ROOT + "geometry/aneurysm_removal/"
DATE = "20261020"
SHIFT = json.load(open(PROC + "scripts/aneurysm_newframe.json"))   # pure z shift from the IntrA frame to the Meshmixer frame


def labels_on_model(case):
    info = json.load(open(PROC + f"IntrA_{case}_openings_{DATE}.json"))
    org = np.array(info["transform_from_meshmixer_frame"]["origin_mm"]); R = np.array(info["transform_from_meshmixer_frame"]["rotation_rows"])
    ad = np.loadtxt(AD + f"{case}-_norm.ad")
    P = (ad[:, :3] + np.array(SHIFT[case]["shift"]) - org) @ R.T
    lab = ad[:, 6].astype(int)
    m = trimesh.load(PROC + f"IntrA_{case}_processed_{DATE}.stl")
    cen = m.triangles_center; fn = m.face_normals
    N = ad[:, 3:6] @ R.T                                   # annotated point normals, rotated into the ring frame
    d, idx = cKDTree(P).query(cen, k=8)
    face = np.full(len(cen), -1)                           # -1 = outside the annotated patch
    for i in range(len(cen)):
        # a label is only transferred from points that are close AND have a similar normal, otherwise faces of a
        # neighbouring daughter vessel (a few tenths of a mm away) are wrongly labelled as dome
        ok = [lab[j] for dd, j in zip(d[i], idx[i]) if dd < 0.9 and N[j] @ fn[i] > 0.5]
        if ok:
            face[i] = np.bincount(ok, minlength=3).argmax()
    return m, face, info


def main(case):
    os.makedirs(OUT + "inputs_for_meshmixer", exist_ok=True); os.makedirs(OUT + "candidate_script", exist_ok=True)
    m, face, info = labels_on_model(case)
    dome = face == 1; neck = face == 2
    trimesh.Trimesh(m.vertices, m.faces[dome], process=False).export(OUT + f"inputs_for_meshmixer/IntrA_{case}_dome_selection.stl")
    # delete the dome only (the neck line stays on the wall); then drop slivers of a few faces left at the neck
    holed = trimesh.Trimesh(m.vertices, m.faces[~dome], process=False); holed.remove_unreferenced_vertices()
    parts = [p for p in holed.split(only_watertight=False) if len(p.faces) > 50]
    holed = trimesh.util.concatenate(parts) if len(parts) > 1 else parts[0]
    holed.merge_vertices()
    holed.export(OUT + f"inputs_for_meshmixer/IntrA_{case}_dome_removed_with_hole.stl")
    np.savetxt(OUT + f"inputs_for_meshmixer/IntrA_{case}_neck_markers.csv", m.triangles_center[neck], delimiter=",", header="x_mm,y_mm,z_mm (ring frame): centres of the neck-line faces", fmt="%.3f")
    print(case, "dome faces", int(dome.sum()), "neck faces", int(neck.sum()), "dome area %.1f mm2" % m.area_faces[dome].sum())
    # script-made fill (for comparison with the Meshmixer result)
    ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(holed.vertices, holed.faces))
    ms.meshing_close_holes(maxholesize=3000, newfaceselected=True, selfintersection=False, refinehole=True, refineholeedgelen=pml.PureValue(0.4))
    for _ in range(3):
        ms.apply_selection_dilatation()
    ms.apply_coord_taubin_smoothing(lambda_=0.5, mu=-0.53, stepsmoothnum=60, selected=True)
    mm = ms.current_mesh()
    trimesh.Trimesh(mm.vertex_matrix(), mm.face_matrix(), process=True).export(OUT + f"candidate_script/IntrA_{case}_filled_raw.stl")
    return dict(case=case, dome_area_mm2=float(m.area_faces[dome].sum()), dome_faces=int(dome.sum()))


if __name__ == "__main__":
    for c in sys.argv[1:] or ["AN208", "AN213"]:
        print(main(c))
