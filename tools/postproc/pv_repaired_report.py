"""Render repaired-run report panels with ParaView 6.2 pvbatch.

Usage: pvbatch --force-offscreen-rendering pv_repaired_report.py WORK_DIR
WORK_DIR holds Fluent's EnSight velocity files, paired WSS walls and seed points.
"""

import json
import sys
from pathlib import Path

from paraview.simple import (Clip, ColorBy, CreateView, Delete, EnSightReader, ExtractSurface, GetColorTransferFunction,
                             Hide, MergeBlocks, Render, SaveScreenshot, Show, StreamTracerWithCustomSource,
                             SurfaceNormals, Triangulate, Tube, XMLPolyDataReader, _DisableFirstRenderCameraReset)


REPO = Path(__file__).resolve().parents[2]
WORK = Path(sys.argv[1]).resolve()
FRAME = json.loads((REPO / "results/comparison/flow/sac_frame.json").read_text())
MODELS = ("H1", "H2", "D1_A", "D1_R", "D2_A", "D2_R")
PALETTES = {
    "Velocity": ("30123b", "4675ed", "1bcfd4", "61fc6c", "a6fb3a", "e1dd37", "fea534", "ed5923", "b91c01", "7a0403"),
    "WSS": ("440154", "3b528b", "21918c", "5ec962", "d8e219"),
}
SITE_COLORS = ("176a9b", "b54130", "7c4696", "0e875b", "af7610")
_DisableFirstRenderCameraReset()


def view(size):
    display = CreateView("RenderView")
    display.ViewSize = size
    display.UseColorPaletteForBackground = 0
    display.Background = [1, 1, 1]
    display.OrientationAxesVisibility = 0
    display.CameraParallelProjection = 1
    return display


def camera(display, center, look, up, scale):
    display.CameraFocalPoint = center
    display.CameraPosition = [c - 0.5 * n for c, n in zip(center, look)]
    display.CameraViewUp = up
    display.CameraParallelScale = scale


def colour(rep, array, association, maximum, component=None):
    ColorBy(rep, (association, array) if component is None else (association, array, component))
    lut = GetColorTransferFunction(array)
    colours = PALETTES[array]
    lut.RGBPoints = [value for i, hex_rgb in enumerate(colours)
                     for value in (maximum * i / (len(colours) - 1),
                                   *(int(hex_rgb[j:j + 2], 16) / 255 for j in (0, 2, 4)))]
    lut.ColorSpace = "RGB"
    lut.RescaleTransferFunction(0.0, maximum)
    lut.AutomaticRescaleRangeMode = "Never"


def streamline(volume, seeds, length, direction, radius):
    tracer = StreamTracerWithCustomSource(Input=volume, SeedSource=seeds)
    tracer.Vectors = ["POINTS", "Velocity"]
    tracer.IntegrationDirection = direction
    tracer.MaximumStreamlineLength = length
    tubes = Tube(Input=tracer)
    tubes.Radius = radius
    tubes.NumberofSides = 8
    return tracer, tubes


def clip_at(source, center, radius):
    result = Clip(Input=source)
    result.ClipType = "Sphere"
    result.ClipType.Center = center
    result.ClipType.Radius = radius
    result.Invert = 1
    return result


def save(display, name):
    Render(display)
    SaveScreenshot(str(WORK / name), display, ImageResolution=display.ViewSize)
    print(f"Rendered {name}", flush=True)


def data(model):
    velocity = EnSightReader(CaseFileName=str(WORK / f"{model}.case"))
    volume = MergeBlocks(Input=velocity)
    volume.UpdatePipeline()
    assert volume.GetDataInformation().GetNumberOfCells() > 400000, model
    wall = XMLPolyDataReader(FileName=[str(WORK / f"{model}-wall.vtp")])
    return velocity, volume, wall


def overview(model, volume, wall):
    display = view([720, 650])
    seeds = XMLPolyDataReader(FileName=[str(WORK / f"{model}-inlet-seeds.vtp")])
    tracer, tubes = streamline(volume, seeds, 0.50, "FORWARD", 0.00009)
    tracer.UpdatePipeline()
    assert tracer.GetDataInformation().GetNumberOfCells() > 0, model
    surface = Show(wall, display)
    ColorBy(surface, None)
    surface.DiffuseColor = [0.78, 0.78, 0.80]
    surface.Opacity = 0.18
    colour(Show(tubes, display), "Velocity", "POINTS", 0.8, "Magnitude")
    bounds = volume.GetDataInformation().GetBounds()
    center = [(bounds[i] + bounds[i + 1]) / 2 for i in (0, 2, 4)]
    span_x, span_y = bounds[1] - bounds[0], bounds[3] - bounds[2]
    scale = 0.57 * max(span_y, span_x / (720 / 650))
    camera(display, center, [0, 0, 1], [0, -1, 0], scale)
    save(display, f"overview-{model}.png")
    Hide(tubes, display)
    surface.Opacity = 1.0
    colour(surface, "WSS", "CELLS", 25)
    save(display, f"whole-wss-{model}.png")
    Delete(display)
    for item in (tubes, tracer, seeds):
        Delete(item)


