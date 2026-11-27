"""Figures for the final presentation (slides 10-13) and the final report, made at their size on the slide.

Usage (mcp venv): python tools/postproc/final_presentation_figures.py
Needs: results/comparison/flow/site_wss/wss3d_<site>_<M>.png (pv_site_wss.py), results/comparison/velocity/site_ranking.json,
       results/comparison/flow/flow_paths.json and streamlines_<M>.npz (flow_paths.py; npz git-ignored, regenerate if missing).
Writes results/comparison/final_presentation/:
 wss3d_d2.png, wss3d_d1.png, wss3d_removal.png  2 x 2 grids of 3D wall WSS at the site, one shared 0-16 Pa colour bar
 rank_d2.png, rank_d1.png, rank_removal.png     rank of the site among the five bifurcations of its own model (1 = highest),
                                                 flow and geometry variables only (no pressure; supervisor 18/11/2026)
 neck_inflow.png + neck_inflow.json             share of the inflow carried by each inlet, and which inlet feeds the paths that cross
                                                 the aneurysm neck (black paths of Fig. 8) with the share of that inlet's flow that does
Style matches the deck: Garamond, slate text, teal = healthy, burgundy = patient.
"""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.image import imread

REPO = Path(__file__).resolve().parents[2]; FL = REPO / "results/comparison/flow"; OUT = REPO / "results/comparison/final_presentation"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "Garamond", "font.size": 11, "text.color": "#22313C", "axes.labelcolor": "#22313C",
                     "xtick.color": "#22313C", "ytick.color": "#22313C", "savefig.dpi": 300})
TXT, GREY, TEAL, BURG = "#22313C", "#65727B", "#176C73", "#843144"
LAB = {"H1": "H1 healthy", "H2": "H2 healthy", "D1_A": "D1 with aneurysm", "D1_R": "D1 aneurysm removed",
       "D2_A": "D2 with aneurysm", "D2_R": "D2 aneurysm removed"}
COL = lambda m: TEAL if m.startswith("H") else BURG
YLORRD = plt.get_cmap("YlOrRd")
PT = 1 / 72


def wss_grid(cells, fname, w_pt=372, h_pt=300):
    """cells: list of 4 (site, model). 2 x 2 renders + one vertical colour bar."""
    fig = plt.figure(figsize=(w_pt * PT, h_pt * PT))
    gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 0.07], wspace=0.06, hspace=0.16, left=0.01, right=0.88, top=0.93, bottom=0.02)
    for k, (site, m) in enumerate(cells):
        ax = fig.add_subplot(gs[k // 2, k % 2])
        im = imread(FL / "site_wss" / f"wss3d_{site}_{m}.png"); ax.imshow(im); ax.set_axis_off()
        ax.set_title(LAB[m], fontsize=11.5, color=COL(m), pad=2)
    cax = fig.add_subplot(gs[:, 2])
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=YLORRD, norm=plt.Normalize(0, 16)), cax=cax)
    cb.set_ticks([0, 4, 8, 12, 16]); cb.ax.tick_params(labelsize=10, length=2); cb.outline.set_visible(False)
    cb.set_label("WSS (Pa)", fontsize=11)
    fig.savefig(OUT / fname, facecolor="white"); plt.close(fig)


VARS = [("angle_deg", "Bifurcation angle"), ("diameter_ratio", "Daughter / parent diameter"), ("wss_mean_pa", "WSS (mean)"),
        ("wss_relative", "WSS / parent artery"), ("wss_grad_p99_pa_mm", "WSS gradient"), ("v_imp_m_s", "Speed at the apex"),
        ("v_imp_over_U", "Jet / parent velocity"), ("U_ratio", "Daughter / parent velocity")]
R = json.loads((REPO / "results/comparison/velocity/site_ranking.json").read_text())
RANKMAP = ListedColormap(["#176C73", "#4E9A9E", "#8CC0C1", "#C4DFDF", "#EEF5F5"])


