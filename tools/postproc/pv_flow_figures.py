"""ParaView (pvbatch) figures of the flow: streamtubes of the six models and close-ups of the two aneurysm sacs (with and without the sac).

Run (after export_volume_field.py and sac_frame.py):
"C:/Program Files/ParaView 6.2.0/bin/pvbatch.exe" --force-offscreen-rendering tools/postproc/pv_flow_figures.py [overview|sac|all] [tag]
Style as DRT_LAAO_Case3/4_postprocessing/pv_figures.py: white background, wall = translucent grey surface of the fluid volume,
streamtubes coloured by velocity magnitude (Turbo), horizontal Times colour bar.
 overview: seeds = random points in a sphere of 0.8 R one millimetre inside each inlet (N_SEED per inlet), ParaView stream tracer forward.
           Top view (same orientation as fig_flow_paths: x to the right, -y up), one common colour range.
 sac:      D1_A, D1_R, D2_A, D2_R. Camera looks along the sac-frame normal (the plane holding the parent-artery flow direction and the
           neck-to-dome axis), dome up; the R model uses the frame of its A model, so A and R are seen from the same place.
           streamlines: seeds in a sphere of 1.3x the sac radius around the sac centre, traced both ways.
           vectors: slice through the sac centre with that normal, clipped to 2.2x the sac radius, coloured by speed, with black arrows (unit length).
Writes results/comparison/flow/pv/pv_*_<tag>.png.
"""
import os, sys, json, math
from paraview.simple import *

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/"
VOL = ROOT + "results/comparison/flow/volume/"; OUT = ROOT + "results/comparison/flow/pv/"; os.makedirs(OUT, exist_ok=True)
WHICH = sys.argv[1] if len(sys.argv) > 1 else "all"; TAG = sys.argv[2] if len(sys.argv) > 2 else "20261117"
FR = json.load(open(ROOT + "results/comparison/flow/sac_frame.json"))
N_SEED = int(os.environ.get("PV_NSEED", "220")); VMAX = float(os.environ.get("PV_VMAX", "0.8")); VMAX_SAC = float(os.environ.get("PV_VMAX_SAC", "0.6"))
TITLE = {"D1_A": "D1 with aneurysm", "D1_R": "D1 aneurysm removed", "D2_A": "D2 with aneurysm", "D2_R": "D2 aneurysm removed", "H1": "H1 healthy", "H2": "H2 healthy"}


def view(w=1000, h=900):
    v = CreateView("RenderView"); v.ViewSize = [w, h]; v.Background = [1, 1, 1]; v.UseColorPaletteForBackground = 0; v.OrientationAxesVisibility = 0
    return v


def bar(d, v, title, fmt="{:.2f}"):
    lut = GetColorTransferFunction("Velocity"); sb = GetScalarBar(lut, v); sb.Title = title; sb.ComponentTitle = ""
    sb.TitleColor = sb.LabelColor = [0, 0, 0]; sb.TitleFontFamily = sb.LabelFontFamily = "Times"; sb.TitleFontSize = 36; sb.LabelFontSize = 32
    sb.Orientation = "Horizontal"; sb.WindowLocation = "Any Location"; sb.Position = [0.14, 0.03]; sb.ScalarBarLength = 0.72; sb.ScalarBarThickness = 24
    lo, hi = lut.RGBPoints[0], lut.RGBPoints[-4]
    sb.AutomaticLabelFormat = 0; sb.LabelFormat = fmt; sb.RangeLabelFormat = fmt; sb.UseCustomLabels = 1; sb.CustomLabels = [lo, 0.5 * (lo + hi), hi]; sb.AddRangeLabels = 0; sb.Visibility = 1


def speed(d, v, vmax, title="Velocity magnitude (m/s)"):
    ColorBy(d, ("POINTS", "Velocity", "Magnitude")); lut = GetColorTransferFunction("Velocity"); lut.VectorMode = "Magnitude"
    lut.ApplyPreset("Turbo", True); lut.RescaleTransferFunction(0.0, vmax); lut.AutomaticRescaleRangeMode = "Never"; bar(d, v, title)


def label(v, text):
    t = Text(Text=text); dt = Show(t, v); dt.Color = [0, 0, 0]; dt.FontFamily = "Times"; dt.FontSize = 34; dt.WindowLocation = "Upper Center"


def shot(v, name):
    Render(v); SaveScreenshot(OUT + name, v, ImageResolution=v.ViewSize, TransparentBackground=0); print("saved", name, flush=True)


def wall_of(fl, v, op=0.15, sphere=None):
    w = ExtractSurface(Input=fl)
    if sphere:                                   # close-ups: only the wall near the sac (the other vessels hid it)
        w = Clip(Input=w); w.ClipType = "Sphere"; w.ClipType.Center = sphere[0]; w.ClipType.Radius = sphere[1]; w.Invert = 1; w = ExtractSurface(Input=w)
    w = SurfaceNormals(Input=Triangulate(Input=w)); w.FeatureAngle = 60   # smooth shading (the polyhedral faces looked patchy)
    dw = Show(w, v); dw.ColorArrayName = ["POINTS", ""]; dw.DiffuseColor = [0.78, 0.78, 0.80]; dw.Opacity = op; dw.Specular = 0.2
    return dw


def camera(v, focal, look, up, scale):
    Render(v)
    c = v.GetActiveCamera(); c.SetFocalPoint(focal); c.SetPosition([f - 0.3 * l for f, l in zip(focal, look)]); c.SetViewUp(up)
    v.CameraParallelProjection = 1; v.CameraParallelScale = scale


