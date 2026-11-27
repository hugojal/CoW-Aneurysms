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


VARS = [("angle_deg", "Bifurcation angle"), ("wss_mean_pa", "WSS (mean)"), ("wss_relative", "WSS / parent artery"),
        ("v_imp_m_s", "Speed at the apex")]   # basics only (27/11/2026: gradient, diameter and velocity ratios dropped)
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
fig, ax = plt.subplots(figsize=(17.4 * CM, 3.6 * CM)); fig.subplots_adjust(left=0.19, right=0.99, top=0.72, bottom=0.04)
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
fig.text(0.19 + 0.81 * 0.25, 0.95, "Left ICA end", ha="center", fontsize=8.5, fontweight="bold")
fig.text(0.19 + 0.81 * 0.75, 0.95, "Right MCA split", ha="center", fontsize=8.5, fontweight="bold")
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

# ---- slide designs v2 (27/11/2026): one full-width figure per slide, a different layout for each message
plt.rcParams.update({"font.family": "Garamond", "font.size": 11})
RANKC = {1: "#176C73", 2: "#4E9A9E", 3: "#8CC0C1", 4: "#C4DFDF", 5: "#EEF5F5"}
SV = [("angle_deg", "Angle"), ("wss_mean_pa", "WSS"), ("wss_relative", "Rel. WSS"), ("v_imp_m_s", "Speed")]
W_PT, H_PT = 837, 306


def chips(ax, m, b, fs=10.5):
    """row of rank chips for one model at one site"""
    ax.set_xlim(0, len(SV)); ax.set_ylim(0, 1.6); ax.set_axis_off()
    for i, (k, lab) in enumerate(SV):
        r = int(R[m][k]["ranks"][b])
        ax.add_patch(plt.Rectangle((i + 0.06, 0.55), 0.88, 0.95, color=RANKC[r], lw=0))
        ax.text(i + 0.5, 1.02, str(r), ha="center", va="center", fontsize=fs + 3, fontweight="bold", color="white" if r <= 2 else TXT)
        ax.text(i + 0.5, 0.22, lab, ha="center", va="center", fontsize=fs - 1.5, color=GREY)


# slide 10: spotlight row
fig = plt.figure(figsize=(W_PT * PT, H_PT * PT))
gs = fig.add_gridspec(2, 5, height_ratios=[4.3, 1], width_ratios=[1, 1, 1, 1, 0.05], wspace=0.08, hspace=0.04, left=0.005, right=0.955, top=0.92, bottom=0.02)
for c, m in enumerate(["H1", "H2", "D2_R", "D2_A"]):
    ax = fig.add_subplot(gs[0, c]); ax.imshow(imread(FL / "site_wss" / f"wss3d_d2_{m}.png")); ax.set_axis_off()
    ax.set_title(LAB[m], fontsize=13, color=COL(m), pad=3)
    chips(fig.add_subplot(gs[1, c]), m, M)
cax = fig.add_subplot(gs[0, 4]); cb = fig.colorbar(plt.cm.ScalarMappable(cmap=YLORRD, norm=plt.Normalize(0, 16)), cax=cax)
cb.set_ticks([0, 8, 16]); cb.ax.tick_params(labelsize=9.5, length=2); cb.outline.set_visible(False); cb.set_label("WSS (Pa)", fontsize=10)
fig.text(0.958, 0.05, "rank" + "\n" + "1-5", ha="left", va="bottom", fontsize=9, color=GREY)
fig.savefig(OUT / "slide10_spotlight.png", facecolor="white"); plt.close(fig)

# slide 11: hero view + rank ladder
fig = plt.figure(figsize=(W_PT * PT, H_PT * PT))
gs = fig.add_gridspec(2, 4, width_ratios=[1.35, 0.45, 0.04, 1.7], height_ratios=[1, 1], wspace=0.05, hspace=0.1, left=0.0, right=0.985, top=0.93, bottom=0.12)
ax = fig.add_subplot(gs[:, 0]); ax.imshow(imread(FL / "site_wss" / "wss3d_d1_D1_A.png")); ax.set_axis_off(); ax.set_title("D1 with aneurysm", fontsize=13, color=BURG, pad=3)
for r, m in enumerate(["H1", "H2"]):
    a2 = fig.add_subplot(gs[r, 1]); a2.imshow(imread(FL / "site_wss" / f"wss3d_d1_{m}.png")); a2.set_axis_off(); a2.set_title(LAB[m], fontsize=10, color=TEAL, pad=1)
