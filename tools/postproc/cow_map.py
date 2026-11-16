"""Standard 2D map of the Circle of Willis: every model drawn on the same template, wall unrolled per vessel segment.

Like the bull's-eye plot of the left ventricle: each named vessel segment (ICA, M1, M2, A1/A2, AComm, PCom, BA, P) gets
a fixed place on a schematic CoW; its wall is unrolled into a strip (along the vessel x around the vessel) and
coloured by a wall field. Different anatomies become directly comparable, and two models can be subtracted.

Usage (project venv): python tools/postproc/cow_map.py <outdir> [--date 20261114]
Writes to <outdir>:
  cow_map_<MODEL>.npz                        per-segment grids (WSS, normalised WSS, pressure), cached
  fig_cow_map_wss_<date>.png                 WSS maps, five models
  fig_cow_map_wssnorm_<date>.png             WSS / the model's mean wall WSS (removes the overall flow level)
  fig_cow_map_pressure_<date>.png            wall pressure maps
  fig_cow_map_diff_<date>.png                normalised WSS: D1_R and D2_R minus H1 and H2, D1_A - D1_R, D2_A - D2_R
  fig_cow_paths_<date>.png                   WSS along fixed routes (ICA -> M1 -> M2, BA -> P1/P2)
  fig_bifurcation_scatter_<date>.png         angle vs WSS / parent at the five main bifurcations, all models

Method
1. centrelines: voxel skeleton (0.3 mm) of the model's CFD surface (ring frame, mm)
2. segments: shortest skeleton paths between fixed landmarks: inlet ends (inside the straight extensions), the
   bifurcation points of bifurcation_angles.py (ICA termini, MCA bifurcations, basilar tip) and the outlet ends.
   ICA = inlet -> ICA terminus; M1 = terminus -> MCA bifurcation; M2 = MCA bifurcation -> each MCA outlet (two first);
   A = terminus -> nearest ACA outlet without crossing the midline (x beyond 1.5 mm on the other side); P = basilar tip -> PCA outlet; AComm = terminus L -> terminus R;
   PCom = terminus -> PCA outlet of the same side. Segments are taken in that order and each keeps only the skeleton
   nodes not used by an earlier one (largest connected piece, at least 2 mm), so shared parts are counted once.
3. wall faces go to the nearest segment point (dropped if farther than 2.5 x the local radius + 1 mm: side branches
   and the extensions beyond the outlet ends). Position along = arc length / segment length (0 = proximal end);
   angle around: 0 = the side facing the ring centre (inner wall), +-180 = outer wall, sign from the tangent.
4. grid 40 (along) x 18 (around) bins, mean of the faces in each bin (the meshes are near-uniform); empty bins
   filled from their neighbours.
The template is a top view, anterior up, model +x (labelled left) on the right; strip width follows the segment's
mean diameter. L/R labels are by position (unverified, as everywhere in the project).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, networkx as nx, trimesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, generic_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools/healthy-surface")); sys.path.insert(0, str(REPO / "tools/surface-remesh"))
from fill_dents import skeleton_mesh  # noqa: E402

DT, HT = "preliminary-round4_20261101", "preliminary-round4_mca-split_20261116"
H1T = "preliminary-round4_tube-rebuild_mca-split_20261116"
MODELS = {
    "D1_A": dict(stl="models/D1_A/1_surface/D1_A_surface-remesh_20261020.stl", op="models/D1_A/1_surface/D1_A_openings_20261020.json",
                 bif="models/D1_A/4_results/D1_A_results_bifurcation-angles_20261101.json", tag=DT, roi="results/comparison/roi_metrics_" + DT + ".json"),
    "D1_R": dict(stl="models/D1_R/1_surface/D1_R_surface-remesh_script-fill_20261020.stl", op="models/D1_A/1_surface/D1_A_openings_20261020.json",
                 bif="models/D1_R/4_results/D1_R_results_bifurcation-angles_20261101.json", tag=DT, roi="results/comparison/roi_metrics_" + DT + ".json"),
    "D2_A": dict(stl="models/D2_A/1_surface/D2_A_surface-remesh_aca2-open_20261101.stl", op="models/D2_A/1_surface/D2_A_openings_aca2-open_20261101.json",
                 bif="models/D2_A/4_results/D2_A_results_bifurcation-angles_20261101.json", tag=DT, roi="results/comparison/roi_metrics_" + DT + ".json"),
    "D2_R": dict(stl="models/D2_R/1_surface/D2_R_surface-remesh_script-fill_aca2-open_20261101.stl", op="models/D2_R/1_surface/D2_R_openings_aca2-open_20261101.json",
                 bif="models/D2_R/4_results/D2_R_results_bifurcation-angles_20261101.json", tag=DT, roi="results/comparison/roi_metrics_" + DT + ".json"),
    "H1": dict(stl="models/H1/1_surface/H1_surface-remesh_tube-rebuild_mca-split_20261116.stl", op="models/H1/1_surface/H1_openings_tube-rebuild_mca-split_20261116.json",
               bif="models/H1/4_results/H1_results_bifurcation-angles_tube-rebuild_mca-split_20261116.json", tag=H1T, roi="results/comparison/roi_metrics_H1_" + H1T + ".json"),
    "H2": dict(stl="models/H2/1_surface/H2_surface-remesh_mca-split_20261116.stl", op="models/H2/1_surface/H2_openings_mca-split_20261116.json",
               bif="models/H2/4_results/H2_results_bifurcation-angles_mca-split_20261116.json", tag=HT, roi="results/comparison/roi_metrics_H2_" + HT + ".json"),
}
SITE = {"D1": ("models/D1_A/1_surface/D1_A_openings_20261020.json", "ICA terminus L"),
        "D2": ("models/D2_A/1_surface/D2_A_openings_aca2-open_20261101.json", "MCA bifurcation R")}
NS, NT = 40, 18

# template (top view, anterior up, +x right); TL / TR = ICA termini, BT = basilar tip, ML / MR = MCA bifurcations
TL, TR, BT = np.array([3.0, 1.0]), np.array([-3.0, 1.0]), np.array([0.0, -3.0])
ML, MR = np.array([6.0, 1.6]), np.array([-6.0, 1.6])
TEMPLATE = {
    "ICA_L": (np.array([5.2, -2.6]), TL), "ICA_R": (np.array([-5.2, -2.6]), TR), "BA": (np.array([0.0, -6.8]), BT),
    "M1_L": (TL, ML), "M1_R": (TR, MR),
    "M2_L_1": (ML, np.array([8.7, 3.2])), "M2_L_2": (ML, np.array([8.7, 0.0])),
    "M2_R_1": (MR, np.array([-8.7, 3.2])), "M2_R_2": (MR, np.array([-8.7, 0.0])),
    "A_L": (TL, np.array([0.9, 6.0])), "A_R": (TR, np.array([-0.9, 6.0])),
    "AComm": (np.array([1.75, 3.6]), np.array([-1.75, 3.6])),
    "P_L": (BT, np.array([4.8, -5.0])), "P_R": (BT, np.array([-4.8, -5.0])),
    "PCom_L": (TL + [0.0, -0.4], np.array([2.6, -4.15])), "PCom_R": (TR + [0.0, -0.4], np.array([-2.6, -4.15])),
}
NICE = {"D1_A": "D1_A (aneurysm)", "D1_R": "D1_R (aneurysm removed)", "D2_A": "D2_A (aneurysm)",
        "D2_R": "D2_R (aneurysm removed)", "H1": "H1 (healthy)", "H2": "H2 (healthy)"}


def jload(p):
    return json.loads((REPO / p).read_text())


def ext_point(o, frac):
    """A point inside an opening's straight extension (frac of the extension length in from the cap)."""
    return np.array(o["centre_mm"]) - frac * o.get("straight_extension_mm", 5.0) * np.array(o["outward_normal"])


