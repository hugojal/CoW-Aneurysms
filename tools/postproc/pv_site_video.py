"""ParaView (pvbatch) frames of the flow hitting the aneurysm sites, in the healthy, R and A models (assembled into a video by site_video_encode.py).

Run: "C:/Program Files/ParaView 6.2.0/bin/pvbatch.exe" --force-offscreen-rendering tools/postproc/pv_site_video.py [site] [n_frames]
site: d1 (left ICA end, D1 site: the D1 sac lies on the ICA 11 mm before the bifurcation; models H1, H2, D1_R, D1_A) | d2 (right MCA split; H1, H2, D2_R, D2_A) | all.
Seeds: ParaView point cloud (sphere of radius 0.8 x parent radius) 2.5 mm upstream of the bifurcation point in the parent artery
(results/comparison/velocity/angles_<M>_reach3.json), traced forward with the stream tracer on the exported node velocity.
Animation: a pulse of particles is released every PERIOD (25 ms); each frame shows the stretch of every streamline whose travel time
lies 0-6 ms behind a pulse front (moving streaks, tubes coloured by speed) over the full streamlines drawn faint. The frames cover one
period, so the encoded video loops seamlessly (25 ms of flow per 2.5 s of video at 20 fps, 100x slower). Steady flow, so this is how
fluid particles released together would move, not a pulsatile cycle.
View: healthy models along the normal of the bifurcation plane (parent artery from below); D1/D2 at their own site along the sac-frame
normal with the dome up (sac_frame.py), identical for R and A; same zoom in all models of a site.
Writes results/comparison/flow/video/frames/<site>/<model>/f_###.png.
"""
import os, sys, json, math
from paraview.simple import *

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/"
VOL = ROOT + "results/comparison/flow/volume/"; ANG = ROOT + "results/comparison/velocity/"
SITE = sys.argv[1] if len(sys.argv) > 1 else "all"; NF = int(sys.argv[2]) if len(sys.argv) > 2 else 90
CFG = {"d1": ("ICA terminus L", ["H1", "H2", "D1_R", "D1_A"], 0.0075, 0.15), "d2": ("MCA bifurcation R", ["H1", "H2", "D2_R", "D2_A"], 0.0085, 0.12)}
TITLE = {"D1_A": "D1 with aneurysm", "D1_R": "D1 aneurysm removed", "D2_A": "D2 with aneurysm", "D2_R": "D2 aneurysm removed", "H1": "H1 healthy", "H2": "H2 healthy"}
VMAX = 0.6; STREAK = 0.006; PERIOD = 0.025
FR = json.load(open(ROOT + "results/comparison/flow/sac_frame.json"))
unit = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]
cross = lambda a, b: [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def open_flow(m):
    """the model's velocity field: the per-model ParaView file in git (models/<M>/4_results/paraview/), else the local EnSight export"""
    import glob
    f = sorted(glob.glob(ROOT + f"models/{m}/4_results/paraview/{m}_flow-volume_*.vtu"))
    return MergeBlocks(Input=XMLUnstructuredGridReader(FileName=[f[-1]]) if f else EnSightReader(CaseFileName=VOL + f"{m}.case"))

def render_model(site, b, m, scale, tmax):
    out = ROOT + f"results/comparison/flow/video/frames/{site}/{m}/"; os.makedirs(out, exist_ok=True)
    A = json.load(open(ANG + f"angles_{m.replace('_A', '_R')}_reach3.json"))["bifurcations"][b]   # A uses its R frame: same seeds and camera
    bp = [x * 1e-3 for x in A["point_mm"]]; dirs = A["directions"]; back = unit(dirs["parent_back"])
    dk = [k for k in dirs if k != "parent_back"]; d1, d2 = unit(dirs[dk[0]]), unit(dirs[dk[1]])
    n = unit(cross(d1, d2)); up = unit([-x for x in back]); up = unit([u - sum(a * c for a, c in zip(up, n)) * c for u, c in zip(up, n)])
    rp = A["diameters_mm"]["parent"] * 0.5e-3; both = False
    seed_c = [p + 2.5e-3 * q for p, q in zip(bp, back)]
    if m[:2] == {"d1": "D1", "d2": "D2"}[site]:
        # patient at its own site: the sac is not at the bifurcation point (D1: 11 mm before the left ICA end, on the ICA; D2: 4 mm), so seed
        # 3 mm upstream of the aneurysm neck along the parent flow and centre the view on the sac, seen side-on (sac_frame.json); same for R and A
        S = FR["sac"][m[:2] + "_A"]; n = S["normal"]; up = S["e2_dome"]
        seed_c = S["neck_centre_m"]; bp = S["centre_m"]; both = True   # seeds at the neck, traced both ways (the pulse phase uses travel time, so it stays continuous)
    fl = open_flow(m)
    v = CreateView("RenderView"); v.ViewSize = [800, 800]; v.Background = [1, 1, 1]; v.UseColorPaletteForBackground = 0; v.OrientationAxesVisibility = 0
    w = ExtractSurface(Input=fl); w = Clip(Input=w); w.ClipType = "Sphere"; w.ClipType.Center = bp; w.ClipType.Radius = 1.6 * scale; w.Invert = 1
    w = SurfaceNormals(Input=Triangulate(Input=ExtractSurface(Input=w)))
    dw = Show(w, v); dw.ColorArrayName = ["POINTS", ""]; dw.DiffuseColor = [0.78, 0.78, 0.80]; dw.Opacity = 0.18
    ps = PointSource(Center=seed_c, Radius=(1.0 if both else 0.8) * rp, NumberOfPoints=700 if both else 500)
    st = StreamTracerWithCustomSource(Input=fl, SeedSource=ps); st.Vectors = ["POINTS", "Velocity"]; st.IntegrationDirection = "BOTH" if both else "FORWARD"
    st.MaximumStreamlineLength = 0.06
    faint = Show(st, v); ColorBy(faint, ("POINTS", "Velocity", "Magnitude")); faint.Opacity = 0.08; faint.LineWidth = 1.0
    ph = PythonCalculator(Input=st); ph.ArrayName = "phase"                    # (t - travel time) mod PERIOD: one pulse released every PERIOD
    hi = Clip(Input=ph); hi.ClipType = "Scalar"; hi.Scalars = ["POINTS", "phase"]; hi.Value = STREAK; hi.Invert = 1   # keep phase <= streak
    tb = Tube(Input=ExtractSurface(Input=hi)); tb.Radius = 0.00007; tb.NumberofSides = 8
    ds = Show(tb, v); ColorBy(ds, ("POINTS", "Velocity", "Magnitude"))
    lut = GetColorTransferFunction("Velocity"); lut.VectorMode = "Magnitude"; lut.ApplyPreset("Turbo", True); lut.RescaleTransferFunction(0.0, VMAX); lut.AutomaticRescaleRangeMode = "Never"
    sb = GetScalarBar(lut, v); sb.Title = "Velocity magnitude (m/s)"; sb.ComponentTitle = ""; sb.TitleColor = sb.LabelColor = [0, 0, 0]
    sb.TitleFontFamily = sb.LabelFontFamily = "Times"; sb.TitleFontSize = 26; sb.LabelFontSize = 24; sb.Orientation = "Horizontal"; sb.WindowLocation = "Any Location"
    sb.Position = [0.16, 0.03]; sb.ScalarBarLength = 0.68; sb.ScalarBarThickness = 18; sb.AutomaticLabelFormat = 0; sb.LabelFormat = sb.RangeLabelFormat = "{:.1f}"
    sb.UseCustomLabels = 1; sb.CustomLabels = [0.0, 0.3, 0.6]; sb.AddRangeLabels = 0; sb.Visibility = 1
    t = Text(Text=TITLE[m]); dt = Show(t, v); dt.Color = [0, 0, 0]; dt.FontFamily = "Times"; dt.FontSize = 30; dt.WindowLocation = "Upper Right Corner"
    tt = Text(Text=""); dtt = Show(tt, v); dtt.Color = [0.3, 0.3, 0.3]; dtt.FontFamily = "Times"; dtt.FontSize = 22; dtt.WindowLocation = "Upper Left Corner"
    Render(v)
    foc = [p - (0.4 if both else 0.2) * scale * u for p, u in zip(bp, up)]
    c = v.GetActiveCamera(); c.SetFocalPoint(foc); c.SetPosition([f + 0.3 * k for f, k in zip(foc, n)]); c.SetViewUp(up); v.CameraParallelProjection = 1; v.CameraParallelScale = scale
    for i in range(NF):
        tc = PERIOD * i / NF
        ph.Expression = f"numpy.mod({tc} - inputs[0].PointData['IntegrationTime'], {PERIOD})"; tt.Text = f"pulse every {PERIOD * 1000:.0f} ms, shown 100x slower"
        Render(v); SaveScreenshot(out + f"f_{i:03d}.png", v, ImageResolution=[800, 800], TransparentBackground=0)
    print("frames", site, m, flush=True); Delete(v)
    for s_ in list(GetSources().values()): Delete(s_)


for site, (b, models, scale, tmax) in CFG.items():
    if SITE not in ("all", site): continue
    for m in models: render_model(site, b, m, scale, tmax)
print("done")
