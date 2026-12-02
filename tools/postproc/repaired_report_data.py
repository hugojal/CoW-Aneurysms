"""Build the final report's WSS figure, numeric tables and ParaView wall inputs.

Usage: python tools/postproc/repaired_report_data.py REPORT_DIR WORK_DIR
The inputs are the committed prism-repair measurements and wall exports.
"""

import argparse
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pyvista as pv


REPO = Path(__file__).resolve().parents[2]
MODELS = ("H1", "H2", "D1_A", "D1_R", "D2_A", "D2_R")
TAG = "prism-repair_20261202"
REGIONS = ("ICA terminus L", "ICA terminus R", "MCA bifurcation L", "MCA bifurcation R", "Basilar tip")
OPENINGS = {
    "H1": ("H1", "H1_openings_tube-rebuild_mca-split_20261116.json"),
    "H2": ("H2", "H2_openings_mca-split_20261116.json"),
    "D1_A": ("D1_A", "D1_A_openings_20261020.json"),
    "D1_R": ("D1_A", "D1_A_openings_20261020.json"),
    "D2_A": ("D2_A", "D2_A_openings_aca2-open_20261101.json"),
    "D2_R": ("D2_R", "D2_R_openings_aca2-open_20261101.json"),
}


def load(model, what, folder="4_results"):
    step = "results" if folder == "4_results" else "fluent-setup"
    path = REPO / "models" / model / folder / f"{model}_{step}_{what}_{TAG}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def latex_table(path, columns, headers, rows):
    lines = [rf"\begin{{tabular}}{{{columns}}}", r"\toprule", " & ".join(headers) + r" \\", r"\midrule"]
    lines.extend(" & ".join(row) + r" \\" for row in rows)
    lines.extend([r"\bottomrule", r"\end{tabular}"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_tables(output, reo):
    mesh_rows = []
    for model in MODELS:
        quality = load(model, "mesh-quality-sensitivity")["quality_distributions"]
        before, after = quality["before"], quality["after"]
        oq, skew = after["Orthogonal Quality"], after["Skewness"]
        solved = load(model, "summary", "3_fluent-setup")
        assert oq["cell_count"] == solved["cells_solved"]
        mesh_rows.append([model.replace("_", r"\_"), f'{oq["cell_count"]:,}', f'{skew["mean"]:.3f}',
                          f'{before["Skewness"]["maximum"]:.3f} $\\to$ {skew["maximum"]:.3f}',
                          f'{oq["mean"]:.3f}',
                          f'{before["Orthogonal Quality"]["minimum"]:.3f} $\\to$ {oq["minimum"]:.3f}',
                          f'{solved["mesh_quality"]["max_aspect_ratio"]:.1f}'])
    latex_table(output / "mesh_table.tex", "@{}lrrrrrr@{}",
                ["Model", "Cells", "Sk. mean", "Sk. max", "OQ mean", "OQ min", "AR max"], mesh_rows)

    neck_rows = []
    for pair in ("D1", "D2"):
        values = [next(value["after"] for name, value in reo[pair + state].items() if "neck" in name.lower())
                  for state in ("_A", "_R")]
        neck_rows.append([pair, *(f"{v[key]:.2f}" for key in ("mean_wss_pa", "p99_wss_pa") for v in values)])
    latex_table(output / "wss_table.tex", "@{}lrrrr@{}",
                ["Pair", "Mean A", "Mean R", "P99 A", "P99 R"], neck_rows)


def make_wss_chart(path, reo):
    plt.rcParams.update({"font.size": 8, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(3.52, 2.45), layout="constrained")
    colours = ("#333333", "#333333", "#bd4b2c", "#bd4b2c", "#245f93", "#245f93")
    markers = ("o", "s", "^", "^", "D", "D")
    pos = np.arange(len(REGIONS))
    for i, (model, colour, marker) in enumerate(zip(MODELS, colours, markers, strict=True)):
        values = [reo[model][region]["after"]["mean_wss_pa"] for region in REGIONS]
        ax.scatter(pos + (i - 2.5) * 0.12, values, label=model.replace("_", " "), s=21,
                   marker=marker, edgecolor=colour, facecolor="white" if model.endswith("_R") else colour,
                   linewidth=0.9, zorder=3)
    ax.set_xticks(pos, ["ICA L", "ICA R", "MCA L", "MCA R", "Basilar"])
    ax.set_ylabel("Area-weighted mean WSS (Pa)")
    ax.set_ylim(0, 17.4)
    ax.set_xlim(-0.49, 4.49)
    ax.grid(axis="y", color="#dedede", linewidth=0.6)
    ax.spines[["right", "top"]].set_visible(False)
    ax.legend(ncol=3, loc="upper left", bbox_to_anchor=(-0.03, 1.24), frameon=False, handletextpad=0.15,
              columnspacing=0.75, fontsize=7.6)
    fig.savefig(path)
    plt.close(fig)


def inlet_profile(model):
    profile = (REPO / "BC/profiles" / f"{model}_inlet-profile_parabolic_{TAG}.prof").read_text()
    blocks = dict(re.findall(r"\(\(prof_(inlet_\w+) point \d+\)\s*(.*?)\)\s*\)", profile, re.S))
    owner, filename = OPENINGS[model]
    source = REPO / "models" / owner / "1_surface" / filename
    openings = {o["name"].lower(): o for o in json.loads(source.read_text())["openings"] if o["type"] == "inlet"}
    u_mean = 9.9 / sum(o["area_mm2"] for o in openings.values())
    profiles = {}
    for key, block in blocks.items():
        fields = {name: np.fromstring(values, sep=" ") for name, values in re.findall(r"\((\w+)\s+([^)]*)", block)}
        info = openings[key]
        displacement = np.column_stack([fields[coordinate] for coordinate in "xyz"]) * 1000 - info["centre_mm"]
        normal = np.asarray(info["outward_normal"])
        normal /= np.linalg.norm(normal)
        radial = displacement - np.outer(displacement @ normal, normal)
        radius = np.sqrt(info["area_mm2"] / np.pi)
        profiles[key] = (np.linalg.norm(radial, axis=1) / radius, fields["vel"] / u_mean)
    return profiles


def make_inlet_figure(path, groups):
    fig, axes = plt.subplots(2, 3, figsize=(6.75, 2.85), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.087, right=0.984, bottom=0.165, top=0.79, wspace=0.18, hspace=0.31)
    markers = (("o", "#247a68"), ("+", "#cc6442"))
    rr = np.linspace(0, 1)
    for row, models in enumerate(groups):
        data = [inlet_profile(model) for model in models]
        for column, (key, title) in enumerate(zip(("inlet_ica_l", "inlet_ica_r", "inlet_ba"),
                                                  ("Left ICA", "Right ICA", "Basilar artery"), strict=True)):
            ax = axes[row, column]
            for profile, (marker, color) in zip(data, markers):
                radius, speed = profile[key]
                ax.scatter(radius, speed, s=6 if marker == "o" else 11, marker=marker,
                           color=color, alpha=0.60, linewidths=0.55)
            ax.plot(rr, 2 * (1 - rr**2), color="#1e1e1e", linewidth=0.9)
            ax.axhline(1, color="#666666", linestyle=":", linewidth=0.8)
            ax.spines[["right", "top"]].set_visible(False)
            ax.set(xlim=(0, 1.32), ylim=(0, 2.45), xticks=(0, 0.5, 1), yticks=(0, 1, 2))
            ax.set_title(f"{models[0][:2]} · {title}", fontsize=8.5, loc="left")
    fig.supxlabel("Radial position, r/R", y=0.025, fontsize=9)
    fig.supylabel("Normal speed, u/Ū", x=0.010, fontsize=9)
    kinds = ("With sac", "After virtual removal") if len(groups[0]) == 2 else ("Fluent inlet faces",)
    legend = [Line2D([], [], linestyle="none", marker=marker, markersize=4, color=color, label=label)
              for (marker, color), label in zip(markers, kinds)]
    legend.extend([Line2D([], [], color="#1e1e1e", label="Ideal parabola"),
                   Line2D([], [], color="#666666", linestyle=":", label="Uniform profile")])
    fig.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, 0.99), frameon=False, ncol=len(legend))
    fig.savefig(path)
    plt.close(fig)


def make_residual_figure(path):
    fig, grid = plt.subplots(2, 3, figsize=(7.1, 3.2), sharey=True)
    fig.subplots_adjust(left=0.11, top=0.82, right=0.98, bottom=0.17, wspace=0.21, hspace=0.42)
    number = r"([\d.]+e[-+]\d+)"
    row_pattern = re.compile(r"^\s*(\d+)\s+" + r"\s+".join([number] * 4) + r"\s+\d+:\d+:\d+", re.M | re.I)
    labels = ("Continuity", "x velocity", "y velocity", "z velocity")
    colours = ("#111111", "#2775a5", "#b54437", "#368369")
    for ax, model in zip(grid.flat, MODELS, strict=True):
        transcript = REPO / "models" / model / "3_fluent-setup" / f"{model}_fluent-setup_transcript_{TAG}.txt"
        residuals = np.asarray(row_pattern.findall(transcript.read_text(encoding="utf-8", errors="replace")), dtype=float)
        solved = load(model, "summary", "3_fluent-setup")
        series = np.unique(residuals[:, 0], return_index=True)[1]
        residuals = residuals[series]
        assert residuals[-1, 0] == solved["iterations"], model
        assert np.allclose(residuals[-1, 1:], list(solved["final_residuals"].values())), model
        for column, colour in enumerate(colours, 1):
            ax.semilogy(residuals[:, 0], residuals[:, column], color=colour, lw=0.9)
        ax.axhline(1e-5, color="0.5", linestyle="--", linewidth=0.7)
        ax.set_title(model.replace("_", " "), fontsize=9, loc="left")
        ax.spines[["right", "top"]].set_visible(False)
    fig.supxlabel("Fluent iteration", y=0.045, fontsize=9)
    fig.supylabel("Scaled residual", x=0.027, fontsize=9)
    fig.legend(handles=[Line2D([], [], color=colour, label=label) for colour, label in zip(colours, labels, strict=True)],
               loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.99))
    fig.savefig(path)
    plt.close(fig)


