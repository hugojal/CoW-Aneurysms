"""LaTeX tables of the manuscript from the master table and the station metrics.

Usage (project venv): python tools/postproc/make_tables.py <velocity_dir> <outdir>
Writes tab_sites.tex (main text: aneurysm sites and healthy equivalents), tab_master.tex (supplement, every bifurcation
of every model), tab_segments.tex (supplement, mean velocity, diameter, Reynolds number per vessel segment),
tab_angle_reach.tex (angle against measuring distance).
"""
import json, sys
from pathlib import Path
import numpy as np

vd, out = Path(sys.argv[1]), Path(sys.argv[2])
M = json.loads((vd / "master_table.json").read_text())
LAB = {"ICA terminus L": "ICA end L", "ICA terminus R": "ICA end R", "MCA bifurcation L": "MCA split L",
       "MCA bifurcation R": "MCA split R", "Basilar tip": "Basilar tip"}
ORDER = ["D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"]
f = lambda v, d=1: "--" if v is None or v != v else f"{v:.{d}f}"
tex = lambda m: m.replace("_", r"\_")

# main text: the two sites and the healthy equivalents
rows = []
for b in ("ICA terminus L", "MCA bifurcation R"):
    for m in ("D1_A", "D1_R", "H1", "H2") if b.startswith("ICA") else ("D2_A", "D2_R", "H1", "H2"):
        r = [x for x in M if x["model"] == m and x["bifurcation"] == b]
        if not r: continue
        r = r[0]
        rows.append(" & ".join([tex(m) + (r"$^\star$" if m.endswith("R") and ((b.startswith("ICA") and m.startswith("D1")) or (b.startswith("MCA") and m.startswith("D2"))) else ""),
                                f(r["angle_deg"], 0), f(r["diameter_ratio"], 2), f(r["wss_mean_pa"]), f(r["wss_relative"], 2),
                                f(r["wss_grad_p99_pa_mm"], 0), f(r["p_imp_pa"], 0), f(r["pt_imp_pa"], 0), f(r["v_imp_m_s"], 2),
                                f(r.get("v_imp_over_U"), 2), f(r.get("U_ratio"), 2)]) + r" \\")
    rows.append(r"\midrule" if b.startswith("ICA") else "")
head = r"""\begin{tabular}{@{}lcccccccccc@{}}
\toprule
Model & Angle & $d_\mathrm{dau}/d_\mathrm{par}$ & WSS mean & WSS rel. & WSS grad. & $p$ static & $p$ total & $v_\mathrm{imp}$ & $v_\mathrm{imp}/U$ & $U_\mathrm{dau}/U_\mathrm{par}$ \\
 & ($^\circ$) & & (Pa) & & (Pa/mm) & (Pa) & (Pa) & (m/s) & & \\
\midrule
"""
(out / "tab_sites.tex").write_text(head + "\n".join(rows) + "\n" + r"\bottomrule" + "\n" + r"\end{tabular}" + "\n")

# supplement: every bifurcation
L = [r"\begin{longtable}{@{}llcccccccccccl@{}}", r"\caption{Every variable at every bifurcation of the six models. $\star$ = aneurysm site (R models). WSS rel. = apex WSS / parent-artery WSS; Re, $U$ and the sectional quantities refer to the last 40\,\% of the parent artery; the flow check is passed (yes) when the daughter flows add up to the parent flow within 10\,\%.}\label{tab:master}\\",
     r"\toprule", r"Model & Bifurcation & Angle & $d_\mathrm{dau}/d_\mathrm{par}$ & Asym. & WSS & p99 & Rel. & Grad. & $p_\mathrm{s}$ & $p_\mathrm{t}$ & $v_\mathrm{imp}$ & Re & Flow check \\",
     r" & & ($^\circ$) & & & (Pa) & (Pa) & & (Pa/mm) & (Pa) & (Pa) & (m/s) & & \\", r"\midrule", r"\endfirsthead",
     r"\toprule", r"Model & Bifurcation & Angle & $d_\mathrm{dau}/d_\mathrm{par}$ & Asym. & WSS & p99 & Rel. & Grad. & $p_\mathrm{s}$ & $p_\mathrm{t}$ & $v_\mathrm{imp}$ & Re & Flow check \\", r"\midrule", r"\endhead"]
