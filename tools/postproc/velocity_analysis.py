"""Velocity, pressure and flow analysis from the cross-section samples (sample_sections.py), plus the master table
of every variable at every bifurcation of the six models.

Usage (project venv): python tools/postproc/velocity_analysis.py <outdir>
Reads, per model: results/comparison/velocity/stations_<M>.json, models/<M>/4_results/<M>_results_sections_<tag>.npz,
the bifurcation angle / diameter file, the apex wall metrics (roi_metrics) and the bifurcation flow samples.
Writes to <outdir>:
  station_metrics_<M>.npz     per station: s, mean velocity, peak speed, Re, secondary-flow index, pressures,
                              near-wall speed by angle around the vessel (the data of the velocity maps)
  master_table.json / .csv    one row per model and bifurcation (geometry, WSS, gradient, pressure, velocity, flow)
  site_ranking.json           rank of the aneurysm site (or its healthy equivalent) among the bifurcations of each model

Definitions (section = plane perpendicular to the centreline, only the connected piece of the cut around the vessel)
  U      mean through-flow velocity = Q / A, Q = sum(v . t dA)
  D      equivalent diameter of the section, 2 sqrt(A / pi)
  Re     rho U D / mu_c, mu_c = Carreau viscosity at the Poiseuille wall shear rate 8 U / D
  peak   largest facet speed |v|; peak / U is 2 for a parabolic profile, more for a skewed or accelerated one
  sec    secondary-flow index: rms in-plane speed / U (0 for straight, developed flow)
  near-wall speed: mean |v| in the annulus 0.55 R < r < 0.95 R, by angle around the vessel (0 = the side facing the ring
                   centre, as in the wall maps of cow_map.py)
"""
import csv, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cow_map  # noqa: E402

REPO = cow_map.REPO
MODELS = ["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"]
RHO, MU0, MUINF, LAM, NN = 1060.0, 0.056, 0.0035, 3.313, 0.3568
NT = 18
BIFS = ["ICA terminus L", "ICA terminus R", "MCA bifurcation L", "MCA bifurcation R", "Basilar tip"]
# parent segment and daughter segments of each bifurcation (names of cow_map.py)
FAMILY = {"ICA terminus L": ("ICA_L", ["M1_L", "A_L"]), "ICA terminus R": ("ICA_R", ["M1_R", "A_R"]),
          "MCA bifurcation L": ("M1_L", ["M2_L_1", "M2_L_2"]), "MCA bifurcation R": ("M1_R", ["M2_R_1", "M2_R_2"]),
          "Basilar tip": ("BA", ["P_L", "P_R"])}
SITE = {"D1": "ICA terminus L", "D2": "MCA bifurcation R"}


def sections_file(m):
    tag = cow_map.MODELS[m]["tag"]
    return REPO / f"models/{m}/4_results/{m}_results_sections_{tag}.npz"


def carreau(gd):
    return MUINF + (MU0 - MUINF) * (1 + (LAM * gd) ** 2) ** ((NN - 1) / 2)