def prepare_walls(work):
    for model in MODELS:
        source = REPO / "models" / model / "4_results" / f"{model}_results_wall-fields_{TAG}.npz"
        with np.load(source) as arrays:
            faces = [row[row >= 0] for row in arrays["faces"]]
            connectivity = np.concatenate([np.r_[len(face), face] for face in faces])
            wall = pv.PolyData(arrays["vertices"], connectivity)
            wall.cell_data["WSS"] = arrays["wss"]
            wall.save(work / f"{model}-wall.vtp")


def sphere_seeds(center, radius, count):
    index = np.arange(count, dtype=float) + 0.5
    unit_z = 1 - 2 * index / count
    angle = np.pi * (3 - np.sqrt(5)) * index
    plane = np.sqrt(1 - unit_z**2)
    radii = radius * np.cbrt(index / count)
    return np.asarray(center) + np.c_[plane * np.cos(angle), plane * np.sin(angle), unit_z] * radii[:, None]


def prepare_seeds(work):
    frames = json.loads((REPO / "results/comparison/flow/sac_frame.json").read_text())
    for model in MODELS:
        points = [sphere_seeds(seed["seed_centre_m"], 0.75 * seed["radius_m"], 90)
                  for seed in frames["inlets"][model]]
        pv.PolyData(np.concatenate(points)).save(work / f"{model}-inlet-seeds.vtp")
    for pair in ("D1", "D2"):
        site = frames["sac"][pair + "_A"]
        points = sphere_seeds(site["neck_centre_m"], 1.65 * site["radius_m"], 260)
        pv.PolyData(points).save(work / f"{pair}-site-seeds.vtp")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    for path in (args.report / "generated", args.report / "figures", args.work):
        path.mkdir(parents=True, exist_ok=True)
    regional = {model: load(model, "wss-sensitivity") for model in MODELS}
    make_tables(args.report / "generated", regional)
    make_wss_chart(args.report / "figures" / "regional_wss.pdf", regional)
    make_inlet_figure(args.report / "figures" / "inlet_profile.pdf", (("D1_A", "D1_R"), ("D2_A", "D2_R")))
    make_inlet_figure(args.report / "figures" / "inlet_profile_healthy.pdf", (("H1",), ("H2",)))
    make_residual_figure(args.report / "figures" / "solver_residuals.pdf")
    prepare_walls(args.work)
    prepare_seeds(args.work)
