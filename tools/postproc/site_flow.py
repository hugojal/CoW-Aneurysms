"""Where the blood that reaches the aneurysm sites comes from, how much of it hits the apex, and where it goes.

Usage (mcp venv): python tools/postproc/site_flow.py [tag]
Input: streamlines_<M>.npz (flow_paths.py, inlet-seeded, flux-weighted, path every 0.3 mm), the bifurcation points and parent
directions (results/comparison/velocity/angles_<M>_reach3.json) and the apex points (roi_metrics_*.json).
Sites: ICA terminus L (D1's aneurysm) and MCA bifurcation R (D2's aneurysm), measured in all six models.
Per model and site:
 site flux      = share of the total inflow whose path crosses the parent artery 2.5 mm upstream of the bifurcation point
                  (passes within 0.9 parent radius of that point), split by the inlet it entered from;
 impinging flux = share of the total inflow whose path comes within 0.75 mm of the apex point (the flow that hits the apex),
                  and the flux-weighted speed there (node velocity, inverse-distance mean of 8 nodes);
 destination    = where the site flux ends (outlet territory).
Writes results/comparison/flow/site_flow.json and fig_site_flow_<tag>.png.
"""
import json, sys, glob
from pathlib import Path
import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]; D = REPO / "results/comparison/flow"; CMP = REPO / "results/comparison"
tag = sys.argv[1] if len(sys.argv) > 1 else "20261118"
MODELS = ["H1", "H2", "D1_R", "D1_A", "D2_R", "D2_A"]
SITES = {"ICA terminus L": "left ICA end (D1 site)", "MCA bifurcation R": "right MCA split (D2 site)"}
INL = {"ICA_R": "#EE6677", "ICA_L": "#4477AA", "BA": "#228833"}
COLM = {"D1": "#D55E00", "D2": "#0072B2", "H1": "#CC79A7", "H2": "#009E73"}

apex = {}
for f in ["roi_metrics_preliminary-round4_20261101.json", "roi_metrics_H1_preliminary-round4_tube-rebuild_mca-split_20261116.json",
          "roi_metrics_H2_preliminary-round4_mca-split_20261116.json"]:
    for m, v in json.loads((CMP / f).read_text()).items():
        apex[m] = {b: np.array(x["apex_mm"]) * 1e-3 for b, x in v["bifurcations"].items()}


def inl_key(n):
    n = n.upper()
    return "BA" if n.split("_")[-1] == "BA" or n.endswith("_BA") else ("ICA_R" if "ICA_R" in n else "ICA_L")


def terr(n):
    p = n.upper().replace("OUTLET_", "").split("_")
    return p[0] if p[0] == "ACA" else f"{p[0]} {p[1]}"


def closest(path, x):
    """min distance of every path (n, k, 3) to point x, and the index of that point."""
    d = np.linalg.norm(path - x, axis=2); d[~np.isfinite(d)] = np.inf
    i = np.argmin(d, axis=1); return d[np.arange(len(d)), i], i


