"""Recreate the processed patient-surface views using the prepared STL and opening records."""

import argparse
import json
from pathlib import Path

import numpy as np
import pyvista as pv

from repaired_report_data import OPENINGS, REPO


SURFACES = {"D1_A": "D1_A_surface-remesh_20261020.stl",
            "D2_A": "D2_A_surface-remesh_aca2-open_20261101.stl"}
VIEWS = (("Ring view", (0, 0, -1), (0, -1, 0)),
         ("Front view", (0, -1, 0), (0, 0, 1)),
         ("Side view", (1, 0, 0), (0, 0, 1)))


def draw(path):
    p = pv.Plotter(shape=(2, 3), window_size=(1680, 770), off_screen=True, border=False)
    for row, (model, stl) in enumerate(SURFACES.items()):
        _, opening_file = OPENINGS[model]
        source = REPO / "models" / model / "1_surface"
        mesh = pv.read(source / stl)
        openings = json.loads((source / opening_file).read_text())["openings"]
        for column, (title, direction, up) in enumerate(VIEWS):
            p.subplot(row, column)
            p.set_background("white")
            p.add_mesh(mesh, color="#bd756a", smooth_shading=True)
            for opening in openings:
                marker = pv.Sphere(radius=0.85, center=opening["centre_mm"], theta_resolution=16, phi_resolution=16)
                p.add_mesh(marker, color="#3a8b68" if opening["type"] == "inlet" else "#e2ae27")
            p.add_text(f"{model[:2]} · {title}", font_size=13, position="upper_left", color="#252525")
            p.view_vector(direction, viewup=up)
            p.enable_parallel_projection()
            p.camera.zoom(1.13)
    p.screenshot(path)
    p.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("figure", type=Path)
    draw(parser.parse_args().figure)