def regional_paths(model, volume, wall):
    display = view([720, 650])
    surface = Show(wall, display)
    ColorBy(surface, None)
    surface.DiffuseColor = [0.74, 0.77, 0.79]
    surface.Opacity = 0.28
    traces = []
    for index, color in enumerate(SITE_COLORS):
        seeds = XMLPolyDataReader(FileName=[str(WORK / f"{model}-site-{index}.vtp")])
        tracer, tubes = streamline(volume, seeds, 0.018, "BOTH", 0.00008)
        tracer.UpdatePipeline()
        assert tracer.GetDataInformation().GetNumberOfCells() > 0, (model, index)
        rep = Show(tubes, display)
        rep.ColorArrayName = ["POINTS", ""]
        rep.DiffuseColor = [int(color[j:j + 2], 16) / 255 for j in (0, 2, 4)]
        traces.append((tubes, tracer, seeds))
    bounds = volume.GetDataInformation().GetBounds()
    center = [(bounds[i] + bounds[i + 1]) / 2 for i in (0, 2, 4)]
    scale = 0.54 * max(bounds[3] - bounds[2], (bounds[1] - bounds[0]) / (720 / 650))
    camera(display, center, [0, 0, 1], [0, -1, 0], scale)
    save(display, f"regional-path-{model}.png")
    Delete(display)
    for trace in traces:
        for item in trace:
            Delete(item)


def site(model, volume, wall):
    pair = model[:2]
    frame = FRAME["sac"][pair + "_A"]
    center = frame["neck_centre_m"]
    radius = max(0.0058, 2.45 * frame["radius_m"])
    near_wall = clip_at(wall, center, radius)
    seeds = XMLPolyDataReader(FileName=[str(WORK / f"{pair}-site-seeds.vtp")])
    tracer, tubes = streamline(volume, seeds, 0.035, "BOTH", 0.000034)
    near_tubes = clip_at(tubes, center, radius)
    near_tubes.UpdatePipeline()
    assert near_tubes.GetDataInformation().GetNumberOfCells() > 0, model
    for mode in ("wss", "flow"):
        display = view([640, 490])
        rep = Show(near_wall, display)
        colour(rep, "WSS", "CELLS", 25)
        rep.Opacity = 0.88 if mode == "wss" else 0.24
        if mode == "flow":
            colour(Show(near_tubes, display), "Velocity", "POINTS", 0.8, "Magnitude")
        camera(display, center, frame["normal"], frame["e2_dome"], 1.10 * radius)
        save(display, f"site-{mode}-{model}.png")
        Delete(display)
    display = view([640, 490])
    rep = Show(near_wall, display)
    ColorBy(rep, None)
    rep.DiffuseColor = [0.73, 0.30, 0.25] if model.endswith("_A") else [0.25, 0.51, 0.69]
    camera(display, center, frame["normal"], frame["e2_dome"], 1.10 * radius)
    save(display, f"geometry-{model}.png")
    Delete(display)
    for item in (near_tubes, tubes, tracer, seeds, near_wall):
        Delete(item)


def sac_closeup(model, volume, wall):
    pair = model[:2]
    frame = FRAME["sac"][pair + "_A"]
    center, up, radius = frame["centre_m"], frame["e2_dome"], frame["radius_m"]
    focal = [c - 0.45 * radius * u for c, u in zip(center, up)]
    near_wall = clip_at(wall, center, 2.6 * radius)
    extract = ExtractSurface(Input=near_wall)
    triangles = Triangulate(Input=extract)
    smooth = SurfaceNormals(Input=triangles)
    smooth.FeatureAngle = 60
    seeds = XMLPolyDataReader(FileName=[str(WORK / f"{pair}-site-seeds.vtp")])
    tracer, tubes = streamline(volume, seeds, 0.03, "BOTH", 0.000035)
    local_tubes = clip_at(tubes, center, 2.6 * radius)
    display = view([680, 560])
    surface = Show(smooth, display)
    ColorBy(surface, None)
    surface.DiffuseColor = [0.78, 0.78, 0.80]
    surface.Opacity = 0.2
    colour(Show(local_tubes, display), "Velocity", "POINTS", 0.6, "Magnitude")
    camera(display, focal, frame["normal"], up, 2.45 * radius)
    save(display, f"sac-velocity-{model}.png")
    for item in (display, local_tubes, tubes, tracer, seeds, smooth, triangles, extract, near_wall):
        Delete(item)


for model in MODELS:
    reader, volume, wall = data(model)
    overview(model, volume, wall)
    regional_paths(model, volume, wall)
    if model.startswith("D"):
        site(model, volume, wall)
        sac_closeup(model, volume, wall)
    for proxy in (wall, volume, reader):
        Delete(proxy)