res = {}
for m in MODELS:
    z = np.load(D / f"streamlines_{m}.npz", allow_pickle=True)
    path = z["path"].astype(float); w = z["w"]; inl = z["inlet"]; dest = z["dest"]
    names = [str(s) for s in z["inlet_names"]]; onames = [str(s) for s in z["outlet_names"]]
    ikey = np.array([inl_key(names[i]) for i in inl])
    g = pv.get_reader(str(D / "volume" / f"{m}.case")).read().combine(); P = np.asarray(g.points); V = np.asarray(g.point_data["Velocity"]); kt = cKDTree(P)
    A = json.loads((CMP / "velocity" / f"angles_{m}_reach3.json").read_text())["bifurcations"]
    res[m] = {}
    for b in SITES:
        bp = np.array(A[b]["point_mm"]) * 1e-3; back = np.array(A[b]["directions"]["parent_back"]); back /= np.linalg.norm(back)
        rp = A[b]["diameters_mm"]["parent"] * 0.5e-3
        up = bp + 2.5e-3 * back
        dup, _ = closest(path, up); thr = dup < 0.9 * rp
        dap, ia = closest(path, apex[m][b]); hit = dap < 0.75e-3
        xa = path[np.arange(len(path)), ia]
        dd, ii = kt.query(xa[hit], k=8); ww = 1 / np.maximum(dd, 1e-7) ** 2
        spd = np.linalg.norm((V[ii] * ww[..., None]).sum(1) / ww.sum(1)[:, None], axis=1)
        r = {"site_flux_share": float(w[thr].sum()), "site_flux_by_inlet": {k: float(w[thr & (ikey == k)].sum()) for k in INL},
             "impinging_flux_share": float(w[hit].sum()), "impinging_flux_by_inlet": {k: float(w[hit & (ikey == k)].sum()) for k in INL},
             "impinging_speed_m_s": float(np.average(spd, weights=w[hit])) if hit.any() else 0.0,
             "impinging_over_site": float(w[hit].sum() / max(w[thr].sum(), 1e-12)),
             "destination_of_site_flux": {}}
        for j, o in enumerate(onames):
            s = float(w[thr & (dest == j)].sum())
            if s > 1e-4: r["destination_of_site_flux"][terr(o)] = r["destination_of_site_flux"].get(terr(o), 0) + s
        if "region_names" in z.files and len(z["region_names"]) and str(z["region_names"][0]) == "sac":
            sac = z["inreg"][:, 0]; r["site_flux_entering_sac"] = float(w[thr & sac].sum() / max(w[thr].sum(), 1e-12))
        res[m][b] = r
        print(m, b, {k: round(v, 3) for k, v in r.items() if isinstance(v, float)}, flush=True)
(D / "site_flow.json").write_text(json.dumps(res, indent=1))

# ---- figure: rows = sites; columns = flux through the site by inlet, flux hitting the apex by inlet, speed of the flow hitting the apex
fig, axes = plt.subplots(2, 3, figsize=(7.4, 5.0))
for row, (b, lab) in enumerate(SITES.items()):
    x = np.arange(len(MODELS))
    for col, key in enumerate(["site_flux_by_inlet", "impinging_flux_by_inlet"]):
        ax = axes[row, col]; bot = np.zeros(len(MODELS))
        for k, c in INL.items():
            v = np.array([res[m][b][key][k] * 100 for m in MODELS]); ax.bar(x, v, bottom=bot, color=c, width=0.7); bot += v
        for i, m in enumerate(MODELS):
            if m.endswith("_A"): ax.bar(i, bot[i], width=0.7, fill=False, hatch="//", edgecolor="white", lw=0)
        ax.set_ylabel(["share of the inflow\nthrough the site (%)", "share of the inflow\nhitting the apex (%)"][col], fontsize=7)
    ax = axes[row, 2]
    ax.bar(x, [res[m][b]["impinging_speed_m_s"] for m in MODELS], color=[COLM[m[:2]] for m in MODELS], width=0.7)
    for i, m in enumerate(MODELS):
        if m.endswith("_A"): ax.patches[i].set_hatch("//"); ax.patches[i].set_edgecolor("white")
    ax.set_ylabel("speed of the flow\nhitting the apex (m/s)", fontsize=7)
    for ax in axes[row]:
        ax.set_xticks(x); ax.set_xticklabels([m.replace("_", " ") for m in MODELS], fontsize=6.5, rotation=45)
        for t, m in zip(ax.get_xticklabels(), MODELS): t.set_color(COLM[m[:2]])
        ax.tick_params(labelsize=6.5); ax.spines[["top", "right"]].set_visible(False)
    axes[row, 0].set_title(lab, fontsize=8, loc="left", fontweight="bold")
fig.legend([plt.Rectangle((0, 0), 1, 1, fc=c) for c in INL.values()] + [plt.Rectangle((0, 0), 1, 1, fc="0.6", hatch="//", ec="white")],
           ["from right ICA", "from left ICA", "from basilar", "with aneurysm (A)"], loc="upper center", ncol=4, fontsize=7, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(D / f"fig_site_flow_{tag}.png", dpi=220); print("wrote", D / f"fig_site_flow_{tag}.png")
