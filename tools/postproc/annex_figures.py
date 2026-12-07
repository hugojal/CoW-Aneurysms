"""Regenerate the supporting figures from the final Circle of Willis wall exports."""

import argparse
import json
from pathlib import Path
import warnings

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize
from matplotlib.ticker import MaxNLocator, MultipleLocator
import numpy as np

import cow_map


REPO = Path(__file__).resolve().parents[2]
TAG = "prism-repair_20261202"
PAIRS = (("D1_A", "D1_R"), ("D2_A", "D2_R"))
ORDER = ("D1_A", "D2_A", "H1", "D1_R", "D2_R", "H2")
LABELS = {
    "D1_A": "D1 with sac",
    "D1_R": "D1 reconstructed",
    "D2_A": "D2 with sac",
    "D2_R": "D2 reconstructed",
    "H1": "H1 reference",
    "H2": "H2 reference",
}


def save(fig, path):
    fig.savefig(path, dpi=300)
    plt.close(fig)


def flat_map(output):
    figure, axes = plt.subplots(2, 3, figsize=(7.1, 5.0))
    figure.subplots_adjust(left=.01, right=.99, top=.92, bottom=.31, hspace=.23, wspace=.06)
    norm = Normalize(0, 20)
    for model, axis in zip(ORDER, axes.flat, strict=True):
        cow_map.MODELS[model]["tag"] = TAG
        with warnings.catch_warnings():
            # The unrolling code leaves bins without neighbours empty.
            warnings.filterwarnings("ignore", "Mean of empty slice", RuntimeWarning)
            data = cow_map.unroll(model)
        cow_map.draw(axis, data, "wss", norm, "viridis", LABELS[model])
        print(f"{model}: {data['frac_mapped']:.0%} of wall faces mapped", flush=True)

    key = figure.add_axes((.07, .018, .34, .27), aspect="equal")
    for start, end in cow_map.TEMPLATE.values():
        key.plot(*np.column_stack((start, end)), color=".55", lw=1.5)
    labels = [
        (0, 6.5, "Anterior"), (0, 4.55, "ACom"), (3.2, 5.4, "ACA"),
        (-6.7, 4.45, "MCA"), (6.7, 4.45, "MCA"),
        (-6.7, -1.6, "ICA"), (6.7, -1.6, "ICA"),
        (2.42, -2.25, "PCom"), (-6.2, -4.7, "PCA"), (6.2, -4.7, "PCA"),
        (0, -7.75, "Basilar artery"),
    ]
    for x, y, label in labels:
        key.text(x, y, label, fontsize=6.9, ha="center", va="center")
    key.set(xlim=(-9.6, 9.6), ylim=(-8.3, 7.1))
    key.axis("off")
    cax = figure.add_axes((.48, .156, .44, .025))
    figure.colorbar(plt.cm.ScalarMappable(norm=norm, cmap="viridis"), cax=cax,
                    orientation="horizontal", extend="max", label="Wall shear stress (Pa)")
    figure.text(.70, .056, "Model right appears on the left", ha="center", fontsize=8)
    save(figure, output / "flat_wss.pdf")


def wall(model):
    source = REPO / f"models/{model}/4_results/{model}_results_wall-fields_{TAG}.npz"
    with np.load(source) as fields:
        triangles = fields["vertices"][fields["faces"]].astype(float) * 1000
        return triangles, fields["pressure"].astype(float)


def pressure_view(model, frame):
    triangles, pressure = wall(model)
    triangles -= np.asarray(frame["neck_centre_m"]) * 1000
    distance = np.linalg.norm(triangles.mean(axis=1), axis=1)
    view_radius = max(6.0, 2450 * frame["radius_m"])
    inside = distance <= view_radius
    in_sphere = distance <= 4.0
    local = triangles[in_sphere]
    area = np.linalg.norm(np.cross(local[:, 1] - local[:, 0], local[:, 2] - local[:, 0]), axis=1) / 2
    values = pressure[in_sphere]
    order = np.argsort(values)
    positions = (np.cumsum(area[order]) - .5 * area[order]) / area.sum()
    p05, p95 = np.interp([.05, .95], positions, values[order])
    mean = np.average(values, weights=area)

    forward = np.asarray(frame["normal"])
    right = np.cross(forward, frame["e2_dome"])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    visible = triangles[inside]
    back_to_front = np.argsort(visible.mean(axis=1) @ forward)[::-1]
    projection = visible[back_to_front] @ np.column_stack((right, up))
    return projection, pressure[inside][back_to_front], view_radius, (mean, p05, p95)


