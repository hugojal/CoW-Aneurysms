"""ParaView (pvbatch) 3D views of the wall WSS at the two aneurysm sites, one image per model (no colour bar; site_wss_panels.py adds one shared bar).

Run: "C:/Program Files/ParaView 6.2.0/bin/pvbatch.exe" --force-offscreen-rendering tools/postproc/pv_site_wss.py
Input: models/<M>/4_results/paraview/<M>_wall_*.vtp (cell array WSS, Pa), results/comparison/velocity/angles_<M>_reach3.json,
       results/comparison/flow/sac_frame.json. Same cameras as pv_site_video.py:
 d1 (left ICA): H1, H2 at the left ICA end; D1_R, D1_A at the D1 aneurysm, sac side-on (sac_frame.json), identical for R and A.
 d2 (right MCA split): H1, H2 at the split; D2_R, D2_A at the D2 aneurysm, identical for R and A.
Colour: WSS 0-16 Pa, yellow-orange-red (matplotlib YlOrRd, as the whole-CoW maps), cell values interpolated to points for shading.
Writes results/comparison/flow/site_wss/wss3d_<site>_<M>.png (900 x 900, white background).
"""
import os, json, math, glob
from paraview.simple import *

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/"
OUT = ROOT + "results/comparison/flow/site_wss/"; os.makedirs(OUT, exist_ok=True)
ANG = ROOT + "results/comparison/velocity/"; FR = json.load(open(ROOT + "results/comparison/flow/sac_frame.json"))
CFG = {"d1": ("ICA terminus L", ["H1", "H2", "D1_R", "D1_A"], 0.0075), "d2": ("MCA bifurcation R", ["H1", "H2", "D2_R", "D2_A"], 0.0085)}
WMAX = 16.0
# matplotlib YlOrRd at 9 stops (value fraction, r, g, b)
YLORRD = [(0.0, 1.0, 1.0, 0.8), (0.125, 1.0, 0.929, 0.627), (0.25, 0.996, 0.851, 0.463), (0.375, 0.996, 0.698, 0.298), (0.5, 0.992, 0.553, 0.235),
          (0.625, 0.988, 0.306, 0.165), (0.75, 0.890, 0.102, 0.110), (0.875, 0.741, 0.0, 0.149), (1.0, 0.502, 0.0, 0.149)]
unit = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]
cross = lambda a, b: [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def frame(site, b, m):
    A = json.load(open(ANG + f"angles_{m.replace('_A', '_R')}_reach3.json"))["bifurcations"][b]
    bp = [x * 1e-3 for x in A["point_mm"]]; dirs = A["directions"]; back = unit(dirs["parent_back"])
    dk = [k for k in dirs if k != "parent_back"]; n = unit(cross(unit(dirs[dk[0]]), unit(dirs[dk[1]])))
    up = unit([-x for x in back]); up = unit([u - sum(a * c for a, c in zip(up, n)) * c for u, c in zip(up, n)]); shift = 0.2
    if m[:2] == {"d1": "D1", "d2": "D2"}[site]:
        S = FR["sac"][m[:2] + "_A"]; n = S["normal"]; up = S["e2_dome"]; bp = S["centre_m"]; shift = 0.4
    return bp, n, up, shift


for site, (b, models, scale) in CFG.items():
    for m in models:
        bp, n, up, shift = frame(site, b, m)
        f = sorted(glob.glob(ROOT + f"models/{m}/4_results/paraview/{m}_wall_*.vtp"))[-1]
        w = XMLPolyDataReader(FileName=[f])
        cl = Clip(Input=w); cl.ClipType = "Sphere"; cl.ClipType.Center = bp; cl.ClipType.Radius = 1.3 * scale; cl.Invert = 1
        sm = SurfaceNormals(Input=ExtractSurface(Input=CellDatatoPointData(Input=cl)))
        v = CreateView("RenderView"); v.ViewSize = [900, 900]; v.Background = [1, 1, 1]; v.UseColorPaletteForBackground = 0; v.OrientationAxesVisibility = 0
        d = Show(sm, v); ColorBy(d, ("POINTS", "WSS")); d.Specular = 0.1; d.Ambient = 0.25; d.Diffuse = 0.8
        lut = GetColorTransferFunction("WSS"); lut.RGBPoints = [x for s in YLORRD for x in (s[0] * WMAX, s[1], s[2], s[3])]
        lut.ColorSpace = "RGB"; lut.AutomaticRescaleRangeMode = "Never"; d.SetScalarBarVisibility(v, False)
        Render(v)
        foc = [p - shift * scale * u for p, u in zip(bp, up)]
        c = v.GetActiveCamera(); c.SetFocalPoint(foc); c.SetPosition([f_ + 0.3 * k for f_, k in zip(foc, n)]); c.SetViewUp(up)
        v.CameraParallelProjection = 1; v.CameraParallelScale = scale * 0.95
        Render(v); SaveScreenshot(OUT + f"wss3d_{site}_{m}.png", v, ImageResolution=[900, 900], TransparentBackground=0)
        print("saved", site, m, flush=True); Delete(v)
        for s_ in list(GetSources().values()): Delete(s_)
print("done")
