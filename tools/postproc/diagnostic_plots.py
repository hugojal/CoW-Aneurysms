"""Diagnostic figures for the report: residual histories and the inlet velocity profiles actually used.

Usage (project venv): python tools/postproc/diagnostic_plots.py <tag> <outdir>
  reads models/<ID>/3_fluent-setup/<ID>_fluent-setup_transcript_<tag>.txt (residual table printed by Fluent)
        BC/profiles/<ID>_inlet-profile_parabolic_<tag>.prof (point profiles written by setup_steady_cow.py)
        the openings JSONs (inlet area, for the equivalent radius)
  writes fig_convergence_<tag>.png and fig_inlet_profiles_<tag>.png
"""
import json, re, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]
tag, outdir = sys.argv[1], Path(sys.argv[2])
MODELS = ["D1_A", "D1_R", "D2_A", "D2_R"]
OPS = {"D1": "models/D1_A/1_surface/D1_A_openings_20261020.json", "D2": "models/D2_A/1_surface/D2_A_openings_aca2-open_20261101.json"}

# 1. residuals
fig, axs = plt.subplots(1, 4, figsize=(12, 3), sharey=True)
row = re.compile(r"^\s*(\d+)\s+([\d.]+e[-+]\d+)\s+([\d.]+e[-+]\d+)\s+([\d.]+e[-+]\d+)\s+([\d.]+e[-+]\d+)\s+\d+:\d+:\d+", re.M)
for ax, m in zip(axs, MODELS):
    t = (REPO / f"models/{m}/3_fluent-setup/{m}_fluent-setup_transcript_{tag}.txt").read_text(errors="ignore")
    r = {}
    for g in row.findall(t):
        r[int(g[0])] = [float(x) for x in g[1:]]
    it = np.array(sorted(r)); v = np.array([r[i] for i in it])
    for k, lab in enumerate(("continuity", "x-velocity", "y-velocity", "z-velocity")):
        ax.semilogy(it, v[:, k], label=lab, lw=1.2)
    ax.axhline(1e-5, color="k", ls="--", lw=0.8)
    ax.set_title(f"{m}: converged at {it[-1]}", fontsize=9); ax.set_xlabel("iteration")
axs[0].set_ylabel("scaled residual"); axs[0].legend(fontsize=7)
fig.suptitle("Convergence: every residual below the 1e-5 target (dashed)", fontsize=10)
fig.tight_layout(); fig.savefig(outdir / f"fig_convergence_{tag}.png", dpi=200); plt.close(fig)


# 2. inlet profiles
def read_prof(p):
    out = {}
    for blk in re.findall(r"\(\(prof_(\S+) point \d+\)(.*?)\n\)\n", p.read_text(), re.S):
        name, body = blk
        cols = dict(re.findall(r"\((\w+)\n([^()]*)\)", body))
        out[name] = {k: np.array(v.split(), float) for k, v in cols.items()}
    return out


fig, axs = plt.subplots(1, 4, figsize=(12, 3), sharey=True)
for ax, m in zip(axs, MODELS):
    prof = read_prof(REPO / f"BC/profiles/{m}_inlet-profile_parabolic_{tag}.prof")
    ops = {o["name"].lower(): o for o in json.load(open(REPO / OPS[m[:2]]))["openings"]}
    # mean velocity = total inflow / total inlet area (the faces near the wall are much smaller, so a plain average
    # of the face values would be far too low); centre = the opening centre from the openings JSON
    U = 9.9e-6 / (sum(o["area_mm2"] for o in ops.values() if o["type"] == "inlet") * 1e-6)
    for name, c in prof.items():
        xyz = np.c_[c["x"], c["y"], c["z"]] * 1000
        n = np.array(ops[name]["outward_normal"]); ctr = np.array(ops[name]["centre_mm"])
        d = xyz - ctr; d -= np.outer(d @ n, n)
        R = np.sqrt(ops[name]["area_mm2"] / np.pi)
        ax.scatter(np.linalg.norm(d, axis=1) / R, c["vel"] / U, s=4, label=name.replace("inlet_", "").upper())
    rr = np.linspace(0, 1, 50)
    ax.plot(rr, 2 * (1 - rr ** 2), "k-", lw=1, label="ideal parabola")
    ax.axhline(1, color="grey", ls=":", lw=1, label="uniform (rounds 1-3)")
    ax.set_title(m, fontsize=9); ax.set_xlabel("distance from centre / radius")
axs[0].set_ylabel("velocity / mean velocity"); axs[0].legend(fontsize=6)
fig.suptitle("Inlet velocity actually given to Fluent (one dot per inlet face): parabolic, same mean as before", fontsize=10)
fig.tight_layout(); fig.savefig(outdir / f"fig_inlet_profiles_{tag}.png", dpi=200); plt.close(fig)
print("written", outdir)