def pressure(output):
    frames = json.loads((REPO / "results/comparison/flow/sac_frame.json").read_text())["sac"]
    figure, axes = plt.subplots(2, 2, figsize=(7.1, 5.3))
    figure.subplots_adjust(left=.025, right=.86, top=.94, bottom=.055, hspace=.29, wspace=.06)
    rows = []
    for row, pair in enumerate(PAIRS):
        panels = [pressure_view(model, frames[pair[0]]) for model in pair]
        combined = np.concatenate([panel[1] for panel in panels])
        low, high = np.percentile(combined, [1, 99])
        norm = Normalize(25 * np.floor(low / 25), 25 * np.ceil(high / 25))
        for axis, model, (vertices, values, radius, metrics) in zip(axes[row], pair, panels, strict=True):
            surface = PolyCollection(vertices, array=values, cmap="cividis", norm=norm, linewidths=0,
                                     antialiased=False, rasterized=True)
            axis.add_collection(surface)
            axis.scatter([0], [0], s=44, facecolors="none", edgecolors="white", linewidths=1.3, zorder=3)
            axis.scatter([0], [0], s=44, facecolors="none", edgecolors="#141414", linewidths=.6, zorder=4)
            axis.plot([-radius * .91, -radius * .91 + 2], [-radius * .87] * 2, color="#141414", lw=1.2)
            axis.text(-radius * .91 + 1, -radius * .91, "2 mm", fontsize=7, ha="center", va="top")
            axis.set(xlim=(-radius, radius), ylim=(-radius, radius), aspect="equal", title=LABELS[model])
            axis.axis("off")
            rows.append((model, metrics))
        bounds = axes[row, 1].get_position()
        cax = figure.add_axes((.85, bounds.y0 + .045, .023, bounds.height - .09))
        cb = figure.colorbar(surface, cax=cax, extend="both",
                             ticks=MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10], integer=True))
        cb.ax.set_ylabel("Static gauge pressure (Pa)", rotation=270, labelpad=13, fontsize=8)
        cb.ax.tick_params(labelsize=8, length=2)
    save(figure, output / "neck_pressure.pdf")

    lines = [r"\begin{tabular}{@{}lrrr@{}}", r"\toprule", r"Model & Mean & P05 & P95 \\", r"\midrule"]
    for model, (mean, p05, p95) in rows:
        latex_model = model.replace('_', r'\_')
        lines.append(rf"{latex_model} & {mean:.0f} & {p05:.0f} & {p95:.0f} \\")
    lines.extend([r"\bottomrule", r"\end{tabular}"])
    (output / "neck_pressure_table.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Neck pressure (mean, P05, P95 in Pa):", rows, flush=True)


def outlet_distribution(output):
    figure, axis = plt.subplots(figsize=(7.1, 2.55), layout="constrained")
    order = (*PAIRS[0], *PAIRS[1], "H1", "H2")
    names = ("ACA", "MCA", "PCA")
    values = []
    for model in order:
        file = REPO / f"models/{model}/3_fluent-setup/{model}_fluent-setup_summary_{TAG}.json"
        flows = json.loads(file.read_text())["mass_flow_kg_s"]
        outlets = {name: -flow for name, flow in flows.items() if name.startswith("outlet_")}
        grouped = [sum(flow for name, flow in outlets.items() if name.startswith(f"outlet_{group.lower()}"))
                   for group in names]
        assert np.isclose(sum(grouped), sum(outlets.values()), rtol=1e-8, atol=0)
        values.append(100 * np.asarray(grouped) / sum(grouped))
    left = np.zeros(len(order))
    for group, shares, color in zip(names, np.asarray(values).T, ("#28497b", "#287673", "#935628"), strict=True):
        axis.barh(range(len(order)), shares, left=left, height=.65, label=group, color=color)
        for row, (position, share) in enumerate(zip(left, shares, strict=True)):
            axis.text(position + share / 2, row, f"{share:.1f}", va="center", ha="center",
                      color="white", fontsize=8)
        left += shares
    axis.set(xlim=(0, 100), yticks=range(len(order)), yticklabels=[LABELS[m] for m in order],
             xlabel="Share of total outlet flow (%)")
    axis.invert_yaxis()
    axis.xaxis.set_major_locator(MultipleLocator(20))
    axis.spines[["top", "left", "right"]].set_visible(False)
    axis.tick_params(axis="y", length=0)
    axis.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=3, frameon=False, handlelength=1.2)
    save(figure, output / "outlet_shares.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only", choices=("flat", "pressure", "outlets"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, render in (("flat", flat_map), ("pressure", pressure), ("outlets", outlet_distribution)):
        if args.only in (None, name):
            render(args.output)