def rank_map(cols, fname, w_pt=430, h_pt=300):
    """cols: list of (model, bifurcation). Rows = variables, cells = rank within the model."""
    G = np.array([[R[m][k]["ranks"].get(b, np.nan) for (m, b) in cols] for k, _ in VARS], float)
    fig, ax = plt.subplots(figsize=(w_pt * PT, h_pt * PT))
    fig.subplots_adjust(left=0.36, right=0.99, top=0.83, bottom=0.08)
    ax.imshow(G, cmap=RANKMAP, vmin=0.5, vmax=5.5, aspect="auto")
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            if G[i, j] == G[i, j]:
                ax.text(j, i, f"{int(G[i, j])}", ha="center", va="center", fontsize=13, fontweight="bold", color="white" if G[i, j] <= 2 else TXT)
    ax.set_yticks(range(len(VARS))); ax.set_yticklabels([v for _, v in VARS], fontsize=11)
    ax.set_xticks(range(len(cols))); ax.xaxis.tick_top()
    ax.set_xticklabels([LAB[m].replace(" with", "\nwith").replace(" aneurysm removed", "\nremoved").replace(" healthy", "\nhealthy") for m, _ in cols], fontsize=10.5)
    for t, (m, _) in zip(ax.get_xticklabels(), cols): t.set_color(COL(m))
    ax.set_xticks(np.arange(-0.5, len(cols)), minor=True); ax.set_yticks(np.arange(-0.5, len(VARS)), minor=True)
    ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="both", length=0); ax.spines[:].set_visible(False)
    fig.text(0.36, 0.015, "1 = highest of the five bifurcations of that model; 5 = lowest", fontsize=9.5, color=GREY)
    fig.savefig(OUT / fname, facecolor="white"); plt.close(fig)


L, M = "ICA terminus L", "MCA bifurcation R"
wss_grid([("d2", "H1"), ("d2", "H2"), ("d2", "D2_R"), ("d2", "D2_A")], "wss3d_d2.png")
wss_grid([("d1", "H1"), ("d1", "H2"), ("d1", "D1_R"), ("d1", "D1_A")], "wss3d_d1.png")
wss_grid([("d1", "D1_A"), ("d1", "D1_R"), ("d2", "D2_A"), ("d2", "D2_R")], "wss3d_removal.png")
rank_map([("H1", M), ("H2", M), ("D2_R", M), ("D2_A", M)], "rank_d2.png")
rank_map([("H1", L), ("H2", L), ("D1_R", L), ("D1_A", L)], "rank_d1.png")
rank_map([("D1_A", L), ("D1_R", L), ("D2_A", M), ("D2_R", M)], "rank_removal.png")

# ---- neck inflow: does the inlet whose paths cross the aneurysm neck carry more flow than the others?
J = json.loads((FL / "flow_paths.json").read_text())
INL = {"ICA_R": ("Right ICA", "#EE6677"), "ICA_L": ("Left ICA", "#4477AA"), "BA": ("Basilar", "#228833")}
key = lambda n: "BA" if n.upper().endswith("BA") else ("ICA_R" if "ICA_R" in n.upper() else "ICA_L")
MODELS = ["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"]
res = {}
for m in MODELS:
    share = {key(n): v["inlet_flux_share"] for n, v in J[m]["per_inlet"].items()}
    r = {"inflow_share": share}
    f = FL / f"streamlines_{m}.npz"
    if m[:2] in ("D1", "D2") and f.exists():
        z = np.load(f, allow_pickle=True); rn = [str(s) for s in z["region_names"]]; names = [key(str(s)) for s in z["inlet_names"]]
        vis = z["inreg"][:, rn.index("neck")]; w = z["w"]; inl = z["inlet"]
        r["neck_flux_share_of_total"] = float(w[vis].sum())
        r["neck_origin"] = {names[i]: float(w[vis & (inl == i)].sum() / w[vis].sum()) for i in range(len(names))}
        r["inlet_flow_through_neck"] = {names[i]: float(w[vis & (inl == i)].sum() / w[inl == i].sum()) for i in range(len(names))}
        r["feeding_inlet"] = max(r["neck_origin"], key=r["neck_origin"].get)
    res[m] = r
