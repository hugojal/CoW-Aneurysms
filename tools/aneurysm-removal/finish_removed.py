"""Finish an 'aneurysm removed' model.

Input : an STL where the aneurysm dome has been removed and the neck closed
        (by Meshmixer, or by make_removal_aids.py for the script-made candidate).
Output: a watertight, remeshed STL in the common ring frame, zone STLs and a JSON report.

Steps: clean -> register back to the reference frame (translation only, Meshmixer may shift it)
       -> fill tiny leftover holes -> isotropic remesh 0.4 mm with sharp edges kept
       -> split caps/wall using the openings JSON of the same case.

Usage (from a scratch folder, not the data folder):
    python tools/aneurysm-removal/finish_removed.py AN208 path/to/in.stl models/D1_R/1_surface meshmixer-fill_YYYYMMDD
Needs: numpy, trimesh, pymeshlab, rtree, scipy.
"""
import sys, os, json, numpy as np, trimesh, pymeshlab as pml
from scipy.spatial import cKDTree

from pathlib import Path
REPO = Path(__file__).resolve().parents[2]          # repo root, so the script runs from any folder
MODEL = {"AN208": "D1", "AN213": "D2"}              # IntrA case -> model pair (D1_A/D1_R, D2_A/D2_R)
def M(case, state, step_dir):                       # models/<ID>/<step_dir>/
    return str(REPO / "models" / f"{MODEL[case]}_{state}" / step_dir) + "/"
DATE = "20261020"
TARGET = 0.4


def register_translation(V, ref_mesh, iters=15):
    """translation-only registration of the points V onto the reference SURFACE (point-to-surface, trimmed mean of the
    residuals, so the removed dome does not bias it). Meshmixer may shift the model (e.g. onto its ground plane)."""
    Vref = ref_mesh.vertices; tree = cKDTree(Vref)
    sub = V[::13]
    starts = [np.zeros(3), Vref.mean(0) - V.mean(0), Vref.min(0) - V.min(0), (Vref.min(0) + Vref.max(0)) / 2 - (V.min(0) + V.max(0)) / 2]
    scores = [np.median(tree.query(sub + s)[0]) for s in starts]
    t = starts[int(np.argmin(scores))].copy()
    for _ in range(iters):
        cp, d, _ = trimesh.proximity.closest_point(ref_mesh, sub + t)
        keep = d <= np.percentile(d, 85)
        step = (cp[keep] - (sub[keep] + t)).mean(0)
        t = t + step
        if np.linalg.norm(step) < 1e-4:
            break
    cp, d, _ = trimesh.proximity.closest_point(ref_mesh, sub + t)
    return t, float(np.median(d)), float(np.percentile(d, 90))


def fill_small_loops(m, max_len=6):
    from collections import defaultdict
    e = m.edges_sorted
    u, inv, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    bedges = u[cnt == 1]
    if len(bedges) == 0:
        return m, 0
    adj = defaultdict(list)
    for a, b in bedges:
        adj[a].append(b); adj[b].append(a)
    seen = set(); loops = []
    for s in list(adj):
        if s in seen:
            continue
        comp = [s]; seen.add(s); stack = [s]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); comp.append(y); stack.append(y)
        loops.append(comp)
    V = m.vertices.tolist(); F = m.faces.tolist(); filled = 0
    for lp in loops:
        if len(lp) > max_len:
            continue
        c = np.mean([V[i] for i in lp], axis=0); ci = len(V); V.append(c.tolist())
        # orientation: use the directed boundary edges of the existing faces
        for f in m.faces:
            pass
        fl = set(lp)
        for f in m.faces:
            for k in range(3):
                a, b = f[k], f[(k + 1) % 3]
                if a in fl and b in fl and tuple(sorted((a, b))) in {tuple(x) for x in bedges}:
                    F.append([b, a, ci])
        filled += 1
    out = trimesh.Trimesh(np.array(V), np.array(F), process=True)
    return out, filled


def remesh(V, F):
    ms = pml.MeshSet(); ms.add_mesh(pml.Mesh(V, F))
    ms.meshing_isotropic_explicit_remeshing(iterations=12, adaptive=False, targetlen=pml.PureValue(TARGET), featuredeg=30.0,
        checksurfdist=True, maxsurfdist=pml.PureValue(0.03), splitflag=True, collapseflag=True, swapflag=True,
        smoothflag=True, reprojectflag=True)
    m = ms.current_mesh()
    return m.vertex_matrix(), m.face_matrix()


