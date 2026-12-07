"""Render prepared patient surfaces with visible markers at the openings and necks."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pyvista as pv

from repaired_report_data import OPENINGS, REPO


SURFACES = {
    "D1_A": "D1_A_surface-remesh_20261020.stl",
    "D2_A": "D2_A_surface-remesh_aca2-open_20261101.stl",
}
VIEWS = (
    ("Ring", (0, 0, -1), (0, -1, 0)),
    ("Front", (0, -1, 0), (0, 0, 1)),
    ("Side", (1, 0, 0), (0, 0, 1)),
)
OPENING_MARKERS = {
    "inlet": ("o", "#159638"),
    "outlet": ("s", "#ffd11a"),
}
NECK_COLOR = "#8b1464"
PANEL_SIZE = (640, 380)


def project(renderer, point):
    renderer.SetWorldPoint(*point, 1)
    renderer.WorldToDisplay()
    return renderer.GetDisplayPoint()[:2]


def render_view(mesh, direction, up, markers):
    plotter = pv.Plotter(window_size=PANEL_SIZE, off_screen=True)
    plotter.set_background("white")
    plotter.add_mesh(mesh, color="#b9857a", smooth_shading=True)
    plotter.view_vector(direction, viewup=up)
    plotter.enable_parallel_projection()

    right = np.cross(up, direction)
    width, height = np.ptp(mesh.points @ np.column_stack((right, up)), axis=0)
    scale = max(height, width * PANEL_SIZE[1] / PANEL_SIZE[0])
    plotter.camera.parallel_scale = 0.57 * scale
    plotter.show(auto_close=False, interactive=False)
    raster = plotter.screenshot(return_img=True)
    projected = [(kind, project(plotter.renderer, point)) for kind, point in markers]
    plotter.close()
    return raster, projected


def draw(path):
    frames = json.loads((REPO / "results/comparison/flow/sac_frame.json").read_text())["sac"]
    figure, axes = plt.subplots(2, 3, figsize=(7.1, 3.38))
    figure.subplots_adjust(left=.01, right=.99, top=.909, bottom=.155, wspace=.02, hspace=.20)
    width, height = PANEL_SIZE

    for row, (model, stl) in enumerate(SURFACES.items()):
        _, opening_file = OPENINGS[model]
        source = REPO / "models" / model / "1_surface"
        mesh = pv.read(source / stl)
        openings = json.loads((source / opening_file).read_text())["openings"]
        markers = [(opening["type"], opening["centre_mm"]) for opening in openings]
        markers.append(("neck", np.asarray(frames[model]["neck_centre_m"]) * 1000))
        for axis, (title, direction, up) in zip(axes[row], VIEWS, strict=True):
            raster, projected = render_view(mesh, direction, up, markers)
            axis.imshow(raster, extent=(0, width, 0, height), interpolation="antialiased")
            for kind, (x, y) in projected:
                if kind == "neck":
                    axis.scatter(x, y, s=90, facecolors="none", edgecolors="white", linewidths=3.0)
                    axis.scatter(x, y, s=90, facecolors="none", edgecolors=NECK_COLOR, linewidths=1.6)
                else:
                    marker, color = OPENING_MARKERS[kind]
                    axis.scatter(x, y, s=29, marker=marker, c=color, edgecolors="#282421", linewidths=.7)
            axis.set_title(f"{model[:2]} · {title}", fontsize=11, pad=2)
            axis.set(xlim=(0, width), ylim=(0, height))
            axis.axis("off")

    legend = [
        Line2D([], [], linestyle="none", marker=marker, markerfacecolor=color, markeredgecolor="#282421",
               markersize=6.2, label=kind.title())
        for kind, (marker, color) in OPENING_MARKERS.items()
    ]
    legend.append(Line2D([], [], linestyle="none", marker="o", markerfacecolor="none", markeredgecolor=NECK_COLOR,
                         markeredgewidth=1.5, markersize=8, label="Aneurysm neck"))
    figure.legend(handles=legend, loc="lower center", bbox_to_anchor=(.5, .012), ncol=3, frameon=False, fontsize=11)
    figure.savefig(path, dpi=300)
    plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", type=Path)
    draw(parser.parse_args().figure)