def segments(model):
    cfg = MODELS[model]
    M = trimesh.load(REPO / cfg["stl"], force="mesh")
    pts, rad, G = skeleton_mesh(M, 0.3)
    G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    nodes = np.array(list(G)); tree = cKDTree(pts[nodes])
    near = lambda p: int(nodes[tree.query(p)[1]])
    ops = {o["name"]: o for o in jload(cfg["op"])["openings"]}
    B = {k: v for k, v in jload(cfg["bif"])["bifurcations"].items()}
    hub = {k: near(np.array(v["point_mm"])) for k, v in B.items()}
    inl = {k: near(ext_point(o, 0.4)) for k, o in ops.items() if o["type"] == "inlet"}
    out = {k: near(ext_point(o, 0.8)) for k, o in ops.items() if o["type"] == "outlet"}
    sp = lambda a, b: nx.shortest_path(G, a, b, weight="w")
    plen = lambda p: float(np.linalg.norm(np.diff(pts[p], axis=0), axis=1).sum())
    want = []   # (name, path)
    for X in "LR":
        want.append((f"ICA_{X}", sp(inl[f"inlet_ICA_{X}"], hub[f"ICA terminus {X}"])))
    want.append(("BA", sp(inl["inlet_BA"], hub["Basilar tip"])))
    for X in "LR":
        mca = sorted(k for k in out if k.startswith(f"outlet_MCA_{X}"))
        if f"MCA bifurcation {X}" in B:
            want.append((f"M1_{X}", sp(hub[f"ICA terminus {X}"], hub[f"MCA bifurcation {X}"])))
            # the two daughters named in the bifurcation JSON first
            dl = [d for d in B[f"MCA bifurcation {X}"]["directions"] if d != "parent_back"]
            order = [f"outlet_{d.split('to ')[-1]}" for d in dl if "to " in d] + mca
            seen = []
            for k in order:
                if k in out and k not in seen: seen.append(k)
            for i, k in enumerate(seen[:2]):
                want.append((f"M2_{X}_{i + 1}", sp(hub[f"MCA bifurcation {X}"], out[k])))
        elif mca:
            want.append((f"M1_{X}", sp(hub[f"ICA terminus {X}"], out[mca[0]])))
    aca = [k for k in out if k.startswith("outlet_ACA")]
    for X in "LR":
        if aca:
            # stay on this side of the midline (1.5 mm margin; midline = x midway between the ICA ends), so the AComm is not taken into an A segment
            sgn = 1.0 if X == "L" else -1.0
            xm = 0.5 * (pts[hub["ICA terminus L"]][0] + pts[hub["ICA terminus R"]][0])   # midline = midway between the ICA ends
            H = G.subgraph([n for n in G if sgn * (pts[n][0] - xm) > -1.5])
            ps = []
            for k in aca:
                try: ps.append(nx.shortest_path(H, hub[f"ICA terminus {X}"], out[k], weight="w"))
                except (nx.NetworkXNoPath, nx.NodeNotFound): pass
            if not ps: ps = [sp(hub[f"ICA terminus {X}"], out[k]) for k in aca]
            want.append((f"A_{X}", min(ps, key=plen)))
    for X in "LR":
        pca = sorted(k for k in out if k.startswith(f"outlet_PCA_{X}"))
        if pca: want.append((f"P_{X}", sp(hub["Basilar tip"], out[pca[0]])))
    want.append(("AComm", sp(hub["ICA terminus L"], hub["ICA terminus R"])))
    for X in "LR":
        pca = sorted(k for k in out if k.startswith(f"outlet_PCA_{X}"))
        if pca: want.append((f"PCom_{X}", sp(hub[f"ICA terminus {X}"], out[pca[0]])))
    used, segs = set(), {}
    for name, p in want:
        keep = [n for n in p if n not in used]
        if not keep: continue
        # largest contiguous run along the path
        runs, cur = [], [keep[0]]
        idx = {n: i for i, n in enumerate(p)}
        for a, b in zip(keep[:-1], keep[1:]):
            if idx[b] == idx[a] + 1: cur.append(b)
            else: runs.append(cur); cur = [b]
        runs.append(cur); run = max(runs, key=len)
        if plen(run) < (0.3 if name == "AComm" else 2.0): continue   # a short AComm (A1s almost meeting) is kept
        if name.startswith("PCom") and plen(p) > 75: continue          # no PCom: the path went round the ring
        segs[name] = run; used.update(run)
    if "AComm" not in segs:   # the A1s meet: the two A paths use the whole link; show its middle (3 nodes) so the AComm is drawn
        pa = dict(want).get("AComm")
        if pa is not None and len(pa) >= 3:
            c = len(pa) // 2; segs["AComm"] = pa[c - 1:c + 2]
    return pts, rad, segs


