"""Three compact composite figures for the 5-page final report.

Usage (project venv): python tools/postproc/final_report_figures.py <outdir>
  fig1_maps.png     WSS (yellow-orange-red), near-wall speed (purple-pink) and wall pressure (green-blue) on the standard
                    map for D1 R, D2 R, H1, H2; one row per variable, one colour scale per row
  fig2_bifurcations.png   six variables at the five bifurcations + rank of the aneurysm sites (one panel row, one heat map)
  fig3_relationships.png  Spearman correlations, jet speed against apex WSS, velocity along the right ICA-M1-M2 route
Sizes are set for a two-column A4 page (full width 17.6 cm).
"""
import json, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.gridspec import GridSpec
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cow_map, velocity_analysis as va, publication_figures as pf  # noqa: E402

REPO = cow_map.REPO
COL = pf.COL
plt.rcParams.update({"font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
                     "legend.fontsize": 5.5, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.5,
                     "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2, "ytick.major.size": 2})
IN = 1 / 2.54
SHORT = {"ICA terminus L": "ICA L", "ICA terminus R": "ICA R", "MCA bifurcation L": "MCA L", "MCA bifurcation R": "MCA R", "Basilar tip": "BA"}


def template(ax):
    for name, (a, b) in cow_map.TEMPLATE.items():
        ax.plot(*np.c_[a, b], color="0.6", lw=2.6, solid_capstyle="butt", alpha=0.6)
        m = (a + b) / 2; lab = name.replace("_", "").replace("M2", "M2 ").replace("PCom", "PCom ")
        ax.text(*m, lab, fontsize=3.6, ha="center", va="center")
    ax.set_xlim(-9.6, 9.6); ax.set_ylim(-7.4, 6.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Template\n(top view, anterior up)", fontsize=5.5)


def fig1(out):
    models = ["D1_R", "D2_R", "H1", "H2"]
    W = {m: np.load(REPO / f"results/comparison/cow_map/cow_map_{m}.npz", allow_pickle=True)["d"].item() for m in models}
    V = {m: pf.velocity_grid(m) for m in models}
    allm = pf.MODELS
    Wall = {m: np.load(REPO / f"results/comparison/cow_map/cow_map_{m}.npz", allow_pickle=True)["d"].item() for m in allm}
    pr = np.concatenate([g["pressure"].ravel() for m in allm for g in Wall[m]["grids"].values()])
    vv = np.concatenate([g["vel"].ravel() for m in allm for g in pf.velocity_grid(m)["grids"].values()])
    rows = [("wss", W, Normalize(0, 16), "YlOrRd", "WSS (Pa)"), ("vel", V, Normalize(0, np.nanpercentile(vv, 99)), "PuRd", "near-wall speed (m/s)"),
            ("pressure", W, Normalize(np.nanpercentile(pr, 1), np.nanpercentile(pr, 99)), "GnBu", "wall pressure (Pa)")]
    fig = plt.figure(figsize=(17.6 * IN, 7.9 * IN))
    gs = GridSpec(3, 6, figure=fig, width_ratios=[0.72, 1, 1, 1, 1, 0.07], wspace=0.02, hspace=0.04, left=0.005, right=0.955, top=0.935, bottom=0.01)
    template(fig.add_subplot(gs[:, 0]))
    for r, (key, D, norm, cmap, lab) in enumerate(rows):
        for c, m in enumerate(models):
            ax = fig.add_subplot(gs[r, c + 1])
            site = Wall[m]["site"]
            cow_map.draw(ax, D[m], key, norm, cmap, "", site)
            for ln in ax.lines:
                if ln.get_marker() == "o": ln.set_markersize(7); ln.set_markeredgewidth(1.2)
            if r == 0: ax.set_title({"D1_R": "D1 R (aneurysm removed)", "D2_R": "D2 R (aneurysm removed)", "H1": "H1 (healthy)", "H2": "H2 (healthy)"}[m], fontsize=6.3, color=COL[m[:2]])
        cax = fig.add_subplot(gs[r, 5])
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax); cb.set_label(lab, fontsize=5.5, labelpad=2); cb.ax.tick_params(labelsize=5, length=1.5)
    fig.savefig(out / "fig1_maps.png", dpi=300, bbox_inches="tight", pad_inches=0.03); plt.close(fig)


def fig2(out):
    M = json.loads((REPO / "results/comparison/velocity/master_table.json").read_text())
    R = json.loads((REPO / "results/comparison/velocity/site_ranking.json").read_text())
    models = ["D1_R", "D2_R", "H1", "H2"]; B = va.BIFS
    panels = [("angle_deg", "Angle (deg)"), ("wss_mean_pa", "Apex WSS (Pa)"), ("wss_relative", "WSS / parent artery"), ("wss_grad_p99_pa_mm", "WSS gradient (Pa/mm)"),
              ("v_imp_m_s", "Jet speed (m/s)"), ("pt_imp_pa", "Total pressure (Pa)")]
    fig = plt.figure(figsize=(17.6 * IN, 13.2 * IN))
    gs = GridSpec(3, 3, figure=fig, height_ratios=[1, 1, 1.0], hspace=0.62, wspace=0.28, left=0.105, right=0.955, top=0.94, bottom=0.075)
    for i, (k, t) in enumerate(panels):
        ax = fig.add_subplot(gs[i // 3, i % 3])
        for j, b in enumerate(B):
            for q, m in enumerate(models):
                r = [x for x in M if x["model"] == m and x["bifurcation"] == b]
                if not r or r[0].get(k) is None: continue
                x = j + (q - 1.5) * 0.2
                ax.bar(x, r[0][k], 0.19, color=COL[m[:2]], lw=0)
                if b == va.SITE.get(m[:2]) and m.endswith("R"): ax.text(x, r[0][k], "*", ha="center", va="bottom", fontsize=9, fontweight="bold", color="k")
        ax.set_xticks(range(5)); ax.set_xticklabels([SHORT[b] for b in B]); ax.set_title(t)
        if k == "wss_relative": ax.axhline(1, color="0.5", lw=0.5, ls="--")
    VARS = [("angle_deg", "angle"), ("diameter_ratio", "diam.\nratio"), ("wss_mean_pa", "WSS"), ("wss_p99_pa", "WSS\np99"), ("wss_relative", "WSS /\nparent"),
            ("wss_grad_p99_pa_mm", "WSS\ngrad."), ("p_imp_pa", "static\np"), ("pt_imp_pa", "total\np"), ("v_imp_m_s", "jet\nspeed"), ("v_imp_over_U", "jet/U"),
            ("U_ratio", "dau./\npar. U"), ("sec_parent", "sec.\nflow")]
    rows = [("D1_R", "ICA terminus L"), ("H1", "ICA terminus L"), ("H2", "ICA terminus L"), ("D2_R", "MCA bifurcation R"), ("H1", "MCA bifurcation R"), ("H2", "MCA bifurcation R")]
    G = np.full((len(rows), len(VARS)), np.nan)
    for i, (m, b) in enumerate(rows):
        for j, (k, _) in enumerate(VARS):
            rk = R[m][k]["ranks"].get(b)
            if rk: G[i, j] = rk
    ax = fig.add_subplot(gs[2, :]); im = ax.imshow(G, cmap="cividis_r", vmin=1, vmax=5, aspect="auto")
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            if G[i, j] == G[i, j]: ax.text(j, i, f"{int(G[i, j])}", ha="center", va="center", color="white" if G[i, j] <= 2 or G[i, j] >= 4.5 else "black", fontsize=7)
    ax.set_xticks(range(len(VARS))); ax.set_xticklabels([v for _, v in VARS], fontsize=6.5); ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{m.replace('_', ' ')}  {SHORT[b]}" for m, b in rows], fontsize=6.5)
    for t_, (m, b) in zip(ax.get_yticklabels(), rows): t_.set_color(COL[m[:2]])
    ax.axhline(2.5, color="white", lw=2); ax.spines[:].set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.012, pad=0.005, aspect=12); cb.set_label("rank of 5 (1 = highest)", fontsize=6.5, labelpad=1); cb.ax.tick_params(labelsize=6, length=1.5)
    h = [plt.Rectangle((0, 0), 1, 1, fc=COL[m[:2]], lw=0) for m in models]
    fig.legend(h, [m.replace("_", " ") + " (* = aneurysm site)" if m.endswith("R") and m[:2] in va.SITE else m.replace("_", " ") for m in models], ncol=4, loc="lower center", frameon=False, handlelength=0.8, columnspacing=1.5, fontsize=6.5)
    fig.savefig(out / "fig2_bifurcations.png", dpi=300, bbox_inches="tight", pad_inches=0.03); plt.close(fig)


def fig3(out):
    M = json.loads((REPO / "results/comparison/velocity/master_table.json").read_text())
    keys = [("angle_deg", "angle"), ("diameter_ratio", "diam. ratio"), ("wss_mean_pa", "WSS"), ("wss_relative", "WSS rel."), ("wss_grad_p99_pa_mm", "WSS grad."),
            ("v_imp_m_s", "jet speed"), ("v_imp_over_U", "jet / U"), ("pt_imp_pa", "total p"), ("U_parent_m_s", "U parent"), ("Re_parent", "Re"), ("sec_parent", "sec. flow")]
    X = np.array([[r.get(k) if r.get(k) is not None else np.nan for k, _ in keys] for r in M], float); n = len(keys); C = np.full((n, n), np.nan)
    for i in range(n):
        for j in range(n):
            ok = ~np.isnan(X[:, i]) & ~np.isnan(X[:, j]); C[i, j] = spearmanr(X[ok, i], X[ok, j])[0] if ok.sum() > 5 else np.nan
    fig = plt.figure(figsize=(17.6 * IN, 11.6 * IN))
    gs = GridSpec(2, 2, figure=fig, wspace=0.28, hspace=0.78, left=0.085, right=0.985, top=0.94, bottom=0.085)
    ax = fig.add_subplot(gs[0, 0]); im = ax.imshow(C, cmap="PuOr_r", vmin=-1, vmax=1)
    ax.set_xticks(range(n)); ax.set_xticklabels([l for _, l in keys], rotation=90, fontsize=6.5); ax.set_yticks(range(n)); ax.set_yticklabels([l for _, l in keys], fontsize=6.5)
    for i in range(n):
        for j in range(n):
            if i != j and not np.isnan(C[i, j]): ax.text(j, i, f"{C[i, j]:.1f}".replace("-0.", "-.").replace("0.", "."), ha="center", va="center", fontsize=5)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02); cb.ax.tick_params(labelsize=6, length=1.5)
    ax.set_title("a  Spearman correlations", loc="left")
    ax = fig.add_subplot(gs[0, 1])
    for r in M:
        mm = r["model"]; x = r.get("v_imp_over_U"); y = r["wss_mean_pa"]
        if x is None: continue
        site = r["bifurcation"] == va.SITE.get(mm[:2]) and mm.endswith("R")
        mk = {"ICA terminus": "o", "MCA bifurcation": "s", "Basilar tip": "^"}[next(k for k in ("ICA terminus", "MCA bifurcation", "Basilar tip") if r["bifurcation"].startswith(k))]
        ax.scatter(x, y, s=60 if site else 22, marker=mk, facecolor=COL[mm[:2]] if not mm.endswith("A") else "none", edgecolor=COL[mm[:2]], lw=0.9)
    ax.set_xlabel("jet speed / parent velocity"); ax.set_ylabel("apex WSS (Pa)"); ax.set_title("b  Jet and apex WSS", loc="left")
    SR = {m: json.loads(str(np.load(REPO / f"results/comparison/velocity/station_metrics_{m}.npz", allow_pickle=True)["rows"])) for m in ("D1_R", "D2_R", "H1", "H2")}
    for panel, (key, lab, ttl) in zip((gs[1, 0], gs[1, 1]), (("U", "mean velocity (m/s)", "c  Velocity along the right ICA$\\to$M1$\\to$M2 route"), ("p_static", "static pressure (Pa)", "d  Static pressure along the same route"))):
        ax = fig.add_subplot(panel)
        for m in SR:
            x0 = 0.0; xs, ys = [], []
            for seg in ("ICA_R", "M1_R", "M2_R_1"):
                rr = [x for x in SR[m] if x["seg"] == seg]
                if not rr: continue
                L = rr[0]["seg_length_mm"]; xs += list(x0 + np.array([x["s_frac"] for x in rr]) * L); ys += [abs(x[key]) for x in rr]; x0 += L
            ax.plot(xs, ys, color=COL[m[:2]], lw=1.1, label=m.replace("_", " "))
        ax.set_xlabel("distance along the route (mm)"); ax.set_ylabel(lab); ax.set_title(ttl, loc="left")
    ax.legend(frameon=False, ncol=2, loc="upper right", borderpad=0)
    fig.savefig(out / "fig3_relationships.png", dpi=300, bbox_inches="tight", pad_inches=0.03); plt.close(fig)


def fig0(out):
    """Models (D1, D2 with/without aneurysm; H1, H2 surfaces) and the outflow split, one compact figure."""
    from PIL import Image
    rep = REPO / "report/CoW_Group_Preliminary_Report_20261116/figures"
    fig = plt.figure(figsize=(17.6 * IN, 5.3 * IN))
    gs = GridSpec(2, 3, figure=fig, width_ratios=[1.0, 1.55, 1.2], height_ratios=[1, 1], wspace=0.06, hspace=0.02, left=0.0, right=0.995, top=0.94, bottom=0.0)
    ax = fig.add_subplot(gs[:, 0]); ax.imshow(Image.open(rep / "fig_aneurysm_location.png")); ax.axis("off")
    ax.set_title("a  D1, D2: A (red) and R (orange)", fontsize=6, loc="left")
    for r, (m, f) in enumerate((("H1", "H1_surface-remesh_preview_mca-split_20261116.png"), ("H2", "H2_surface-remesh_preview_mca-split_20261116.png"))):
        ax = fig.add_subplot(gs[r, 1]); im = Image.open(rep / f).convert("RGB"); w, h = im.size
        ax.imshow(im.crop((0, int(h * 0.12), w, int(h * 0.88)))); ax.axis("off")
        ax.set_title(("b  " if r == 0 else "c  ") + m + " (top, front, side)", fontsize=6, loc="left", color=COL[m])
    ax = fig.add_subplot(gs[:, 2]); ax.set_position([0.735, 0.17, 0.255, 0.68])
    tcol = {"ACA": "#56B4E9", "MCA": "#E69F00", "PCA": "#999999"}; HEALTHY = {"ACA": (24, 28), "MCA": (50, 52), "PCA": (22, 24)}
    models = ["D1_R", "D2_R", "H1", "H2"]
    for kk, t_ in enumerate(("ACA", "MCA", "PCA")):
        lo, hi = HEALTHY[t_]; ax.axhspan(lo, hi, xmin=kk / 3 + 0.02, xmax=(kk + 1) / 3 - 0.02, color=tcol[t_], alpha=0.3, lw=0)
        for i, m in enumerate(models):
            cfg = cow_map.MODELS[m]
            s = json.loads((REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_summary_{cfg['tag']}.json").read_text())["mass_flow_kg_s"]
            tot = sum(v for k2, v in s.items() if k2.startswith("inlet")); share = 100 * sum(-v for k2, v in s.items() if k2.startswith(f"outlet_{t_.lower()}")) / tot
            x = kk + (i - 1.5) * 0.2; ax.bar(x, share, 0.19, color=COL[m[:2]], lw=0); ax.text(x, share + 0.8, f"{share:.0f}", ha="center", fontsize=4.6)
    ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["ACA", "MCA", "PCA"]); ax.set_ylabel("share of the inflow (%)"); ax.set_ylim(0, 78)
    ax.set_title("d  Outflow by territory", fontsize=6, loc="left")
    h = [plt.Rectangle((0, 0), 1, 1, fc=COL[m[:2]], lw=0) for m in models]
    ax.legend(h, [m.replace("_", " ") for m in models], ncol=4, frameon=False, loc="upper center", fontsize=5, handlelength=0.7, columnspacing=0.6, borderpad=0.1)
    fig.savefig(out / "fig0_models.png", dpi=300, bbox_inches="tight", pad_inches=0.03); plt.close(fig)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    fig0(out); fig1(out); fig2(out); fig3(out); print("written to", out)
