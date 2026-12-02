"""Sample the final WSS and EnSight velocity at the report's five bifurcations."""

import argparse
import json
from pathlib import Path

import numpy as np
import pyvista as pv

from repaired_report_data import MODELS, REGIONS, REPO, latex_table, load, sphere_seeds


SITE_LABELS = ("Left ICA end", "Right ICA end", "Left MCA split", "Right MCA split", "Basilar tip")


def metrics(work, model):
    wall = pv.read(work / f"{model}-wall.vtp")
    cell_xyz = wall.cell_centers().points * 1000
    sizes = wall.compute_cell_sizes(length=False, volume=False)["Area"]
    wall_wss = wall["WSS"]
    volume = pv.get_reader(str(work / f"{model}.case")).read().combine()
    files = list((REPO / "models" / model / "4_results").glob(f"{model}_results_bifurcation-angles_*.json"))
    assert len(files) == 1, model
    geometry = json.loads(files[0].read_text())["bifurcations"]
    regions = load(model, "wss-sensitivity")
    points, entries = [], {}
    for key in REGIONS:
        branch, roi = geometry[key], regions[key]
        center = np.asarray(branch["point_mm"])
        directions = branch["directions"]
        parent = np.asarray(directions["parent_back"])
        daughters = np.asarray([d for name, d in directions.items() if name != "parent_back"])
        bisector = daughters.sum(axis=0)
        bisector /= np.linalg.norm(bisector)
        radius = branch["diameters_mm"]["parent"] / 2
        point = np.asarray(roi["center_mm"]) - 0.5 * radius * bisector
        points.append(point)
        displacement = cell_xyz - center
        distance = displacement @ parent
        offset = np.linalg.norm(displacement - np.outer(distance, parent), axis=1)
        patch = (distance >= radius) & (distance <= 4 * radius) & (offset <= 1.4 * radius)
        parent_wss = float(np.average(wall_wss[patch], weights=sizes[patch])) if patch.any() else None
        entries[key] = {"wss_mean_pa": roi["after"]["mean_wss_pa"], "parent_wss_mean_pa": parent_wss,
                        "wss_p99_pa": roi["after"]["p99_wss_pa"], "sample_mm": point.tolist()}
    probed = pv.PolyData(np.asarray(points) * 1e-3).sample(volume)
    for index, key in enumerate(REGIONS):
        entries[key]["speed_m_s"] = (float(np.linalg.norm(probed["Velocity"][index]))
                                      if probed["vtkValidPointMask"][index] else None)
        assert probed["vtkValidPointMask"][index], (model, key)
        radius = geometry[key]["diameters_mm"]["parent"] * 0.25e-3
        seeds = sphere_seeds(np.asarray(points[index]) * 1e-3, radius, 42)
        pv.PolyData(seeds).save(work / f"{model}-site-{index}.vtp")
    return entries


def columns(entry):
    mean = entry["wss_mean_pa"]
    parent, speed = entry["parent_wss_mean_pa"], entry["speed_m_s"]
    return [f"{mean:.2f}", f"{mean / parent:.2f}" if parent else "--", f"{speed:.2f}" if speed is not None else "--"]


def make_tables(output, data):
    site_rows = []
    for site, key, pair in zip((SITE_LABELS[0], SITE_LABELS[3]), (REGIONS[0], REGIONS[3]), ("D1", "D2"), strict=True):
        for model in (pair + "_A", pair + "_R", "H1", "H2"):
            site_rows.append([site, model.replace("_", r"\_"), *columns(data[model][key])])
    latex_table(output / "site_results.tex", "@{}llrrr@{}",
                ["Site", "Model", "WSS (Pa)", "WSS ratio", "Speed (m/s)"], site_rows)
    rows = []
    for model in MODELS:
        for label, region in zip(SITE_LABELS, REGIONS, strict=True):
            entry = data[model][region]
            rows.append([model.replace("_", r"\_"), label, *columns(entry), f"{entry['wss_p99_pa']:.2f}"])
    latex_table(output / "all_sites.tex", "@{}llrrrr@{}",
                ["Model", "Site", "Mean WSS (Pa)", "WSS ratio", "Speed (m/s)", "P99 WSS (Pa)"], rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    data = {model: metrics(args.work, model) for model in MODELS}
    out = args.report / "generated"
    make_tables(out, data)
    (out / "site_metrics.json").write_text(json.dumps(data, indent=2) + "\n")
    for model, entries in data.items():
        print(model, [columns(entries[key]) for key in REGIONS])