def run(case, in_stl, out_dir, tag):
    os.makedirs(out_dir, exist_ok=True)
    info = json.load(open(M(case, "A", "1_surface") + f"{MODEL[case]}_A_openings_{DATE}.json"))
    ref = trimesh.load(M(case, "A", "1_surface") + f"{MODEL[case]}_A_surface-remesh_{DATE}.stl")
    m = trimesh.load(in_stl); m = max(m.split(only_watertight=False), key=lambda p: len(p.faces))
    t, med, p90 = register_translation(m.vertices, ref)
    m.vertices = m.vertices + t
    print(f"registration shift {np.round(t,3)} mm, residual median {med:.3f} mm, p90 {p90:.3f} mm")
    if med > 0.05:
        print("WARNING: residual above 0.05 mm; the model may be rotated or scaled, check it.")
    m, filled = fill_small_loops(m)
    print("tiny holes filled:", filled, "| watertight:", m.is_watertight)
    V, F = remesh(m.vertices, m.faces)
    r = trimesh.Trimesh(V, F, process=False)
    nrm = r.face_normals; cen = r.triangles_center
    zone = np.full(len(F), -1)
    for k, o in enumerate(info["openings"]):
        ax = np.array(o["outward_normal"]); org = np.array(o["centre_mm"])
        dist = np.abs((V[F] - org) @ ax).max(1)
        sel = (dist < 0.03) & (nrm @ ax > 0.95) & (np.linalg.norm(cen - org, axis=1) < o["equivalent_diameter_mm"] * 1.2)
        zone[sel & (zone < 0)] = k
    ok = all((zone == k).sum() > 5 for k in range(len(info["openings"])))
    print("all caps found:", ok, "| faces", len(F), "| watertight", r.is_watertight, "| volume %.3f mL" % (r.volume / 1000))
    name = f"{MODEL[case]}_R_surface-remesh_{tag}"
    r.export(os.path.join(out_dir, name + ".stl"))
    zd = os.path.join(out_dir, f"{MODEL[case]}_R_zones_{tag}"); os.makedirs(zd, exist_ok=True)
    trimesh.Trimesh(V, F[zone < 0], process=False).export(os.path.join(zd, "wall.stl"))
    for k, o in enumerate(info["openings"]):
        trimesh.Trimesh(V, F[zone == k], process=False).export(os.path.join(zd, o["name"] + ".stl"))
    # acceptance checks: (1) nothing changed away from the neck, (2) deviation from the script-made candidate
    dome = trimesh.load(M(case, "R", "0_aneurysm-removal") + f"{MODEL[case]}_R_dome-selection.stl")
    c0 = dome.vertices.mean(0); rad = np.linalg.norm(dome.vertices - c0, axis=1).max()
    far = np.linalg.norm(V - c0, axis=1) > rad + 3.0
    _, dA, _ = trimesh.proximity.closest_point(ref, V[far][::3])
    checks = dict(max_distance_to_A_model_away_from_neck_mm=round(float(dA.max()), 4), p99_distance_to_A_model_away_from_neck_mm=round(float(np.percentile(dA, 99)), 4))
    cand = M(case, "R", "1_surface") + f"{MODEL[case]}_R_surface-remesh_script-fill_{DATE}.stl"
    if os.path.exists(cand) and tag != f"script-fill_{DATE}":
        cm = trimesh.load(cand); near = np.linalg.norm(V - c0, axis=1) <= rad + 3.0
        _, dC, _ = trimesh.proximity.closest_point(cm, V[near])
        checks.update(max_deviation_from_script_candidate_in_neck_region_mm=round(float(dC.max()), 3), mean_deviation_from_script_candidate_in_neck_region_mm=round(float(dC.mean()), 3))
    print("checks:", checks, "| neck radius %.1f mm" % rad)
    rep = dict(case=case, tag=tag, source=os.path.basename(in_stl), checks=checks, registration_shift_mm=t.tolist(), registration_residual_median_mm=med,
               faces=int(len(F)), watertight=bool(r.is_watertight), volume_mL=round(r.volume / 1000, 3),
               volume_removed_vs_with_aneurysm_mL=round((ref.volume - r.volume) / 1000, 3), all_caps_found=bool(ok),
               mean_edge_mm=round(float(r.edges_unique_length.mean()), 3))
    json.dump(rep, open(os.path.join(out_dir, name + "_report.json"), "w"), indent=2)
    return rep


if __name__ == "__main__":
    case, stl, out, tag = sys.argv[1:5]
    print(run(case, stl, out, tag))
