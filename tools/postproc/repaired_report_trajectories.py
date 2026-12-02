"""Trace inlet-to-sac paths on the repaired EnSight meshes and plot the flow and lumen volumes."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np
import pyvista as pv
from scipy.spatial import cKDTree

from repaired_report_data import MODELS, REPO, load


OPENINGS = {
    "D1_A": "D1_A_openings_20261020.json",
    "D2_A": "D2_A_openings_aca2-open_20261101.json",
}
INLETS = ("inlet_ica_l", "inlet_ica_r", "inlet_ba")
LABELS = ("Left ICA", "Right ICA", "Basilar")
COLORS = ("#3b70a0", "#bd5d54", "#389177")
BLACK = "#181818"


def volume(work, model):
    return pv.get_reader(str(work / f"{model}.case")).read().combine()


def inlet_disk(opening, count):
    normal = -np.asarray(opening["outward_normal"], dtype=float)
    normal /= np.linalg.norm(normal)
    center = np.asarray(opening["centre_mm"]) / 1000 + 0.001 * normal
    radius = 0.45e-3 * opening["equivalent_diameter_mm"]
    first = np.cross(normal, np.eye(3)[np.argmin(np.abs(normal))])
    first /= np.linalg.norm(first)
    second = np.cross(normal, first)
    i = np.arange(count) + 0.5
    r = radius * np.sqrt(i / count)
    theta = np.pi * (3 - np.sqrt(5)) * i
    points = center + np.outer(r * np.cos(theta), first) + np.outer(r * np.sin(theta), second)
    return points, normal


def trace(work, model, frame, count):
    a = volume(work, model)
    r = volume(work, model.replace("_A", "_R"))
    reconstructed_nodes = cKDTree(r.points)
    center = np.asarray(frame["centre_m"])
    openings = json.loads((REPO / "models" / model / "1_surface" / OPENINGS[model]).read_text())["openings"]
    by_name = {item["name"].lower(): item for item in openings if item["type"] == "inlet"}
    statistics = {}
    paths = []
    for inlet, color in zip(INLETS, COLORS, strict=True):
        points, normal = inlet_disk(by_name[inlet], count)
        sampled = pv.PolyData(points).sample(a)
        speed = sampled["Velocity"] @ normal
        inside = (sampled["vtkValidPointMask"] == 1) & (speed > 0)
        points, weight = points[inside], speed[inside]
        result = a.streamlines_from_source(
            pv.PolyData(points), vectors="Velocity", integration_direction="forward",
            integrator_type=45, max_length=0.25, max_steps=3500,
            step_unit="l", initial_step_length=0.00015, min_step_length=0.00002,
            max_step_length=0.0003, terminal_speed=1e-4, max_error=1e-7,
            interpolator_type="cell", compute_vorticity=False,
        )
        visited = np.zeros(len(points), bool)
        close = np.linalg.norm(result.points - center, axis=1) < max(0.005, 1.6 * frame["radius_m"])
        reaches = np.zeros(result.n_points, bool)
        near = result.points[close]
        outside = r.find_containing_cell(near) < 0
        reaches[close] = outside & (reconstructed_nodes.query(near)[0] > 0.0008)
        traced = np.zeros(len(points), bool)
        connectivity = result.lines
        start = 0
        for seed in result.cell_data["SeedIds"]:
            size = connectivity[start]
            ids = connectivity[start + 1:start + 1 + size]
            start += size + 1
            traced[seed] = True
            enters = reaches[ids].any()
            visited[seed] |= enters
            paths.append((result.points[ids] * 1000, color, enters))
        statistics[inlet] = {
            "visiting_fraction": float(weight[visited].sum() / weight.sum()),
            "visited_count": int(visited.sum()),
            "traced_weight_fraction": float(weight[traced].sum() / weight.sum()),
            "inward_seeds": int(inside.sum()),
        }
    return paths, statistics


def draw_paths(ax, paths, frame, title, rng):
    for enters in (False, True):
        selected = [(points, color) for points, color, hit in paths if enters == hit]
        cap = 80 if enters else 520
        selection = rng.choice(len(selected), min(cap, len(selected)), replace=False)
        lines, colors = [], []
        for index in selection:
            points, color = selected[index]
            lines.append(np.c_[points[:, 0], -points[:, 1]])
            colors.append(BLACK if enters else color)
        ax.add_collection(LineCollection(lines, colors=colors, linewidths=0.7 if enters else 0.32,
                                         alpha=0.86 if enters else 0.38, rasterized=True))
    center = np.asarray(frame["neck_centre_m"]) * 1000 * [1, -1, 1]
    ax.scatter(*center[:2], s=85, facecolor="none", edgecolor="white", linewidth=2.8, zorder=5)
    ax.scatter(*center[:2], s=85, facecolor="none", edgecolor=BLACK, linewidth=0.75, zorder=6)
    ax.autoscale()
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=11, loc="left")
    ax.set_axis_off()


def draw_flux(ax, measured, estimates, title):
    y = np.arange(3)
    total = np.array([measured[k] for k in INLETS])
    visiting = total * [estimates[k]["visiting_fraction"] for k in INLETS]
    ax.barh(y, total, color=COLORS, height=0.56, alpha=0.75)
    ax.barh(y, visiting, color=BLACK, height=0.56)
    for i, (t, v) in enumerate(zip(total, visiting, strict=True)):
        ax.text(t + 0.06, i, f"{t:.2f}", va="center", fontsize=8)
        if v:
            ax.annotate(f"{v:.2f} to sac", xy=(v, i), xytext=(v + 0.43, i - 0.29),
                        fontsize=7.6, arrowprops={"arrowstyle": "-", "lw": 0.65})
    ax.set(xlim=(0, 6), ylim=(2.6, -0.75), yticks=y, yticklabels=LABELS, xlabel="Volume flow rate (mL/s)")
    ax.set_title(title, loc="left", fontsize=10)
    ax.spines[["right", "top", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)


def draw_volumes(path, values):
    fig, ax = plt.subplots(figsize=(3.52, 2), layout="constrained")
    x = [0, 1, 2.45, 3.45, 4.9, 5.9]
    colors = ("#738083", "#738083", "#bd5d54", "#bd5d54", "#3b70a0", "#3b70a0")
    for xx, model, color in zip(x, MODELS, colors, strict=True):
        reconstructed = model.endswith("_R")
        ax.bar(xx, values[model], width=0.72, color="white" if reconstructed else color,
               edgecolor=color, hatch="//" if reconstructed else None)
        ax.text(xx, values[model] + 0.08, f"{values[model]:.2f}", ha="center", fontsize=7.5)
    ax.set(xticks=x, xticklabels=[m.replace("_", " ") for m in MODELS],
           ylabel="Lumen volume (mL)", ylim=(0, 5.7))
    ax.spines[["right", "top"]].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e1e1e1", lw=0.65)
    fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--seeds", type=int, default=2400)
    args = parser.parse_args()
    plt.rcParams.update({"font.size": 8, "pdf.fonttype": 42})
    frames = json.loads((REPO / "results/comparison/flow/sac_frame.json").read_text())["sac"]
    fig, axes = plt.subplots(2, 2, figsize=(7.1, 3.85), gridspec_kw={"height_ratios": [2.4, 1.1]})
    fig.subplots_adjust(left=0.09, right=0.985, top=0.85, bottom=0.112, hspace=0.39, wspace=0.27)
    rng = np.random.default_rng(413)
    totals = {model: load(model, "summary", "3_fluent-setup") for model in MODELS}
    lumen = {model: s["fluid_volume_ml"] for model, s in totals.items()}
    all_results = {"fluid_volume_ml": lumen, "seeds_per_inlet": args.seeds, "trajectory_estimates": {}}
    for index, (model, title) in enumerate((("D1_A", "D1 · Left ICA sidewall"), ("D2_A", "D2 · Right MCA bifurcation"))):
        paths, stats = trace(args.work, model, frames[model], args.seeds)
        flows = {k: totals[model]["mass_flow_kg_s"][k] / 1060 * 1e6 for k in INLETS}
        for inlet, result in stats.items():
            result["inlet_ml_s"] = flows[inlet]
            result["estimated_sac_ml_s"] = flows[inlet] * result["visiting_fraction"]
        all_results["trajectory_estimates"][model] = stats
        draw_paths(axes[0, index], paths, frames[model], title, rng)
        draw_flux(axes[1, index], flows, stats, f"{model[:2]} inlet flow")
        print(model, json.dumps(stats), flush=True)
    handles = [Patch(color=color, label=label) for color, label in zip(COLORS, LABELS, strict=True)]
    handles.append(Line2D([], [], color=BLACK, lw=2, label="Reaches sac interior"))
    fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1))
    fig.savefig(args.report / "figures" / "sac_trajectories.pdf", dpi=300)
    plt.close(fig)
    draw_volumes(args.report / "figures" / "lumen_volumes.pdf", lumen)
    (args.report / "generated" / "trajectory_volume_metrics.json").write_text(json.dumps(all_results, indent=2) + "\n")