cax = fig.add_subplot(gs[:, 2]); cb = fig.colorbar(plt.cm.ScalarMappable(cmap=YLORRD, norm=plt.Normalize(0, 16)), cax=cax)
cb.set_ticks([0, 8, 16]); cb.ax.tick_params(labelsize=9, length=2); cb.outline.set_visible(False); cb.set_label("WSS (Pa)", fontsize=9.5)
ax = fig.add_subplot(gs[:, 3]); fig.subplots_adjust(wspace=0.05)
pos = ax.get_position(); ax.set_position([pos.x0 + 0.07, pos.y0 + 0.02, pos.width - 0.07, pos.height - 0.02])
ax.axhspan(3.5, 5.5, color="#F3E7EA", zorder=0); ax.text(3.45, 5.3, "low in its model", ha="right", va="center", fontsize=9.5, color=BURG, style="italic")
mk = {"H1": ("o", TEAL), "H2": ("s", TEAL), "D1_R": ("D", "#B86572"), "D1_A": ("o", BURG)}
off = {"H1": -0.24, "H2": -0.08, "D1_R": 0.08, "D1_A": 0.24}
for m, (sym, c) in mk.items():
    ys = [R[m][k]["ranks"][L] for k, _ in SV]
    ax.scatter(np.arange(len(SV)) + off[m], ys, marker=sym, s=95 if m == "D1_A" else 60, color=c, zorder=3,
               edgecolor="white", lw=1, label=LAB[m])
ax.set_ylim(5.5, 0.5); ax.set_yticks([1, 2, 3, 4, 5]); ax.set_yticklabels(["1 highest", "2", "3", "4", "5 lowest"], fontsize=10)
ax.set_xticks(range(len(SV))); ax.set_xticklabels([l for _, l in SV], fontsize=11); ax.set_xlim(-0.5, len(SV) - 0.5)
ax.spines[["top", "right"]].set_visible(False); ax.spines[["left", "bottom"]].set_color("#9AA3A9"); ax.tick_params(length=0)
ax.grid(axis="y", color="#E4E7E8", lw=0.8); ax.set_axisbelow(True)
ax.set_title("Rank of the left ICA end within each model", fontsize=11.5, color=TXT, pad=4, loc="left")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=4, fontsize=9.5, frameon=False, handletextpad=0.2, columnspacing=0.9)
fig.savefig(OUT / "slide11_ladder.png", facecolor="white"); plt.close(fig)

# slide 12: before/after pairs + slope charts
fig = plt.figure(figsize=(W_PT * PT, H_PT * PT))
gs = fig.add_gridspec(2, 4, height_ratios=[1.75, 1], wspace=0.06, hspace=0.18, left=0.01, right=0.99, top=0.92, bottom=0.08)
for g, (pat, site, b) in enumerate((("D1", "d1", L), ("D2", "d2", M))):
    for j, m in enumerate([pat + "_A", pat + "_R"]):
        ax = fig.add_subplot(gs[0, 2 * g + j]); ax.imshow(imread(FL / "site_wss" / f"wss3d_{site}_{m}.png")); ax.set_axis_off()
        ax.set_title(LAB[m], fontsize=12, color=BURG, pad=2)
    x0 = 0.01 + (2 * g + 1) * 0.98 / 4
    fig.text(x0, 0.64, "\u2192", ha="center", va="center", fontsize=26, color=TXT)
    ax = fig.add_subplot(gs[1, 2 * g:2 * g + 2])
    for i, (k, lab) in enumerate(SV):
        ra, rr = R[pat + "_A"][k]["ranks"][b], R[pat + "_R"][k]["ranks"][b]
        same = ra == rr; c = TEAL if same else "#B86572"
        ax.plot([i - 0.22, i + 0.22], [ra, rr], color=c, lw=2.2, solid_capstyle="round")
        ax.scatter([i - 0.22], [ra], s=40, color=BURG, zorder=3); ax.scatter([i + 0.22], [rr], s=40, color="white", edgecolor=BURG, lw=1.5, zorder=3)
    ax.set_ylim(5.5, 0.5); ax.set_yticks([1, 3, 5]); ax.set_yticklabels(["1", "3", "5"], fontsize=9.5)
    ax.set_xticks(range(len(SV))); ax.set_xticklabels([l for _, l in SV], fontsize=10.5); ax.set_xlim(-0.6, len(SV) - 0.4)
    ax.spines[["top", "right"]].set_visible(False); ax.spines[["left", "bottom"]].set_color("#9AA3A9"); ax.tick_params(length=0)
    ax.grid(axis="y", color="#E4E7E8", lw=0.8); ax.set_axisbelow(True)
fig.text(0.5, 0.005, "\u25CF with aneurysm   \u25CB removed   \u2014 rank of the site in its model (teal = unchanged)", ha="center", fontsize=9.5, color=GREY)
cax = fig.add_axes([0.493, 0.50, 0.012, 0.36]); cb = fig.colorbar(plt.cm.ScalarMappable(cmap=YLORRD, norm=plt.Normalize(0, 16)), cax=cax)
cb.set_ticks([0, 8, 16]); cb.ax.tick_params(labelsize=8.5, length=2); cb.outline.set_visible(False); cb.ax.set_title("WSS (Pa)", fontsize=8.5, pad=3)
fig.savefig(OUT / "slide12_pairs.png", facecolor="white"); plt.close(fig)
print("wrote slide designs v2")