for m in ORDER:
    for b in LAB:
        r = [x for x in M if x["model"] == m and x["bifurcation"] == b]
        if not r: continue
        r = r[0]
        star = r"$^\star$" if m.endswith("R") and ((b == "ICA terminus L" and m.startswith("D1")) or (b == "MCA bifurcation R" and m.startswith("D2"))) else ""
        L.append(" & ".join([tex(m), LAB[b] + star, f(r["angle_deg"], 0), f(r["diameter_ratio"], 2), f(r["asymmetry"], 2), f(r["wss_mean_pa"]), f(r["wss_p99_pa"], 0),
                             f(r["wss_relative"], 2), f(r["wss_grad_p99_pa_mm"], 0), f(r["p_imp_pa"], 0), f(r["pt_imp_pa"], 0), f(r["v_imp_m_s"], 2),
                             f(r.get("Re_parent"), 0), "yes" if r.get("flow_check_ok") else "no"]) + r" \\")
    L.append(r"\midrule")
L[-1] = r"\bottomrule"; L.append(r"\end{longtable}")
(out / "tab_master.tex").write_text("\n".join(L) + "\n")

# segments
S = [r"\begin{longtable}{@{}llccccccc@{}}", r"\caption{Mean velocity $U$, diameter $D$, Reynolds number, peak-to-mean velocity ratio, secondary-flow index and pressures along each vessel segment (mean of the 18 sections).}\label{tab:segments}\\",
     r"\toprule", r"Model & Segment & $|U|$ (m/s) & $D$ (mm) & Re & peak/$U$ & sec. & $p_\mathrm{s}$ (Pa) & $p_\mathrm{t}$ (Pa) \\", r"\midrule", r"\endfirsthead",
     r"\toprule", r"Model & Segment & $|U|$ (m/s) & $D$ (mm) & Re & peak/$U$ & sec. & $p_\mathrm{s}$ (Pa) & $p_\mathrm{t}$ (Pa) \\", r"\midrule", r"\endhead"]
for m in ORDER:
    rows_ = json.loads(str(np.load(vd / f"station_metrics_{m}.npz", allow_pickle=True)["rows"]))
    for seg in dict.fromkeys(r["seg"] for r in rows_):
        rr = [r for r in rows_ if r["seg"] == seg]
        S.append(" & ".join([tex(m), seg.replace("_", " "), f(np.mean([abs(r["U"]) for r in rr]), 2), f(np.mean([r["D"] for r in rr]), 2), f(np.mean([r["Re"] for r in rr]), 0),
                             f(np.mean([r["peak_over_U"] for r in rr]), 2), f(np.mean([r["sec"] for r in rr]), 2), f(np.mean([r["p_static"] for r in rr]), 0),
                             f(np.mean([r["p_total"] for r in rr]), 0)]) + r" \\")
    S.append(r"\midrule")
S[-1] = r"\bottomrule"; S.append(r"\end{longtable}")
(out / "tab_segments.tex").write_text("\n".join(S) + "\n")

# angle against reach
p = vd / "angle_reach_sensitivity.json"
if p.exists():
    A = json.loads(p.read_text())
    T = [r"\begin{tabular}{@{}llccc@{}}", r"\toprule", r"Model & Bifurcation & 2 mm & 3 mm & 5 mm \\", r"\midrule"]
    for m in ORDER:
        for b in LAB:
            if b in A[m]["3.0"]:
                T.append(" & ".join([tex(m), LAB[b]] + [f(A[m][k].get(b), 0) for k in ("2.0", "3.0", "5.0")]) + r" \\")
        T.append(r"\midrule")
    T[-1] = r"\bottomrule"; T.append(r"\end{tabular}")
    (out / "tab_angle_reach.tex").write_text("\n".join(T) + "\n")
print("tables written to", out)
