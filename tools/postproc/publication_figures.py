"""Figures of the manuscript: 2D maps in one colour family per variable, bifurcation panels, site ranking, routes.

Usage (project venv): python tools/postproc/publication_figures.py <outdir> [--date 20261116]
Needs: results/comparison/cow_map/cow_map_<M>.npz (wall maps, cow_map.py), results/comparison/velocity/ (velocity_analysis.py).

Colour design (one family per variable, so a panel can be told apart at a glance; all colour-blind safe):
  wall shear stress      YlOrRd  (yellow-orange-red), absolute scale, the same for every model
  wall pressure          GnBu    (green-blue), absolute scale, the same for every model
  near-wall velocity     PuRd    (purple-pink), absolute scale, the same for every model
  relative to a reference (WSS / mean, A - R, patient - healthy)   PuOr diverging, centred on the reference
  models in line / bar charts   Okabe-Ito: D1 vermillion, D2 blue, H1 reddish purple, H2 bluish green (A models dashed)
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm, Normalize, LogNorm
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cow_map, velocity_analysis as va  # noqa: E402

REPO = cow_map.REPO
COL = {"D1": "#D55E00", "D2": "#0072B2", "H1": "#CC79A7", "H2": "#009E73"}
MODELS = ["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"]
NICE = {"D1_A": "D1 A (aneurysm)", "D1_R": "D1 R (aneurysm removed)", "D2_A": "D2 A (aneurysm)",
        "D2_R": "D2 R (aneurysm removed)", "H1": "H1 (healthy)", "H2": "H2 (healthy)"}
CM = dict(wss="YlOrRd", pressure="GnBu", velocity="PuRd", rel="PuOr_r")
LAB = {"ICA terminus L": "ICA end L", "ICA terminus R": "ICA end R", "MCA bifurcation L": "MCA split L",
       "MCA bifurcation R": "MCA split R", "Basilar tip": "Basilar tip"}
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.labelsize": 8, "legend.fontsize": 7, "figure.dpi": 150,
                     "axes.spines.top": False, "axes.spines.right": False})


def lw_style(m):
    return dict(color=COL[m[:2]], ls="--" if m.endswith("A") else "-", lw=1.5 if not m.endswith("A") else 1.1)


def velocity_grid(m):
    z = np.load(REPO / f"results/comparison/velocity/station_metrics_{m}.npz", allow_pickle=True)
    rows = json.loads(str(z["rows"])); nw = z["nearwall"]
    grids, info = {}, {}
    segs = sorted({r["seg"] for r in rows})
    for seg in segs:
        rr = [r for r in rows if r["seg"] == seg]
        s = np.array([r["s_frac"] for r in rr]); G = np.array([nw[r["k"]] for r in rr])   # (stations, NT)
        for j in range(G.shape[1]):   # fill empty angle bins from the nearest valid one (circular)
            col = G[:, j]
            if np.isnan(col).any():
                for i in np.flatnonzero(np.isnan(col)):
                    for dj in (1, 2, 3, 4):
                        c = [G[i, (j + dj) % G.shape[1]], G[i, (j - dj) % G.shape[1]]]
                        c = [x for x in c if x == x]
                        if c: G[i, j] = np.mean(c); break
        fine = (np.arange(cow_map.NS) + 0.5) / cow_map.NS
        g = np.array([np.interp(fine, s, np.nan_to_num(G[:, j], nan=np.nanmean(G))) for j in range(G.shape[1])]).T
        grids[seg] = {"vel": g}
        info[seg] = dict(mean_d_mm=float(np.mean([r["D"] for r in rr])), length_mm=rr[0]["seg_length_mm"])
    return dict(grids=grids, info=info)


def map_figure(D, key, norm, cmap, label, fname, title, ncols=4):
    fig, axs = plt.subplots(2, ncols, figsize=(3.05 * ncols, 6.3))
    cow_map.legend_panel(axs[0, 0]); axs[0, 0].set_title("Template (top view, anterior up)", fontsize=8)
    pos = [axs[0, 1], axs[0, 2], axs[0, 3], axs[1, 0], axs[1, 1], axs[1, 2]]
    for ax, m in zip(pos, MODELS):
        cow_map.draw(ax, D[m], key, norm, cmap, NICE[m], D[m].get("site")); ax.set_title(NICE[m], fontsize=8.5, color=COL[m[:2]])
    axs[1, 3].axis("off")
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axs[1, 3], fraction=0.9, aspect=18, pad=0.0, location="left")
    cb.set_label(label)
    fig.suptitle(title, fontsize=9.5, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(fname, dpi=220, bbox_inches="tight"); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("outdir"); ap.add_argument("--date", default="20261116")
    a = ap.parse_args(); out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    W = {m: np.load(REPO / f"results/comparison/cow_map/cow_map_{m}.npz", allow_pickle=True)["d"].item() for m in MODELS}
    for m in MODELS:
        W[m]["site"] = W[m].get("site")
    V = {m: velocity_grid(m) for m in MODELS}
    for m in MODELS: V[m]["site"] = W[m]["site"]
    # 1-3: absolute maps, common scale
    map_figure(W, "wss", Normalize(0, 16), CM["wss"], "Wall shear stress (Pa)", out / f"fig_map_wss_{a.date}.png",
               "Wall shear stress on the standard Circle of Willis map (same scale in every panel)")
    pmax = np.nanpercentile(np.concatenate([g["pressure"].ravel() for m in MODELS for g in W[m]["grids"].values()]), 99)
    pmin = np.nanpercentile(np.concatenate([g["pressure"].ravel() for m in MODELS for g in W[m]["grids"].values()]), 1)
    map_figure(W, "pressure", Normalize(pmin, pmax), CM["pressure"], "Wall static pressure (Pa, gauge)", out / f"fig_map_pressure_{a.date}.png",
               "Wall pressure on the standard map (outlets at 0 Pa; same scale in every panel)")
    vmax = np.nanpercentile(np.concatenate([g["vel"].ravel() for m in MODELS for g in V[m]["grids"].values()]), 99)
    map_figure(V, "vel", Normalize(0, vmax), CM["velocity"], "Near-wall speed, 0.55-0.95 R (m/s)", out / f"fig_map_velocity_{a.date}.png",
               "Near-wall velocity on the standard map (mean speed in the outer shell of each section; same scale in every panel)")
    map_figure(W, "wssnorm", TwoSlopeNorm(1.0, 0.0, 3.0), CM["rel"], "WSS / the model's mean wall WSS", out / f"fig_map_wssrel_{a.date}.png",
               "Wall shear stress relative to each model's mean (orange above, purple below the model average)")
    # differences
    pairs = [("D1_R", "H1"), ("D2_R", "H1"), ("D1_R", "H2"), ("D2_R", "H2"), ("D1_A", "D1_R"), ("D2_A", "D2_R")]
    fig, axs = plt.subplots(2, 3, figsize=(10.2, 6.6)); norm = TwoSlopeNorm(0.0, -1.5, 1.5)
    for ax, (p, q) in zip(axs.ravel(), pairs):
        dd = dict(grids={}, info=W[p]["info"])
        for name in W[p]["grids"]:
            if name in W[q]["grids"]: dd["grids"][name] = {"d": W[p]["grids"][name]["wssnorm"] - W[q]["grids"][name]["wssnorm"]}
        cow_map.draw(ax, dd, "d", norm, CM["rel"], "", W[p]["site"] or W[q]["site"])
        ax.set_title(f"{p.replace('_', ' ')} − {q.replace('_', ' ')}", fontsize=8.5)
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=CM["rel"]), ax=axs, shrink=0.55, pad=0.01, label="difference of WSS / model mean")
    fig.suptitle("Where one model is more loaded (orange) or less loaded (purple) than another", fontsize=9.5)
    fig.savefig(out / f"fig_map_diff_{a.date}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

    # bifurcation panels
    M = json.loads((REPO / "results/comparison/velocity/master_table.json").read_text())
    BIFS = va.BIFS
    panels = [("angle_deg", "Angle between the daughters (deg)"), ("diameter_ratio", "Daughter / parent diameter"),
              ("wss_mean_pa", "Mean WSS, apex region (Pa)"), ("wss_relative", "WSS / parent artery"),
              ("wss_grad_p99_pa_mm", "WSS gradient, 99th pct. (Pa/mm)"), ("v_imp_m_s", "Velocity at the impingement point (m/s)"),
              ("U_ratio", "Daughter / parent mean velocity"), ("pt_imp_pa", "Total pressure at the impingement point (Pa)")]
    fig, axs = plt.subplots(2, 4, figsize=(11, 5.2))
    for ax, (k, t) in zip(axs.ravel(), panels):
        for i, m in enumerate(MODELS):
            for j, b in enumerate(BIFS):
                r = [x for x in M if x["model"] == m and x["bifurcation"] == b]
                if not r or r[0].get(k) is None: continue
                x = j + (i - 2.5) * 0.14; v = r[0][k]
                ax.bar(x, v, 0.13, color=COL[m[:2]] if not m.endswith("A") else "white", edgecolor=COL[m[:2]], lw=0.9,
                       hatch="//" if m.endswith("A") else None)
                site = (m[:2] in va.SITE and va.SITE[m[:2]] == b and m.endswith("R"))
                if site: ax.text(x, v, "*", ha="center", va="bottom", fontsize=11, fontweight="bold")
        ax.set_xticks(range(5)); ax.set_xticklabels([LAB[b] for b in BIFS], rotation=35, ha="right"); ax.set_title(t)
        if k in ("wss_relative", "U_ratio"): ax.axhline(1, color="0.6", lw=0.6, ls="--")
    h = [plt.Rectangle((0, 0), 1, 1, fc=COL[m[:2]], ec=COL[m[:2]]) if not m.endswith("A") else plt.Rectangle((0, 0), 1, 1, fc="white", ec=COL[m[:2]], hatch="//") for m in MODELS]
    fig.legend(h, MODELS, ncol=6, loc="lower center", bbox_to_anchor=(0.5, -0.02), frameon=False)
    fig.suptitle("Variables at the five main bifurcations (* = aneurysm site; hatched = with aneurysm)", fontsize=9.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96)); fig.savefig(out / f"fig_bifurcation_variables_{a.date}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

    # ranking heatmap: rank of the aneurysm site (D*_R) or its equivalent among the bifurcations of the model
    R = json.loads((REPO / "results/comparison/velocity/site_ranking.json").read_text())
    VARS = [("angle_deg", "angle"), ("diameter_ratio", "diameter\nratio"), ("wss_mean_pa", "WSS\nmean"), ("wss_p99_pa", "WSS\np99"),
            ("wss_relative", "WSS /\nparent"), ("wss_grad_p99_pa_mm", "WSS\ngradient"), ("p_imp_pa", "static\npressure"),
            ("pt_imp_pa", "total\npressure"), ("v_imp_m_s", "jet\nspeed"), ("v_imp_over_U", "jet speed\n/ U"),
            ("U_ratio", "daughter /\nparent U"), ("sec_parent", "secondary\nflow, parent")]
    rows = [("D1_R", "ICA terminus L"), ("H1", "ICA terminus L"), ("H2", "ICA terminus L"),
            ("D2_R", "MCA bifurcation R"), ("H1", "MCA bifurcation R"), ("H2", "MCA bifurcation R")]
    G = np.full((len(rows), len(VARS)), np.nan); N = np.zeros_like(G)
    for i, (m, b) in enumerate(rows):
        for j, (k, _) in enumerate(VARS):
            e = R[m][k]; rk = e["ranks"].get(b)
            if rk: G[i, j] = rk; N[i, j] = e["n"]
    fig, ax = plt.subplots(figsize=(8.6, 3.5))
    im = ax.imshow(G, cmap="cividis_r", vmin=1, vmax=5, aspect="auto")
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            if G[i, j] == G[i, j]: ax.text(j, i, f"{int(G[i, j])}", ha="center", va="center", color="white" if G[i, j] <= 2 or G[i, j] >= 4.5 else "black", fontsize=8)
    ax.set_xticks(range(len(VARS))); ax.set_xticklabels([v for _, v in VARS], fontsize=7)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{m.replace('_', ' ')}  {LAB[b]}" for m, b in rows])
    ax.axhline(2.5, color="white", lw=2.5)
    fig.colorbar(im, ax=ax, label="rank among the 5 bifurcations of the model (1 = highest)", fraction=0.025, pad=0.01)
    ax.set_title("Where the aneurysm sites rank: D1 R and D2 R at the site, healthy models at the same bifurcation", fontsize=9)
    fig.tight_layout(); fig.savefig(out / f"fig_site_ranking_{a.date}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

    # routes: velocity, pressure, WSS along fixed routes
    routes = {"left ICA → M1 → M2": ["ICA_L", "M1_L", "M2_L_1"], "right ICA → M1 → M2": ["ICA_R", "M1_R", "M2_R_1"],
              "BA → left P": ["BA", "P_L"], "BA → right P": ["BA", "P_R"]}
    SR = {m: json.loads(str(np.load(REPO / f"results/comparison/velocity/station_metrics_{m}.npz", allow_pickle=True)["rows"])) for m in MODELS}
    quant = [("U", "Mean velocity (m/s)", 1.0), ("p_static", "Static pressure (Pa)", 1.0), ("wss", "Wall shear stress (Pa)", 1.0)]
    fig, axs = plt.subplots(3, 4, figsize=(11, 6.6), sharex="col")
    for c, (title, segs) in enumerate(routes.items()):
        for r_, (q, lab, _) in enumerate(quant):
            ax = axs[r_, c]
            for m in MODELS:
                x0 = 0.0
                for sname in segs:
                    rr = [x for x in SR[m] if x["seg"] == sname]
                    if not rr: x0 += 1; continue
                    L = rr[0]["seg_length_mm"]; xs = x0 + np.array([x["s_frac"] for x in rr]) * L
                    if q == "wss":
                        g = W[m]["grids"].get(sname)
                        if g is None: x0 += L; continue
                        ys = np.nanmean(g["wss"], axis=1); xs = x0 + (np.arange(cow_map.NS) + 0.5) / cow_map.NS * L
                    else:
                        ys = np.array([abs(x[q]) if q == "U" else x[q] for x in rr])
                    ax.plot(xs, ys, label=m if sname == segs[0] else None, **lw_style(m))
                    x0 += L
            if r_ == 0: ax.set_title(title)
            if c == 0: ax.set_ylabel(lab)
            if r_ == 2: ax.set_xlabel("distance along the route (mm)")
    axs[0, 0].legend(ncol=2, frameon=False)
    fig.suptitle("Velocity, pressure and wall shear stress along fixed routes (dashed = with aneurysm)", fontsize=9.5)
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(out / f"fig_routes_{a.date}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

    # relationships between variables (all bifurcations of all models)
    keys = [("angle_deg", "angle"), ("diameter_ratio", "diam. ratio"), ("wss_mean_pa", "WSS mean"), ("wss_relative", "WSS rel."),
            ("wss_grad_p99_pa_mm", "WSS grad."), ("v_imp_m_s", "v imp."), ("v_imp_over_U", "v imp./U"), ("pt_imp_pa", "p total"),
            ("p_imp_pa", "p static"), ("U_parent_m_s", "U parent"), ("Re_parent", "Re"), ("sec_parent", "sec. flow")]
    X = np.array([[r.get(k) if r.get(k) is not None else np.nan for k, _ in keys] for r in M], float)
    n = len(keys); C = np.full((n, n), np.nan)
    for i in range(n):
        for j in range(n):
            ok = ~np.isnan(X[:, i]) & ~np.isnan(X[:, j])
            if ok.sum() > 5: C[i, j] = spearmanr(X[ok, i], X[ok, j])[0]
    json.dump({"keys": [k for k, _ in keys], "spearman": np.round(C, 3).tolist(), "n_rows": len(M)}, open(out / "spearman.json", "w"))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw=dict(width_ratios=[1.1, 1]))
    ax = axs[0]; im = ax.imshow(C, cmap="PuOr_r", vmin=-1, vmax=1)
    ax.set_xticks(range(n)); ax.set_xticklabels([l for _, l in keys], rotation=60, ha="right"); ax.set_yticks(range(n)); ax.set_yticklabels([l for _, l in keys])
    for i in range(n):
        for j in range(n):
            if not np.isnan(C[i, j]) and i != j: ax.text(j, i, f"{C[i, j]:.1f}", ha="center", va="center", fontsize=5.5)
    fig.colorbar(im, ax=ax, label="Spearman rank correlation", fraction=0.046, pad=0.02)
    ax.set_title(f"Correlation between variables ({len(M)} bifurcations, 6 models)")
    ax = axs[1]
    xx = [r["v_imp_over_U"] if r.get("v_imp_over_U") is not None else np.nan for r in M]; yy = [r["wss_mean_pa"] for r in M]
    for r, x_, y_ in zip(M, xx, yy):
        mm = r["model"]; site = r["bifurcation"] == va.SITE.get(mm[:2]) and mm.endswith("R")
        ax.scatter(x_, y_, s=70 if site else 28, facecolor=COL[mm[:2]] if not mm.endswith("A") else "none", edgecolor=COL[mm[:2]], lw=1.2,
                   marker={"ICA terminus": "o", "MCA bifurcation": "s", "Basilar tip": "^"}[next(k for k in ("ICA terminus", "MCA bifurcation", "Basilar tip") if r["bifurcation"].startswith(k))])
    ok = ~np.isnan(xx)
    rho = spearmanr(np.array(xx)[ok], np.array(yy)[ok])[0]
    ax.set_xlabel("Impingement velocity / mean velocity of the parent"); ax.set_ylabel("Mean WSS, apex region (Pa)")
    ax.set_title(f"Impingement jet and apex WSS (Spearman {rho:.2f})")
    for m in ("D1", "D2", "H1", "H2"): ax.scatter([], [], color=COL[m], label=m)
    ax.scatter([], [], facecolor="none", edgecolor="k", label="A models (hollow)")
    for k_, mk in (("ICA terminus", "o"), ("MCA bifurcation", "s"), ("Basilar tip", "^")): ax.scatter([], [], marker=mk, color="0.5", label=k_)
    ax.legend(ncol=2, frameon=False)
    fig.tight_layout(); fig.savefig(out / f"fig_relationships_{a.date}.png", dpi=220, bbox_inches="tight"); plt.close(fig)

    # flow split with the new palette
    fig, ax = plt.subplots(figsize=(6.4, 3.0)); tcol = {"ACA": "#56B4E9", "MCA": "#E69F00", "PCA": "#999999"}
    HEALTHY = {"ACA": (24, 28), "MCA": (50, 52), "PCA": (22, 24)}
    for kk, t in enumerate(("ACA", "MCA", "PCA")):
        lo, hi = HEALTHY[t]; ax.axhspan(lo, hi, xmin=kk / 3 + 0.02, xmax=(kk + 1) / 3 - 0.02, color=tcol[t], alpha=0.25, lw=0)
        for i, m in enumerate(MODELS):
            cfg = cow_map.MODELS[m]
            s = json.loads((REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_summary_{cfg['tag']}.json").read_text())["mass_flow_kg_s"]
            tot = sum(v for k2, v in s.items() if k2.startswith("inlet")); share = 100 * sum(-v for k2, v in s.items() if k2.startswith(f"outlet_{t.lower()}")) / tot
            x = kk + (i - 2.5) * 0.14
            ax.bar(x, share, 0.13, color=COL[m[:2]] if not m.endswith("A") else "white", edgecolor=COL[m[:2]], hatch="//" if m.endswith("A") else None, lw=0.9)
            ax.text(x, share + 0.8, f"{share:.0f}", ha="center", fontsize=5.5)
    ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["Anterior (ACA)", "Middle (MCA)", "Posterior (PCA)"]); ax.set_ylabel("Share of the inflow (%)"); ax.set_ylim(0, 72)
    ax.legend(h, MODELS, ncol=6, frameon=False, loc="upper center", fontsize=6.5, handlelength=1.0, columnspacing=0.8)
    ax.set_title("Outflow by territory; shaded = healthy range", fontsize=8.5)
    fig.tight_layout(); fig.savefig(out / f"fig_flow_split_{a.date}.png", dpi=220, bbox_inches="tight"); plt.close(fig)
    print("figures written to", out)


if __name__ == "__main__":
    main()