(OUT / "neck_inflow.json").write_text(json.dumps(res, indent=1))

fig, ax = plt.subplots(figsize=(340 * PT, 272 * PT)); fig.subplots_adjust(left=0.14, right=0.99, top=0.80, bottom=0.17)
x = np.arange(len(MODELS)); bw = 0.26
for j, (k, (lab, c)) in enumerate(INL.items()):
    v = np.array([res[m]["inflow_share"][k] * 100 for m in MODELS])
    bars = ax.bar(x + (j - 1) * bw, v, bw, color=c, label=lab)
    for i, m in enumerate(MODELS):
        if res[m].get("feeding_inlet") == k:
            bars[i].set_edgecolor("black"); bars[i].set_linewidth(1.8)
            ax.annotate(f"{100 * res[m]['inlet_flow_through_neck'][k]:.0f} %", (x[i] + (j - 1) * bw, v[i]), xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=9.5, fontweight="bold")
SHORT = {"D1_A": "D1 A\n(aneurysm)", "D1_R": "D1 R\n(removed)", "D2_A": "D2 A\n(aneurysm)", "D2_R": "D2 R\n(removed)", "H1": "H1\n(healthy)", "H2": "H2\n(healthy)"}
ax.set_xticks(x); ax.set_xticklabels([SHORT[m] for m in MODELS], fontsize=9.5)
for t, m in zip(ax.get_xticklabels(), MODELS): t.set_color(COL(m))
ax.set_ylabel("share of the total inflow (%)", fontsize=10.5); ax.set_ylim(0, 62); ax.tick_params(labelsize=9.5, length=2)
ax.spines[["top", "right"]].set_visible(False); ax.spines[["left", "bottom"]].set_color("#9AA3A9")
h, l = ax.get_legend_handles_labels()
h.append(plt.Rectangle((0, 0), 1, 1, fc="white", ec="black", lw=1.8)); l.append("feeds the neck (black paths)")
fig.legend(h, l, loc="upper center", ncol=2, fontsize=9.5, frameon=False, bbox_to_anchor=(0.56, 1.0), handlelength=1.2, columnspacing=1.0)
fig.text(0.14, 0.015, "Number above a black-outlined bar: share of that inlet's flow that crosses the neck", fontsize=8.5, color=GREY)
fig.savefig(OUT / "neck_inflow.png", facecolor="white"); plt.close(fig)
print(json.dumps({m: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in ("feeding_inlet", "neck_flux_share_of_total")} for m, r in res.items()}))
print("wrote", OUT)

# ---- report versions (27/11/2026): same content, report fonts and sizes, written to report/CoW_Final_Report_20261127/figures/
RF = REPO / "report/CoW_Final_Report_20261127/figures"; RF.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 8})
CM = 1 / 2.54
SHORTR = {"H1": "H1 healthy", "H2": "H2 healthy", "D1_R": "D1 removed", "D1_A": "D1 aneurysm", "D2_R": "D2 removed", "D2_A": "D2 aneurysm"}

fig = plt.figure(figsize=(17.4 * CM, 9.2 * CM))
gs = fig.add_gridspec(2, 5, width_ratios=[1, 1, 1, 1, 0.06], wspace=0.04, hspace=0.12, left=0.04, right=0.93, top=0.95, bottom=0.01)
for r, (site, ms, name) in enumerate((("d2", ["H1", "H2", "D2_R", "D2_A"], "Right MCA split"), ("d1", ["H1", "H2", "D1_R", "D1_A"], "Left ICA"))):
    for c, m in enumerate(ms):
        ax = fig.add_subplot(gs[r, c]); ax.imshow(imread(FL / "site_wss" / f"wss3d_{site}_{m}.png")); ax.set_axis_off()
        ax.set_title(SHORTR[m], fontsize=8, color=COL(m), pad=1)
    fig.text(0.012, 0.73 - 0.47 * r, name, rotation=90, ha="center", va="center", fontsize=8.5, fontweight="bold")