def reader(m):
    """the model's velocity field: the per-model ParaView file in git (models/<M>/4_results/paraview/), else the local EnSight export"""
    import glob
    f = sorted(glob.glob(ROOT + f"models/{m}/4_results/paraview/{m}_flow-volume_*.vtu"))
    return MergeBlocks(Input=XMLUnstructuredGridReader(FileName=[f[-1]]) if f else EnSightReader(CaseFileName=VOL + f"{m}.case"))


if WHICH in ("overview", "all"):
    for m in ("D1_A", "D1_R", "D2_A", "D2_R", "H1", "H2"):
        fl = reader(m); v = view(1000, 1000)
        seeds = [PointSource(Center=s["seed_centre_m"], Radius=0.8 * s["radius_m"], NumberOfPoints=N_SEED) for s in FR["inlets"][m]]
        st = StreamTracerWithCustomSource(Input=fl, SeedSource=AppendDatasets(Input=seeds)); st.Vectors = ["POINTS", "Velocity"]
        st.IntegrationDirection = "FORWARD"; st.MaximumStreamlineLength = 0.5
        tb = Tube(Input=st); tb.Radius = 0.00009; tb.NumberofSides = 8
        wall_of(fl, v, 0.18); ds = Show(tb, v); speed(ds, v, VMAX); label(v, TITLE[m])
        Render(v); b = fl.GetDataInformation().GetBounds(); cen = [0.5 * (b[0] + b[1]), 0.5 * (b[2] + b[3]), 0.5 * (b[4] + b[5])]
        span = max(b[1] - b[0], b[3] - b[2]); camera(v, [cen[0], cen[1] + 0.06 * span, cen[2]], [0, 0, 1], [0, -1, 0], 0.62 * span)
        shot(v, f"pv_streamlines_{m}_{TAG}.png"); Delete(v)

if WHICH in ("sac", "all"):
    for m in ("D1_A", "D1_R", "D2_A", "D2_R"):
        S = FR["sac"][m.replace("_R", "_A")]; c, n, up, rad = S["centre_m"], S["normal"], S["e2_dome"], S["radius_m"]
        foc = [ci - 0.75 * rad * u for ci, u in zip(c, up)]; sc = 2.3 * rad + 0.6e-3; e1 = S["e1_flow"]; box = 2.4 * rad
        fl = reader(m)
        # streamlines around the sac
        v = view(1000, 1000)
        ps = PointSource(Center=c, Radius=1.3 * rad, NumberOfPoints=900)
        st = StreamTracerWithCustomSource(Input=fl, SeedSource=ps); st.Vectors = ["POINTS", "Velocity"]; st.IntegrationDirection = "BOTH"; st.MaximumStreamlineLength = 0.03
        tb = Tube(Input=st); tb.Radius = 0.000035; tb.NumberofSides = 8
        wall_of(fl, v, 0.2, (c, 2.6 * rad)); ds = Show(tb, v); speed(ds, v, VMAX_SAC); label(v, TITLE[m])
        camera(v, foc, n, up, sc); shot(v, f"pv_sac_streamlines_{m}_{TAG}.png"); Delete(v)
        # vectors on the cut plane through the sac
        v = view(1000, 1000)
        sl = Slice(Input=fl); sl.SliceType = "Plane"; sl.SliceType.Origin = c; sl.SliceType.Normal = n
        cl = Clip(Input=sl); cl.ClipType = "Sphere"; cl.ClipType.Center = c; cl.ClipType.Radius = 2.2 * rad; cl.Invert = 1
        # arrows on a regular grid in the plane, showing the in-plane part of the velocity (unit length)
        org = [ci - box * a - box * b for ci, a, b in zip(c, e1, up)]
        pl = Plane(Origin=org, Point1=[o + 2 * box * a for o, a in zip(org, e1)], Point2=[o + 2 * box * b for o, b in zip(org, up)]); pl.XResolution = pl.YResolution = 46
        rs = ResampleWithDataset(SourceDataArrays=fl, DestinationMesh=pl)
        th = Threshold(Input=rs); th.Scalars = ["POINTS", "vtkValidPointMask"]; th.LowerThreshold = 0.5; th.UpperThreshold = 1.5
        nx, ny, nz = n
        ca = Calculator(Input=th); ca.ResultArrayName = "Vplane"
        ca.Function = f"Velocity - (Velocity_X*({nx})+Velocity_Y*({ny})+Velocity_Z*({nz}))*(({nx})*iHat+({ny})*jHat+({nz})*kHat)"
        cg = Clip(Input=ca); cg.ClipType = "Sphere"; cg.ClipType.Center = c; cg.ClipType.Radius = 2.2 * rad; cg.Invert = 1; cg.Crinkleclip = 1
        g = Glyph(Input=cg, GlyphType="Arrow"); g.OrientationArray = ["POINTS", "Vplane"]; g.ScaleArray = ["POINTS", "No scale array"]
        g.ScaleFactor = 2 * box / 46 * 0.9; g.GlyphMode = "All Points"; g.GlyphType.TipRadius = 0.2; g.GlyphType.ShaftRadius = 0.06; g.GlyphType.TipLength = 0.4
        wall_of(fl, v, 0.15, (c, 2.6 * rad)); dsl = Show(cl, v); speed(dsl, v, VMAX_SAC)
        dg = Show(g, v); dg.ColorArrayName = ["POINTS", ""]; dg.DiffuseColor = dg.AmbientColor = [0.05, 0.05, 0.05]
        label(v, TITLE[m] + " - cut plane")
        camera(v, foc, n, up, sc); shot(v, f"pv_sac_vectors_{m}_{TAG}.png"); Delete(v)
print("done", WHICH)
