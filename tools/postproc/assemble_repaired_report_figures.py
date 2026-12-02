"""Combine the ParaView report panels and apply one legend per field.

Usage: python tools/postproc/assemble_repaired_report_figures.py WORK_DIR FIGURE_DIR
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Circle


WORK, OUT = map(Path, sys.argv[1:3])
VELOCITY = ("#30123b", "#4675ed", "#1bcfd4", "#61fc6c", "#a6fb3a", "#e1dd37", "#fea534", "#ed5923", "#b91c01", "#7a0403")
WSS = ("#440154", "#3b528b", "#21918c", "#5ec962", "#d8e219")
MODELS = ("D1_A", "D2_A", "H1", "D1_R", "D2_R", "H2")
TITLES = ("D1 with aneurysm", "D2 with aneurysm", "H1 healthy", "D1 reconstructed", "D2 reconstructed", "H2 healthy")


def panel(ax, filename, title=None, marker=False):
    pixels = plt.imread(WORK / filename)
    ax.imshow(pixels, interpolation="antialiased")
    ax.set_axis_off()
    if title:
        ax.set_title(title, fontsize=11, pad=2)
    if marker:
        ax.add_patch(Circle((pixels.shape[1] / 2, pixels.shape[0] / 2), 25, fill=False, lw=2.1, ec="white"))
        ax.add_patch(Circle((pixels.shape[1] / 2, pixels.shape[0] / 2), 25, fill=False, lw=0.9, ec="#171717"))


def bar(fig, area, palette, maximum, ticks, label):
    ax = fig.add_axes(area)
    cmap = LinearSegmentedColormap.from_list(label, palette)
    scale = plt.cm.ScalarMappable(norm=Normalize(0.0, maximum), cmap=cmap)
    legend = fig.colorbar(scale, cax=ax, orientation="horizontal", ticks=ticks)
    ax.tick_params(labelsize=8, length=2, pad=2)
    legend.outline.set_linewidth(0.4)
    legend.set_label(label, size=9, labelpad=2)


def overview(prefix, filename, palette, maximum, ticks, label):
    fig, grid = plt.subplots(2, 3, figsize=(9.0, 4.65))
    fig.subplots_adjust(left=0.013, right=0.987, top=0.945, bottom=0.146, wspace=0.015, hspace=0.16)
    for ax, model, title in zip(grid.flat, MODELS, TITLES, strict=True):
        panel(ax, f"{prefix}-{model}.png", title)
    bar(fig, [0.30, 0.102, 0.40, 0.022], palette, maximum, ticks, label)
    fig.savefig(OUT / filename, dpi=280)
    plt.close(fig)


def sites():
    groups = ("D1_A", "D1_R", "D2_A", "D2_R")
    fig, grid = plt.subplots(2, 4, figsize=(9.0, 4.15))
    fig.subplots_adjust(left=0.062, right=0.987, top=0.87, bottom=0.15, wspace=0.025, hspace=0.08)
    fig.text(0.287, 0.98, "D1 · left ICA sidewall", ha="center", va="top", fontsize=12, weight="medium")
    fig.text(0.752, 0.98, "D2 · right MCA bifurcation", ha="center", va="top", fontsize=12, weight="medium")
    for j, model in enumerate(groups):
        caption = "Aneurysm" if model.endswith("_A") else "Reconstruction"
        panel(grid[0, j], f"site-wss-{model}.png", caption, marker=True)
        panel(grid[1, j], f"site-flow-{model}.png", marker=True)
    fig.text(0.038, 0.712, "Wall WSS", ha="center", va="center", rotation=90, fontsize=9)
    fig.text(0.038, 0.312, "WSS + flow", ha="center", va="center", rotation=90, fontsize=9)
    bar(fig, [0.11, 0.112, 0.31, 0.022], WSS, 25, [0, 5, 10, 15, 20, 25], "WSS (Pa)")
    bar(fig, [0.60, 0.112, 0.31, 0.022], VELOCITY, 0.8, [0, 0.2, 0.4, 0.6, 0.8], "Streamline speed (m/s)")
    fig.savefig(OUT / "site_fields.png", dpi=280)
    plt.close(fig)


def geometry():
    models = ("D1_A", "D1_R", "D2_A", "D2_R")
    titles = ("D1 · with sac", "D1 · reconstructed", "D2 · with sac", "D2 · reconstructed")
    fig, grid = plt.subplots(2, 2, figsize=(6.3, 3.35))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.91, bottom=0.015, wspace=0.04, hspace=0.26)
    for ax, model, title in zip(grid.flat, models, titles, strict=True):
        panel(ax, f"geometry-{model}.png", title, marker=True)
    fig.savefig(OUT / "removal_geometry.png", dpi=260)
    plt.close(fig)


def sac_velocity():
    models = ("D1_A", "D1_R", "D2_A", "D2_R")
    titles = ("D1 with sac", "D1 reconstructed", "D2 with sac", "D2 reconstructed")
    fig, grid = plt.subplots(2, 2, figsize=(7.1, 4.65))
    fig.subplots_adjust(left=0.04, right=0.96, top=0.94, bottom=0.16, wspace=0.025, hspace=0.20)
    for ax, model, title in zip(grid.flat, models, titles, strict=True):
        panel(ax, f"sac-velocity-{model}.png", title)
    bar(fig, [0.27, 0.12, 0.46, 0.025], VELOCITY, 0.6, [0, 0.15, 0.3, 0.45, 0.6], "Speed (m/s)")
    fig.savefig(OUT / "sac_velocity.png", dpi=285)
    plt.close(fig)


def regional_paths():
    fig, grid = plt.subplots(2, 3, figsize=(9.0, 4.65))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.123, wspace=0.02, hspace=0.18)
    for ax, model, title in zip(grid.flat, MODELS, TITLES, strict=True):
        panel(ax, f"regional-path-{model}.png", title)
    colors = ("#176a9b", "#b54130", "#7c4696", "#0e875b", "#af7610")
    labels = ("Left ICA", "Right ICA", "Left MCA", "Right MCA", "Basilar tip")
    handles = [Line2D([], [], color=color, label=label, lw=2) for color, label in zip(colors, labels, strict=True)]
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, 0.038))
    fig.savefig(OUT / "regional_paths.png", dpi=260)
    plt.close(fig)


overview("overview", "overview.png", VELOCITY, 0.8, [0, 0.2, 0.4, 0.6, 0.8], "Speed (m/s)")
overview("whole-wss", "whole_wss.png", WSS, 25, [0, 5, 10, 15, 20, 25], "Wall WSS (Pa)")
sites()
geometry()
sac_velocity()
regional_paths()