cax = fig.add_subplot(gs[:, 4]); cb = fig.colorbar(plt.cm.ScalarMappable(cmap=YLORRD, norm=plt.Normalize(0, 16)), cax=cax)
cb.set_ticks([0, 4, 8, 12, 16]); cb.ax.tick_params(labelsize=7, length=2); cb.outline.set_visible(False); cb.set_label("WSS (Pa)", fontsize=8)
fig.savefig(RF / "fig10_wss3d_sites.png", facecolor="white"); plt.close(fig)

cols = [("H1", L), ("H2", L), ("D1_R", L), ("D1_A", L), ("H1", M), ("H2", M), ("D2_R", M), ("D2_A", M)]
G = np.array([[R[m][k]["ranks"].get(b, np.nan) for (m, b) in cols] for k, _ in VARS], float)
fig, ax = plt.subplots(figsize=(17.4 * CM, 5.6 * CM)); fig.subplots_adjust(left=0.19, right=0.99, top=0.80, bottom=0.03)
ax.imshow(G, cmap=RANKMAP, vmin=0.5, vmax=5.5, aspect="auto")
for i in range(G.shape[0]):
    for j in range(G.shape[1]):
        ax.text(j, i, f"{int(G[i, j])}", ha="center", va="center", fontsize=8.5, fontweight="bold", color="white" if G[i, j] <= 2 else TXT)
ax.set_yticks(range(len(VARS))); ax.set_yticklabels([v for _, v in VARS], fontsize=8)
ax.set_xticks(range(len(cols))); ax.xaxis.tick_top(); ax.set_xticklabels([SHORTR[m] for m, _ in cols], fontsize=7.5)
for t, (m, _) in zip(ax.get_xticklabels(), cols): t.set_color(COL(m))
ax.set_xticks(np.arange(-0.5, len(cols)), minor=True); ax.set_yticks(np.arange(-0.5, len(VARS)), minor=True)
ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="both", length=0); ax.spines[:].set_visible(False)
ax.axvline(3.5, color=TXT, lw=1.2)
fig.text(0.19 + 0.81 * 0.25, 0.965, "Left ICA end", ha="center", fontsize=8.5, fontweight="bold")
fig.text(0.19 + 0.81 * 0.75, 0.965, "Right MCA split", ha="center", fontsize=8.5, fontweight="bold")
fig.savefig(RF / "fig11_site_ranks.png", facecolor="white"); plt.close(fig)

fig, ax = plt.subplots(figsize=(8.4 * CM, 6.0 * CM)); fig.subplots_adjust(left=0.13, right=0.99, top=0.80, bottom=0.17)
for j, (k, (lab, c)) in enumerate(INL.items()):
    v = np.array([res[m]["inflow_share"][k] * 100 for m in MODELS])
    bars = ax.bar(x + (j - 1) * bw, v, bw, color=c, label=lab)
    for i, m in enumerate(MODELS):
        if res[m].get("feeding_inlet") == k:
            bars[i].set_edgecolor("black"); bars[i].set_linewidth(1.2)
            ax.annotate(f"{100 * res[m]['inlet_flow_through_neck'][k]:.0f}%", (x[i] + (j - 1) * bw, v[i]), xytext=(0, 2), textcoords="offset points",
                        ha="center", va="bottom", fontsize=6.5, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"], fontsize=7)
for t, m in zip(ax.get_xticklabels(), MODELS): t.set_color(COL(m))
ax.set_ylabel("share of total inflow (%)", fontsize=7.5); ax.set_ylim(0, 62); ax.tick_params(labelsize=7, length=2)
ax.spines[["top", "right"]].set_visible(False)
h, l = ax.get_legend_handles_labels(); h.append(plt.Rectangle((0, 0), 1, 1, fc="white", ec="black", lw=1.2)); l.append("feeds the neck")
fig.legend(h, l, loc="upper center", ncol=4, fontsize=6.5, frameon=False, bbox_to_anchor=(0.55, 0.99), handlelength=1.0, columnspacing=0.8)
fig.savefig(RF / "fig12_neck_inflow.png", facecolor="white"); plt.close(fig)
print("wrote report figures", RF)
