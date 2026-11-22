"""Streamlines of the six models: where the blood entering each inlet goes, and how the aneurysm sac is fed.

Usage (mcp venv: pyvista, scipy): python tools/postproc/flow_paths.py [--models D1_A D1_R ...] [--seeds 2500]
Input : results/comparison/flow/volume/<MODEL>.case (node velocity, from tools/fluent-setup/export_volume_field.py), openings JSON of each model.
Steady flow, so streamlines = pathlines. Own tracer (VTK's stopped early on the polyhedral Fluent mesh): the velocity at a point is the
inverse-distance mean of its 8 nearest mesh nodes, the path advances 0.1 mm per step along the local flow direction (midpoint rule) and ends
when it leaves the fluid (nearest node > 2.5x the 99th percentile node spacing away (0.6 mm in D2_R)), reaches an outlet (within 0.7 equivalent radius of its centre), stagnates
(< 1e-4 m/s) or takes 8000 steps ("unfinished"). Each inlet is seeded on a plane 1 mm inside with equal-area points inside 0.9 R; a seed
carries the flux weight |u.n| dA, so the weighted fractions are fractions of that inlet's flow. Travel time = sum of ds/|u|.
Regions: sac = mesh nodes of the A model farther than 0.8 mm from every node of the matching R model; neck = nodes of the R mesh within 1.5 mm of the sac
(the parent artery next to the sac), the same patch in A and R. Per seed: visited the region, time spent in it, mean speed in it.
Writes results/comparison/flow/flow_paths.json and streamlines_<MODEL>.npz (every 3rd point, with seed weight, inlet and outlet index).
"""
import argparse, json
from pathlib import Path
import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[2]
VOL = REPO / "results/comparison/flow/volume"
OUT = REPO / "results/comparison/flow"
OPEN = {"D1_A": "D1_A/1_surface/D1_A_openings_20261020.json", "D1_R": "D1_A/1_surface/D1_A_openings_20261020.json",
        "D2_A": "D2_A/1_surface/D2_A_openings_aca2-open_20261101.json", "D2_R": "D2_R/1_surface/D2_R_openings_aca2-open_20261101.json",
        "H1": "H1/1_surface/H1_openings_tube-rebuild_mca-split_20261116.json", "H2": "H2/1_surface/H2_openings_mca-split_20261116.json"}
TWIN = {"D1_A": "D1_R", "D2_A": "D2_R", "D1_R": "D1_A", "D2_R": "D2_A"}
ap = argparse.ArgumentParser(); ap.add_argument("--models", nargs="+", default=list(OPEN)); ap.add_argument("--seeds", type=int, default=2500)
ap.add_argument("--step-mm", type=float, default=0.1); ap.add_argument("--max-steps", type=int, default=8000)
a = ap.parse_args()
DS = a.step_mm * 1e-3


def load(m):
    g = pv.get_reader(str(VOL / f"{m}.case")).read().combine()
    return np.asarray(g.points, float), np.asarray(g.point_data["Velocity"], float)