def station_metrics(m):
    st = json.loads((REPO / f"results/comparison/velocity/stations_{m}.json").read_text())["stations"]
    d = np.load(sections_file(m))
    S = d["station"].astype(int); P = np.c_[d["x"], d["y"], d["z"]]; V = np.c_[d["u"], d["v"], d["w"]]
    A = d["area"]; p = d["p"]; pt = d["pt"]
    rows = []; nw = np.full((len(st), NT), np.nan)
    for k, q in enumerate(st):
        sel = S == k
        if sel.sum() < 4: continue
        t = np.array(q["tangent"]); e1 = np.array(q["e1"]); e2 = np.array(q["e2"])
        pos = P[sel] - np.array(q["point_mm"]); v = V[sel]; a = A[sel]
        vn = v @ t; at = a.sum()
        Q = (vn * a).sum() * 1e-6; U = Q / (at * 1e-6)
        D = 2 * np.sqrt(at / np.pi); R = D / 2
        sp = np.linalg.norm(v, axis=1)
        r = np.hypot(pos @ e1, pos @ e2) / R; th = np.arctan2(pos @ e2, pos @ e1)
        vp = v - vn[:, None] * t
        sec = np.sqrt((np.sum(vp ** 2, axis=1) * a).sum() / at) / max(abs(U), 1e-9)
        wall = (r > 0.55) & (r < 0.95); core = r < 0.4
        gd = 8 * abs(U) / (D * 1e-3); mu = carreau(gd)
        qm = np.abs(vn) * a
        rows.append(dict(k=k, seg=q["seg"], s_frac=q["s_frac"], s_mm=q["s_mm"], seg_length_mm=q["seg_length_mm"],
                         Q_ml_s=Q * 1e6, U=U, D=D, area=at, peak=float(sp.max()), peak_over_U=float(sp.max() / max(abs(U), 1e-9)),
                         core=float(sp[core].mean()) if core.any() else np.nan, near_wall=float(sp[wall].mean()) if wall.any() else np.nan,
                         Re=RHO * abs(U) * D * 1e-3 / mu, sec=float(sec), mu=mu,
                         p_static=float((p[sel] * a).sum() / at), p_total=float((pt[sel] * qm).sum() / max(qm.sum(), 1e-30))))
        ib = np.clip(((th + np.pi) / (2 * np.pi) * NT).astype(int), 0, NT - 1)
        for b in range(NT):
            mb = wall & (ib == b)
            if mb.any(): nw[k, b] = sp[mb].mean()
    return st, rows, nw


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    D = {m: station_metrics(m) for m in MODELS}
    for m, (st, rows, nw) in D.items():
        np.savez_compressed(out / f"station_metrics_{m}.npz", rows=json.dumps(rows, default=float), nearwall=nw)
        print(m, len(rows), "stations; mean U (ICA) %.3f m/s" % np.mean([r["U"] for r in rows if r["seg"].startswith("ICA")]))
    master = []
    for m in MODELS:
        cfg = cow_map.MODELS[m]; rows = D[m][1]
        ang = json.loads((REPO / cfg["bif"]).read_text())["bifurcations"]
        roi = json.loads((REPO / cfg["roi"]).read_text())[m]["bifurcations"]
        fl = json.loads((REPO / f"models/{m}/4_results/{m}_results_bifurcation-flow_{cfg['tag']}.json").read_text())

        def seg_stats(seg, lo, hi, key):
            v = [abs(r[key]) for r in rows if r["seg"] == seg and lo <= r["s_frac"] <= hi]
            return float(np.mean(v)) if v else np.nan
        for b in BIFS:
            if b not in ang or b not in roi or "roi" not in roi[b]: continue
            a, rr = ang[b], roi[b]; f = fl.get(b, {}); dm = a["diameters_mm"]
            dau = [k for k in dm if k != "parent"]
            dl = sorted(dm[k] for k in dau)
            par, dsegs = FAMILY[b]
            Up = seg_stats(par, 0.6, 1.0, "U")
            Ud = np.nanmean([seg_stats(s, 0.0, 0.4, "U") for s in dsegs if any(r["seg"] == s for r in rows)] or [np.nan])
            rec = dict(model=m, bifurcation=b, site=(m[:2] in SITE and SITE[m[:2]] == b and m.endswith("R")) or (m.startswith("H") and False),
                       angle_deg=a["bifurcation_angle_deg"], d_parent_mm=dm["parent"], d_daughter_small_mm=dl[0], d_daughter_large_mm=dl[-1],
                       diameter_ratio=float(np.mean(dl) / dm["parent"]), area_ratio=float(sum(x ** 2 for x in dl) / dm["parent"] ** 2),
                       asymmetry=float(dl[0] / dl[-1]),
                       wss_mean_pa=rr["roi"]["wss_mean"], wss_p99_pa=rr["roi"]["wss_p99"], wss_grad_p99_pa_mm=rr["roi"]["grad_p99"],
                       wss_relative=rr.get("relative_wss"), p_apex_pa=rr.get("apex_static_pressure_pa"),
                       v_imp_m_s=f.get("velocity_m_s"), p_imp_pa=f.get("static_pressure_pa"), pt_imp_pa=f.get("total_pressure_pa"),
                       flow_check_ok=f.get("flow_check_ok"), parent_flow_ml_s=(f["mass_flow_kg_s"]["parent"] / RHO * 1e6) if f.get("mass_flow_kg_s") else None,
                       smaller_angle_daughter=a.get("smaller_angle_daughter"),
                       U_parent_m_s=Up, U_daughters_m_s=float(Ud), Re_parent=seg_stats(par, 0.6, 1.0, "Re"),
                       peak_over_U_parent=seg_stats(par, 0.6, 1.0, "peak_over_U"), sec_parent=seg_stats(par, 0.6, 1.0, "sec"),
                       sec_daughters=float(np.nanmean([seg_stats(s, 0.0, 0.4, "sec") for s in dsegs if any(r["seg"] == s for r in rows)] or [np.nan])))
            if rec["v_imp_m_s"] is not None and Up == Up: rec["v_imp_over_U"] = rec["v_imp_m_s"] / Up
            if rec["pt_imp_pa"] is not None and rec["p_imp_pa"] is not None: rec["dyn_head_pa"] = rec["pt_imp_pa"] - rec["p_imp_pa"]
            rec["U_ratio"] = rec["U_daughters_m_s"] / Up if Up == Up and Up > 0 else None
            sh = f.get("daughter_share_percent") or {}
            rec["daughter_share_max_pct"] = max(sh.values()) if sh else None
            master.append(rec)
    json.dump(master, open(out / "master_table.json", "w"), indent=1, default=float)
    keys = list(master[0].keys())
    with open(out / "master_table.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in master]
    # rank of the aneurysm site (D*) or its equivalent (H, and D*_A) among the bifurcations of the same model
    VARS = ["angle_deg", "diameter_ratio", "wss_mean_pa", "wss_p99_pa", "wss_relative", "wss_grad_p99_pa_mm", "p_imp_pa", "pt_imp_pa",
            "v_imp_m_s", "v_imp_over_U", "U_ratio", "sec_parent"]
    rank = {}
    for m in MODELS:
        rows = [r for r in master if r["model"] == m]
        eq = SITE.get(m[:2]) if m[:2] in SITE else None
        rank[m] = {}
        for var in VARS:
            vals = [(r["bifurcation"], r.get(var)) for r in rows if r.get(var) is not None and r.get(var) == r.get(var)]
            order = [b for b, _ in sorted(vals, key=lambda x: -x[1])]
            rank[m][var] = dict(n=len(order), ranks={b: order.index(b) + 1 for b in order})
    json.dump(rank, open(out / "site_ranking.json", "w"), indent=1)
    print("rows", len(master), "->", out)


if __name__ == "__main__":
    main()