def unroll(model):
    cfg = MODELS[model]
    pts, rad, segs = segments(model)
    d = np.load(REPO / f"models/{model}/4_results/{model}_results_wall-fields_{cfg['tag']}.npz")
    V = d["vertices"] * 1000.0; F = d["faces"]
    cnt = (F >= 0).sum(1); Fc = np.where(F >= 0, F, 0)
    C = (V[Fc] * (F >= 0)[..., None]).sum(1) / cnt[:, None]
    wss, pr = d["wss"], d["pressure"]
    mean_wss = float(wss.mean())
    P, S, T, R, SEG = [], [], [], [], []
    seg_info = {}
    for k, (name, run) in enumerate(segs.items()):
        X = gaussian_filter1d(pts[run], 2.0, axis=0, mode="nearest")
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
        tg = np.gradient(X, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-12
        P.append(X); S.append(s / max(s[-1], 1e-6)); T.append(tg); R.append(rad[run]); SEG.append(np.full(len(run), k))
        seg_info[name] = dict(length_mm=round(float(s[-1]), 1), mean_d_mm=round(float(2 * np.median(rad[run])), 2))
    P, S, T, R, SEG = map(np.concatenate, (P, S, T, R, SEG))
    names = list(segs)
    dist, j = cKDTree(P).query(C)
    ok = dist < 2.5 * np.maximum(R[j], 0.5) + 1.0
    v = C - P[j]; t = T[j]
    v -= (v * t).sum(1)[:, None] * t
    ref = -P[j]; ref -= (ref * t).sum(1)[:, None] * t
    bad = np.linalg.norm(ref, axis=1) < 1e-6; ref[bad] = [0, 0, 1]
    ref /= np.linalg.norm(ref, axis=1)[:, None]
    th = np.arctan2((v * np.cross(t, ref)).sum(1), (v * ref).sum(1))
    grids = {}
    for k, name in enumerate(names):
        m = ok & (SEG[j] == k)
        si = np.clip((S[j][m] * NS).astype(int), 0, NS - 1); ti = np.clip(((th[m] + np.pi) / (2 * np.pi) * NT).astype(int), 0, NT - 1)
        g = {}
        for key, val in (("wss", wss[m]), ("wssnorm", wss[m] / mean_wss), ("pressure", pr[m])):
            sm = np.zeros((NS, NT)); n = np.zeros((NS, NT))
            np.add.at(sm, (si, ti), val); np.add.at(n, (si, ti), 1)
            G_ = np.where(n > 0, sm / np.maximum(n, 1), np.nan)
            for _ in range(3):   # fill holes from neighbours
                if not np.isnan(G_).any(): break
                f = generic_filter(G_, np.nanmean, size=3, mode="wrap")
                G_ = np.where(np.isnan(G_), f, G_)
            g[key] = G_
        grids[name] = g
    # aneurysm site position on the map
    site = None
    pat = model[:2]
    if pat in SITE:
        c = np.array(jload(SITE[pat][0])["aneurysm_centre_mm"])
        _, jj = cKDTree(P).query(c)
        site = dict(seg=names[SEG[jj]], s=float(S[jj]))
    return dict(grids=grids, info=seg_info, mean_wss=mean_wss, site=site, frac_mapped=float(ok.mean()),
                profiles={n: dict(X=P[SEG == k], s_mm=None) for k, n in enumerate(names)})


def strip_xy(name, width):
    a, b = TEMPLATE[name]; u = b - a; L = np.linalg.norm(u); u = u / L; n = np.array([-u[1], u[0]])
    s = np.linspace(0, 1, NS + 1); t = np.linspace(-1, 1, NT + 1)
    X = a[0] + s[:, None] * L * u[0] + t[None, :] * width * n[0]
    Y = a[1] + s[:, None] * L * u[1] + t[None, :] * width * n[1]
    return X, Y


def draw(ax, data, key, norm, cmap, title, site=None):
    for name, g in data["grids"].items():
        if name not in TEMPLATE: continue
        w = 0.17 * data["info"][name]["mean_d_mm"] if "info" in data else 0.4
        X, Y = strip_xy(name, max(min(w, 0.6), 0.22))
        ax.pcolormesh(X, Y, g[key], cmap=cmap, norm=norm, shading="flat", rasterized=True)
        a, b = TEMPLATE[name]
        ax.plot(*np.c_[a, b], color="k", lw=0.25, alpha=0.4)
    for name, (a, b) in TEMPLATE.items():
        if name not in data["grids"]:
            ax.plot(*np.c_[a, b], color="0.75", lw=1.2, ls=":")
    if site and site["seg"] in TEMPLATE:
        a, b = TEMPLATE[site["seg"]]; p = a + site["s"] * (b - a)
        ax.plot(*p, marker="o", ms=16, mfc="none", mec="red", mew=2.2)
    ax.set_title(title, fontsize=10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-9.6, 9.6); ax.set_ylim(-7.4, 6.6)


def legend_panel(ax):
    for name, (a, b) in TEMPLATE.items():
        ax.plot(*np.c_[a, b], color="0.3", lw=6, solid_capstyle="butt", alpha=0.35)
        m = (a + b) / 2; ax.text(*m, name.replace("_", " "), fontsize=7, ha="center", va="center")
    ax.annotate("", xy=(-8.6, -6.2), xytext=(-8.6, -7.2), arrowprops=dict(arrowstyle="->"))
    ax.text(-8.4, -6.7, "anterior", fontsize=7)
    ax.text(0, -7.35, "strip: along the vessel (proximal to distal) x around it\n(centre line of the strip = wall facing the ring centre)",
            fontsize=6.5, ha="center", va="top")
    ax.set_title("Template (top view; labelled left on the right)", fontsize=10); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-9.6, 9.6); ax.set_ylim(-7.4, 6.6)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("outdir"); ap.add_argument("--date", default="20261114")
    ap.add_argument("--recompute", action="store_true")
    a = ap.parse_args(); out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    D = {}
    for m in MODELS:
        cache = out / f"cow_map_{m}.npz"
        if cache.exists() and not a.recompute:
            D[m] = np.load(cache, allow_pickle=True)["d"].item(); continue
        D[m] = unroll(m); D[m].pop("profiles")
        np.savez_compressed(cache, d=np.array(D[m], dtype=object))
        print(m, "segments", list(D[m]["grids"]), f"mapped {100 * D[m]['frac_mapped']:.0f} % of wall faces", "site", D[m]["site"])
    order = ["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"]

    def panel_fig(key, norm, cmap, label, fname, title):
        fig, axs = plt.subplots(2, 4, figsize=(20, 8.0))
        legend_panel(axs[0, 0]); axs[1, 3].axis("off")
        for ax, m in zip([axs[0, 1], axs[0, 2], axs[0, 3], axs[1, 0], axs[1, 1], axs[1, 2]], ["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"]):
            draw(ax, D[m], key, norm, cmap, NICE[m], D[m]["site"])
        sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
        fig.colorbar(sm, ax=axs, shrink=0.55, label=label, pad=0.01)
        fig.suptitle(title, fontsize=12)
        fig.savefig(out / fname, dpi=170, bbox_inches="tight"); plt.close(fig)

    panel_fig("wss", plt.Normalize(0, 15), "viridis", "Wall shear stress (Pa)", f"fig_cow_map_wss_{a.date}.png",
              "Wall shear stress on a standard map of the Circle of Willis (red circle = where the aneurysm is / was)")
    panel_fig("wssnorm", TwoSlopeNorm(1.0, 0.0, 3.0), "RdBu_r", "WSS / the model's mean wall WSS", f"fig_cow_map_wssnorm_{a.date}.png",
              "Wall shear stress relative to each model's mean (red = above the model's average)")
    pmin = min(np.nanmin(g["pressure"]) for m in order for g in D[m]["grids"].values())
    pmax = max(np.nanmax(g["pressure"]) for m in order for g in D[m]["grids"].values())
    panel_fig("pressure", plt.Normalize(pmin, pmax), "magma", "Wall static pressure (Pa)", f"fig_cow_map_pressure_{a.date}.png",
              "Wall pressure on the standard map (outlets at 0 Pa)")

    # differences of normalised WSS
    pairs = [("D1_R", "H1"), ("D2_R", "H1"), ("D1_R", "H2"), ("D2_R", "H2"), ("D1_A", "D1_R"), ("D2_A", "D2_R")]
    fig, axs = plt.subplots(2, 3, figsize=(16, 8.6))
    norm = TwoSlopeNorm(0.0, -1.5, 1.5)
    for ax, (p, q) in zip(axs.ravel(), pairs):
        dd = dict(grids={}, info=D[p]["info"])
        for name in D[p]["grids"]:
            if name in D[q]["grids"]:
                dd["grids"][name] = {"d": D[p]["grids"][name]["wssnorm"] - D[q]["grids"][name]["wssnorm"]}
        draw(ax, dd, "d", norm, "RdBu_r", f"{p} minus {q}", D[p]["site"] or D[q]["site"])
    fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="RdBu_r"), ax=axs, shrink=0.6, pad=0.01,
                 label="difference of WSS / model mean")
    fig.suptitle("Where a model is more (red) or less (blue) loaded than another, relative to each model's mean WSS\n"
                 "top: patients without the aneurysm vs healthy H1 and H2; bottom right: effect of the aneurysm (A minus R)", fontsize=11)
    fig.savefig(out / f"fig_cow_map_diff_{a.date}.png", dpi=170, bbox_inches="tight"); plt.close(fig)

    # profiles along routes (circumferential mean of WSS vs position)
    routes = {"left ICA -> M1 -> M2": ["ICA_L", "M1_L", "M2_L_1"], "right ICA -> M1 -> M2": ["ICA_R", "M1_R", "M2_R_1"],
              "BA -> left P1/P2": ["BA", "P_L"], "BA -> right P1/P2": ["BA", "P_R"]}
    COL = {"D1_A": "#c44e52", "D1_R": "#e8a0a2", "D2_A": "#4c72b0", "D2_R": "#a1b9e0", "H1": "#8e5ea8", "H2": "#2a8a3a"}
    fig, axs = plt.subplots(1, 4, figsize=(15, 3.6), sharey=True)
    for ax, (title, segs_) in zip(axs, routes.items()):
        for m in order:
            x0 = 0.0
            for sname in segs_:
                g = D[m]["grids"].get(sname)
                if g is None: x0 += 1; continue
                L = D[m]["info"][sname]["length_mm"]
                x = x0 + (np.arange(NS) + 0.5) / NS * L
                ax.plot(x, np.nanmean(g["wss"], axis=1), color=COL[m], lw=1.6 if m.endswith("R") or m[0] == "H" else 1.0,
                        ls="-" if not m.endswith("A") else "--", label=m if sname == segs_[0] else None)
                if D[m]["site"] and D[m]["site"]["seg"] == sname:
                    ax.axvline(x0 + D[m]["site"]["s"] * L, color=COL[m], lw=0.8, ls=":")
                x0 += L
                if m == "H2": ax.axvline(x0, color="0.85", lw=0.6)
        ax.set_title(title, fontsize=9); ax.set_xlabel("distance along the route (mm)")
    axs[0].set_ylabel("WSS, mean around the vessel (Pa)"); axs[0].legend(fontsize=7)
    fig.suptitle("Wall shear stress along fixed routes (dashed = with aneurysm; dotted vertical = aneurysm site; grey = segment ends in H2)", fontsize=9)
    fig.tight_layout(); fig.savefig(out / f"fig_cow_paths_{a.date}.png", dpi=170); plt.close(fig)

    # scatter angle vs relative WSS
    fig, ax = plt.subplots(figsize=(6.2, 4.4))
    MK = {"ICA terminus": "o", "MCA bifurcation": "s", "Basilar tip": "^"}
    for m in ["D1_R", "D2_R", "D1_A", "D2_A", "H1", "H2"]:
        R = jload(MODELS[m]["roi"])[m]["bifurcations"]
        for n, b in R.items():
            if "roi" not in b or b.get("relative_wss") is None: continue
            kind = next(k for k in MK if n.startswith(k))
            is_site = m[:2] in SITE and SITE[m[:2]][1] == n
            ax.scatter(b["bifurcation_angle_deg"], b["relative_wss"], marker=MK[kind], s=130 if is_site else 45,
                       facecolor=COL[m] if not m.endswith("A") else "none", edgecolor=COL[m], lw=1.4, zorder=3)
            if is_site: ax.annotate(f"{m} site", (b["bifurcation_angle_deg"], b["relative_wss"]), fontsize=7,
                                    xytext=(6, 6), textcoords="offset points")
    for m in ["D1_R", "D2_R", "H1", "H2"]: ax.scatter([], [], color=COL[m], label=m)
    ax.scatter([], [], facecolor="none", edgecolor="k", label="A models (hollow)")
    for k, v in MK.items(): ax.scatter([], [], marker=v, color="0.5", label=k)
    ax.axhline(1, color="0.6", lw=0.7, ls="--")
    ax.set_xlabel("Angle between the daughters (deg)"); ax.set_ylabel("WSS on the apex region / parent artery")
    ax.legend(fontsize=7, ncol=2); ax.set_title("Bifurcation shape vs load (big markers = aneurysm sites)", fontsize=9)
    fig.tight_layout(); fig.savefig(out / f"fig_bifurcation_scatter_{a.date}.png", dpi=200); plt.close(fig)
    json.dump({m: dict(info=D[m]["info"], mean_wss=D[m]["mean_wss"], site=D[m]["site"], frac_mapped=D[m]["frac_mapped"]) for m in order},
              open(out / f"cow_map_summary_{a.date}.json", "w"), indent=1)
    print("written to", out)


if __name__ == "__main__":
    main()