def seeds_for(o, n_target):
    c = np.array(o["centre_mm"]) * 1e-3; nrm = -np.array(o["outward_normal"], float); nrm /= np.linalg.norm(nrm)
    R = o["equivalent_diameter_mm"] * 0.5e-3
    t1 = np.cross(nrm, [1, 0, 0] if abs(nrm[0]) < 0.9 else [0, 1, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(nrm, t1)
    h = np.sqrt(np.pi * (0.9 * R) ** 2 / n_target)
    ij = np.arange(-int(R / h) - 1, int(R / h) + 2)
    uu, vv = np.meshgrid(ij * h, ij * h); uu, vv = uu.ravel(), vv.ravel()
    k = uu ** 2 + vv ** 2 < (0.9 * R) ** 2
    return c + 1.0e-3 * nrm + np.outer(uu[k], t1) + np.outer(vv[k], t2), nrm, h * h


class Field:
    def __init__(self, P, V):
        self.t = cKDTree(P); self.V = V

    def vel(self, x, k=8):
        d, i = self.t.query(x, k=k)
        w = 1.0 / np.maximum(d, 1e-7) ** 2
        return (self.V[i] * w[..., None]).sum(1) / w.sum(1)[:, None], d[:, 0]


def trace(F, x0, oc, orad, region_tree, leave):
    n = len(x0); x = x0.copy(); alive = np.ones(n, bool); status = np.zeros(n, int)  # 0 unfinished, 1 outlet, 2 left fluid, 3 stagnant
    K = max(len(region_tree), 1); dest = np.full(n, -1); T = np.zeros(n); L = np.zeros(n); inreg = np.zeros((n, K), bool); treg = np.zeros((n, K)); vreg = np.zeros((n, K)); nreg = np.zeros((n, K))
    path = [x.copy()]
    for step in range(a.max_steps):
        idx = np.flatnonzero(alive)
        if len(idx) == 0: break
        v1, d0 = F.vel(x[idx]); s1 = np.linalg.norm(v1, axis=1)
        stag = s1 < 1e-4; out = d0 > leave
        e1 = v1 / np.maximum(s1, 1e-12)[:, None]
        xm = x[idx] + 0.5 * DS * e1
        v2, d2 = F.vel(xm); s2 = np.linalg.norm(v2, axis=1); e2 = v2 / np.maximum(s2, 1e-12)[:, None]
        xn = x[idx] + DS * e2
        spd = 0.5 * (s1 + s2)
        T[idx] += DS / np.maximum(spd, 1e-6); L[idx] += DS
        for kk, rt in enumerate(region_tree):
            ir = rt.query(xn)[0] < 0.4e-3
            inreg[idx[ir], kk] = True; treg[idx[ir], kk] += DS / np.maximum(spd[ir], 1e-6); vreg[idx[ir], kk] += spd[ir]; nreg[idx[ir], kk] += 1
        dd = np.linalg.norm(oc[None] - xn[:, None], axis=2)
        j = np.argmin(dd, axis=1); hit = dd[np.arange(len(idx)), j] < 0.7 * orad[j] + 0.5e-3
        fin = hit | stag | out
        status[idx[hit]] = 1; dest[idx[hit]] = j[hit]; status[idx[stag & ~hit]] = 3; status[idx[out & ~hit & ~stag]] = 2
        x[idx] = xn; alive[idx[fin]] = False
        if step % 3 == 0: path.append(x.copy())
        if step % 1000 == 999: print("   step", step + 1, "alive", int(alive.sum()), flush=True)
    return dest, status, T, L, inreg, treg, vreg / np.maximum(nreg, 1), path


res = json.loads((OUT / 'flow_paths.json').read_text()) if (OUT / 'flow_paths.json').exists() else {}
for m in a.models:
    if not (VOL / f"{m}.case").exists():
        print("missing", m); continue
    print("==", m, flush=True)
    P, V = load(m); F = Field(P, V)
    nn = cKDTree(P).query(P[::20], k=2)[0][:, 1]; LEAVE = 2.5 * float(np.percentile(nn, 99))   # fluid is left when no mesh node is within 2.5x the coarsest spacing
    print('   leave-fluid distance (mm):', round(LEAVE * 1e3, 2), flush=True)
    ops = json.loads((REPO / "models" / OPEN[m]).read_text())["openings"]
    inl = [o for o in ops if o["type"] == "inlet"]; outl = [o for o in ops if o["type"] == "outlet"]
    oc = np.array([o["centre_mm"] for o in outl]) * 1e-3; orad = np.array([o["equivalent_diameter_mm"] * 0.5e-3 for o in outl])
    regions = []; rinfo = {}; rnames = []
    tw = TWIN.get(m)
    if tw and (VOL / f"{tw}.case").exists():
        Pa, Pr = (P, load(tw)[0]) if m.endswith("A") else (load(tw)[0], P)
        d, _ = cKDTree(Pr).query(Pa)
        sac = Pa[d > 0.8e-3]
        if len(sac) > 50:
            # neck patch: lumen nodes of the parent artery within 1.5 mm of the sac, identical in A and R (nodes of the A mesh that the R mesh also has, and R nodes themselves)
            ks = cKDTree(sac)
            nk = Pr[ks.query(Pr)[0] < 1.5e-3]
            rinfo = {"n_sac_nodes": int(len(sac)), "n_neck_nodes": int(len(nk)), "sac_centre_mm": (sac.mean(0) * 1e3).tolist()}
            if m.endswith("A"): regions.append(cKDTree(sac)); rnames.append("sac")
            regions.append(cKDTree(nk)); rnames.append("neck")
    X0 = []; W = []; INL = []
    for ii, o in enumerate(inl):
        S, nrm, dA = seeds_for(o, a.seeds)
        v, dist = F.vel(S); un = np.abs(v @ nrm) * dA
        ok = (dist < LEAVE) & (un > 0)
        X0.append(S[ok]); W.append(un[ok]); INL.append(np.full(ok.sum(), ii))
    X0 = np.vstack(X0); W = np.concatenate(W); INL = np.concatenate(INL)
    dest, status, T, L, inreg, treg, vreg, path = trace(F, X0, oc, orad, regions, LEAVE)
    path = np.stack(path, 1)
    r = {"inlets": [o["name"] for o in inl], "outlets": [o["name"] for o in outl], "n_seeds": int(len(X0)),
         "status_fraction_of_flux": {k: float(W[status == v].sum() / W.sum()) for k, v in (("outlet", 1), ("left_fluid", 2), ("stagnant", 3), ("unfinished", 0))},
         "per_inlet": {}}
    for ii, o in enumerate(inl):
        s = INL == ii; w = W[s]; wn = w / w.sum()
        fr = [float(wn[(dest[s] == j)].sum()) for j in range(len(outl))] + [float(wn[dest[s] < 0].sum())]
        r["per_inlet"][o["name"]] = {"inlet_flux_share": float(w.sum() / W.sum()), "fraction_to_outlet": fr,
                                       "median_travel_time_s": float(np.median(T[s][dest[s] >= 0])) if (dest[s] >= 0).any() else None,
                                       "median_path_length_mm": float(1e3 * np.median(L[s][dest[s] >= 0])) if (dest[s] >= 0).any() else None}
    r["outlet_share_of_total"] = [float(W[dest == j].sum() / W.sum()) for j in range(len(outl))]
    if regions:
        r["regions"] = {}
        for kk, nm in enumerate(rnames):
            vis = inreg[:, kk]
            r["regions"][nm] = {**rinfo, "flux_fraction_visiting": float(W[vis].sum() / W.sum()),
                                "median_time_in_region_ms": float(1e3 * np.median(treg[vis, kk])) if vis.any() else 0.0,
                                "p90_time_in_region_ms": float(1e3 * np.percentile(treg[vis, kk], 90)) if vis.any() else 0.0,
                                "mean_speed_in_region_m_s": float(np.average(vreg[vis, kk], weights=W[vis])) if vis.any() else 0.0,
                                "flux_weighted_time_ms": float(1e3 * (W * treg[:, kk]).sum() / W.sum())}
    res[m] = r
    np.savez_compressed(OUT / f"streamlines_{m}.npz", path=path.astype(np.float32), dest=dest, status=status, inlet=INL, w=W / W.sum(), T=T, L=L, inreg=inreg, region_names=np.array(rnames),
                        outlet_names=np.array([o["name"] for o in outl]), inlet_names=np.array([o["name"] for o in inl]))
    print("  ", json.dumps(r["status_fraction_of_flux"]), flush=True)
(OUT / "flow_paths.json").write_text(json.dumps(res, indent=1))
print("wrote", OUT / "flow_paths.json")
