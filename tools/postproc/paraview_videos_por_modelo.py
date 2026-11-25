"""Videos y capturas de ParaView, una carpeta por modelo (H1, H2, D1_A, D1_R, D2_A, D2_R).

Como lanzarlo
  - En ParaView (GUI): View -> Python Shell -> "Run Script" -> elegir este archivo.
  - O por consola: "C:/Program Files/ParaView 6.2.0/bin/pvbatch.exe" --force-offscreen-rendering tools/postproc/paraview_videos_por_modelo.py [MODELO ...]
  Para hacer solo algunos modelos en la GUI, cambia la lista MODELOS de abajo.

Lee los archivos ya exportados de Fluent (no hace falta Fluent ni los .cas.h5/.dat.h5):
  models/<M>/4_results/paraview/<M>_flow-volume_*.vtu   volumen, punto 'Velocity' (m/s)
  models/<M>/4_results/paraview/<M>_wall_*.vtp          pared, celda 'WSS' (Pa) y 'Pressure' (Pa)
y los marcos de referencia ya calculados por el grupo (results/comparison/flow/sac_frame.json y velocity/angles_*_reach3.json),
para que todos los modelos de una misma zona se vean desde el mismo sitio y con la misma escala de colores.

Zonas ("sitios"):
  d1 = ICA izquierda (aneurisma de D1: en la ICA, unos 11 mm antes de su final). D1_A, D1_R, y H1/H2 en su final de ICA izquierda.
  d2 = bifurcacion de la MCA derecha (aneurisma de D2).                            D2_A, D2_R, y H1/H2 en esa bifurcacion.
  D1_R/D2_R usan exactamente las mismas semillas y la misma camara que su modelo A.

Escribe en results/paraview_videos_y_capturas/<M>/:
  capturas/<M>_01_WSS_pared_global.png            WSS en toda la pared (0-16 Pa, misma escala que el informe)
  capturas/<M>_02_streamlines_global.png          lineas de corriente desde las 3 entradas (0-0.8 m/s)
  capturas/<M>_<sitio>_03_streamlines_zona.png    lineas de corriente en la zona del aneurisma (0-0.6 m/s)
  capturas/<M>_<sitio>_04_corte_velocidad.png     plano de corte por la zona, velocidad + flechas
  capturas/<M>_<sitio>_05_WSS_zona.png            WSS en la pared de la zona (0-16 Pa)
  video/<M>_<sitio>_flujo.(mp4|avi)               particulas soltadas cada 25 ms, 100 veces mas lento, en bucle
  video/frames_<sitio>/f_###.png                  los fotogramas del video
  <M>_resumen.txt                                 valores en la zona (WSS, velocidad, flujo lento)
y results/paraview_videos_y_capturas/resumen_todos.csv con una fila por modelo y sitio.

Flujo estacionario: el video muestra como se transportan particulas soltadas a la vez, no un latido.
"""
import os, sys, json, math, glob, subprocess, shutil
from paraview.simple import *

# ---------------------------------------------------------------- ajustes
MODELOS = ["H1", "H2", "D1_R", "D1_A", "D2_R", "D2_A"]
N_FRAMES = 60          # fotogramas por bucle (25 ms de flujo)
BUCLES = 3             # veces que se repite el bucle en el video
FPS = 20
RES = 900              # tamano de las imagenes (px)
VMAX_GLOBAL = 0.8; VMAX_ZONA = 0.6; WSS_MAX = 16.0
PERIOD = 0.025; STREAK = 0.006
R_ZONA = 0.004         # radio (m) de la esfera donde se miden los valores de la zona

try:
    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/"
except NameError:      # "Run Script" de la GUI puede no definir __file__
    ROOT = os.getcwd().replace("\\", "/") + "/"
if not os.path.isdir(ROOT + "models"):
    ROOT = os.path.expanduser("~/Documents/UNIVERSITAT/CoW-Aneurysms/").replace("\\", "/")
if len(sys.argv) > 1 and all(a in MODELOS for a in sys.argv[1:]):
    MODELOS = sys.argv[1:]
OUT = ROOT + "results/paraview_videos_y_capturas/"
FR = json.load(open(ROOT + "results/comparison/flow/sac_frame.json"))
ANG = ROOT + "results/comparison/velocity/"
SITIOS = {"d1": ("ICA terminus L", 0.0075, "left ICA (D1 aneurysm site)"),
          "d2": ("MCA bifurcation R", 0.0085, "right MCA bifurcation (D2 aneurysm site)")}
SITIOS_DE = {"H1": ["d1", "d2"], "H2": ["d1", "d2"], "D1_A": ["d1"], "D1_R": ["d1"], "D2_A": ["d2"], "D2_R": ["d2"]}
TITULO = {"D1_A": "D1 with aneurysm", "D1_R": "D1 without aneurysm (reconstructed)", "D2_A": "D2 with aneurysm",
          "D2_R": "D2 without aneurysm (reconstructed)", "H1": "H1 healthy", "H2": "H2 healthy"}

unit = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]
cross = lambda a, b: [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
dist2 = lambda p, q: sum((a - b) ** 2 for a, b in zip(p, q))


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- ayudas de ParaView
def vista():
    v = CreateView("RenderView"); v.ViewSize = [RES, RES]; v.Background = [1, 1, 1]
    try: v.UseColorPaletteForBackground = 0
    except Exception: pass
    v.OrientationAxesVisibility = 0
    try:                                               # en la GUI: una pestana propia del mismo tamano que la imagen (si no, los textos salen escalados)
        lay = CreateLayout("tmp"); AssignViewToLayout(view=v, layout=lay, hint=0); lay.SetSize(RES, RES); LAYS[v] = lay
    except Exception:
        try: AssignViewToLayout(v)
        except Exception: pass
    return v


LAYS = {}


def cerrar(v):
    lay = LAYS.pop(v, None); Delete(v)
    if lay is not None:
        try: RemoveLayout(lay)
        except Exception: pass


def barra(lut, v, titulo, etiquetas, fmt):
    sb = GetScalarBar(lut, v); sb.Title = titulo; sb.ComponentTitle = ""
    sb.TitleColor = sb.LabelColor = [0, 0, 0]; sb.TitleFontFamily = sb.LabelFontFamily = "Times"
    sb.TitleFontSize = 28; sb.LabelFontSize = 26; sb.Orientation = "Horizontal"; sb.WindowLocation = "Any Location"
    sb.Position = [0.16, 0.03]; sb.ScalarBarLength = 0.68; sb.ScalarBarThickness = 18
    sb.AutomaticLabelFormat = 0; sb.LabelFormat = sb.RangeLabelFormat = fmt
    sb.UseCustomLabels = 1; sb.CustomLabels = etiquetas; sb.AddRangeLabels = 0; sb.Visibility = 1


def color_velocidad(d, v, vmax):
    ColorBy(d, ("POINTS", "Velocity", "Magnitude")); lut = GetColorTransferFunction("Velocity"); lut.VectorMode = "Magnitude"
    lut.ApplyPreset("Turbo", True); lut.RescaleTransferFunction(0.0, vmax); lut.AutomaticRescaleRangeMode = "Never"
    barra(lut, v, "Velocity (m/s)", [0.0, vmax / 2, vmax], "{:.1f}" if vmax >= 0.6 else "{:.2f}")


def color_wss(d, v):
    ColorBy(d, ("POINTS", "WSS")); lut = GetColorTransferFunction("WSS")
    lut.ApplyPreset("Turbo", True); lut.RescaleTransferFunction(0.0, WSS_MAX); lut.AutomaticRescaleRangeMode = "Never"
    barra(lut, v, "WSS (Pa)", [0.0, WSS_MAX / 2, WSS_MAX], "{:.0f}")


def texto(v, t, donde="Upper Right Corner", tam=30, col=(0, 0, 0)):
    s = Text(Text=t); d = Show(s, v); d.Color = list(col); d.FontFamily = "Times"; d.FontSize = tam; d.WindowLocation = donde
    return s


def pared_gris(src, v, op=0.18, esfera=None):
    w = ExtractSurface(Input=src)
    if esfera:
        w = Clip(Input=w); w.ClipType = "Sphere"; w.ClipType.Center = esfera[0]; w.ClipType.Radius = esfera[1]; w.Invert = 1
        w = ExtractSurface(Input=w)
    w = SurfaceNormals(Input=Triangulate(Input=w)); w.FeatureAngle = 60
    d = Show(w, v); d.ColorArrayName = ["POINTS", ""]; d.DiffuseColor = [0.78, 0.78, 0.80]; d.Opacity = op; d.Specular = 0.2
    return d


def camara(v, foco, normal, arriba, escala):
    Render(v); c = v.GetActiveCamera()
    c.SetFocalPoint(foco); c.SetPosition([f + 0.3 * k for f, k in zip(foco, normal)]); c.SetViewUp(arriba)
    v.CameraParallelProjection = 1; v.CameraParallelScale = escala


def foto(v, ruta):
    Render(v); SaveScreenshot(ruta, v, ImageResolution=[RES, RES], TransparentBackground=0, FontScaling="Do not scale fonts"); log("   guardada", os.path.basename(ruta))


def borrar_nuevos(antes):
    """borra solo lo que ha creado este script (no toca lo que ya tenias abierto)"""
    for _ in range(4):                                 # varias pasadas: primero los filtros, luego los lectores
        for s in list(GetSources().values())[::-1]:
            if s in antes: continue
            try: Delete(s)
            except Exception: pass


# ---------------------------------------------------------------- geometria de cada zona
def marco_zona(m, sitio):
    """centro de la zona, semillas, direccion de vista y escala; igual que tools/postproc/pv_site_video.py"""
    b, escala, _ = SITIOS[sitio]
    A = json.load(open(ANG + f"angles_{m.replace('_A', '_R')}_reach3.json"))["bifurcations"][b]
    bp = [x * 1e-3 for x in A["point_mm"]]; dirs = A["directions"]; back = unit(dirs["parent_back"])
    dk = [k for k in dirs if k != "parent_back"]; d1, d2 = unit(dirs[dk[0]]), unit(dirs[dk[1]])
    n = unit(cross(d1, d2)); up = unit([-x for x in back]); up = unit([u - sum(a * c for a, c in zip(up, n)) * c for u, c in zip(up, n)])
    rp = A["diameters_mm"]["parent"] * 0.5e-3
    semilla = [p + 2.5e-3 * q for p, q in zip(bp, back)]; ambos = False; rsemilla = 0.8 * rp; nsem = 500
    if m[:2] == sitio.upper():                         # paciente en su propio aneurisma: vista del saco (A y R igual)
        S = FR["sac"][m[:2] + "_A"]; n = S["normal"]; up = S["e2_dome"]
        semilla = S["neck_centre_m"]; bp = S["centre_m"]; ambos = True; rsemilla = rp; nsem = 700
    return dict(centro=bp, normal=n, arriba=up, escala=escala, semilla=semilla, rsemilla=rsemilla, nsem=nsem, ambos=ambos)


# ---------------------------------------------------------------- capturas globales
def globales(m, vol, wall, dcap):
    vol.UpdatePipeline(); b = vol.GetDataInformation().GetBounds()
    cen = [0.5 * (b[0] + b[1]), 0.5 * (b[2] + b[3]), 0.5 * (b[4] + b[5])]; span = max(b[1] - b[0], b[3] - b[2])
    foco = [cen[0], cen[1] + 0.06 * span, cen[2]]
    # WSS en toda la pared
    v = vista(); cp = CellDatatoPointData(Input=wall); d = Show(cp, v); color_wss(d, v); texto(v, TITULO[m])
    camara(v, foco, [0, 0, -1], [0, -1, 0], 0.62 * span); foto(v, dcap + f"{m}_01_WSS_pared_global.png"); cerrar(v)
    # lineas de corriente desde las entradas
    v = vista()
    seeds = [PointSource(Center=s["seed_centre_m"], Radius=0.8 * s["radius_m"], NumberOfPoints=220) for s in FR["inlets"][m]]
    st = StreamTracerWithCustomSource(Input=vol, SeedSource=AppendDatasets(Input=seeds)); st.Vectors = ["POINTS", "Velocity"]
    st.IntegrationDirection = "FORWARD"; st.MaximumStreamlineLength = 0.5
    tb = Tube(Input=st); tb.Radius = 0.00009; tb.NumberofSides = 8
    pared_gris(vol, v, 0.18); d = Show(tb, v); color_velocidad(d, v, VMAX_GLOBAL); texto(v, TITULO[m])
    camara(v, foco, [0, 0, -1], [0, -1, 0], 0.62 * span); foto(v, dcap + f"{m}_02_streamlines_global.png"); cerrar(v)


# ---------------------------------------------------------------- capturas y video de la zona
def zona(m, sitio, vol, wall, dcap, dvid):
    Z = marco_zona(m, sitio); c, n, up, esc = Z["centro"], Z["normal"], Z["arriba"], Z["escala"]
    foco = [p - (0.4 if Z["ambos"] else 0.2) * esc * u for p, u in zip(c, up)]
    etiqueta = f"{TITULO[m]}\n{SITIOS[sitio][2]}"

    ps = PointSource(Center=Z["semilla"], Radius=Z["rsemilla"], NumberOfPoints=Z["nsem"])
    st = StreamTracerWithCustomSource(Input=vol, SeedSource=ps); st.Vectors = ["POINTS", "Velocity"]
    st.IntegrationDirection = "BOTH" if Z["ambos"] else "FORWARD"; st.MaximumStreamlineLength = 0.06

    # 03 lineas de corriente
    v = vista(); pared_gris(vol, v, 0.18, (c, 1.6 * esc))
    tb = Tube(Input=st); tb.Radius = 0.00005; tb.NumberofSides = 8; d = Show(tb, v); color_velocidad(d, v, VMAX_ZONA)
    texto(v, etiqueta, "Upper Center", 24); camara(v, foco, n, up, esc); foto(v, dcap + f"{m}_{sitio}_03_streamlines_zona.png"); cerrar(v)

    # 04 corte con velocidad y flechas
    v = vista(); pared_gris(vol, v, 0.15, (c, 1.6 * esc))
    sl = Slice(Input=vol); sl.SliceType = "Plane"; sl.SliceType.Origin = c; sl.SliceType.Normal = n
    cl = Clip(Input=sl); cl.ClipType = "Sphere"; cl.ClipType.Center = c; cl.ClipType.Radius = 1.2 * esc; cl.Invert = 1
    cl.UpdatePipeline(); npts = cl.GetDataInformation().GetNumberOfPoints()
    if npts > 0:                                       # flechas: una de cada N puntos (~300 flechas); sin puntos no se dibujan
        g = Glyph(Input=cl, GlyphType="Arrow"); g.OrientationArray = ["POINTS", "Velocity"]; g.ScaleArray = ["POINTS", "No scale array"]
        g.ScaleFactor = 0.045 * esc; g.GlyphMode = "Every Nth Point"; g.Stride = max(1, npts // 300)
        dg = Show(g, v); dg.ColorArrayName = ["POINTS", ""]; dg.DiffuseColor = dg.AmbientColor = [0.05, 0.05, 0.05]
    else:
        log("   aviso: el plano de corte no corta el vaso en", m, sitio)
    d = Show(cl, v); color_velocidad(d, v, VMAX_ZONA)
    texto(v, etiqueta + " - cutting plane", "Upper Center", 24); camara(v, foco, n, up, esc); foto(v, dcap + f"{m}_{sitio}_04_corte_velocidad.png"); cerrar(v)

    # 05 WSS en la pared de la zona
    v = vista()
    wc = Clip(Input=CellDatatoPointData(Input=wall)); wc.ClipType = "Sphere"; wc.ClipType.Center = c; wc.ClipType.Radius = 1.6 * esc; wc.Invert = 1
    d = Show(wc, v); color_wss(d, v); texto(v, etiqueta, "Upper Center", 24)
    camara(v, foco, n, up, esc); foto(v, dcap + f"{m}_{sitio}_05_WSS_zona.png"); cerrar(v)

    # video: estelas de particulas soltadas cada PERIOD
    dfr = dvid + f"frames_{sitio}/"; shutil.rmtree(dfr, ignore_errors=True); os.makedirs(dfr, exist_ok=True)
    v = vista(); pared_gris(vol, v, 0.18, (c, 1.6 * esc))
    fa = Show(st, v); ColorBy(fa, ("POINTS", "Velocity", "Magnitude")); fa.Opacity = 0.08; fa.LineWidth = 1.0
    ph = PythonCalculator(Input=st); ph.ArrayName = "phase"
    hi = Clip(Input=ph); hi.ClipType = "Scalar"; hi.Scalars = ["POINTS", "phase"]; hi.Value = STREAK; hi.Invert = 1
    tb = Tube(Input=ExtractSurface(Input=hi)); tb.Radius = 0.00007; tb.NumberofSides = 8
    d = Show(tb, v); color_velocidad(d, v, VMAX_ZONA)
    texto(v, etiqueta + "\n(particles released every 25 ms, slowed down 100x)", "Upper Center", 22)
    camara(v, foco, n, up, esc)
    for i in range(N_FRAMES):
        tc = PERIOD * i / N_FRAMES
        ph.Expression = f"numpy.mod({tc} - inputs[0].PointData['IntegrationTime'], {PERIOD})"
        Render(v); SaveScreenshot(dfr + f"f_{i:03d}.png", v, ImageResolution=[RES, RES], TransparentBackground=0, FontScaling="Do not scale fonts")
    cerrar(v); log("   fotogramas", sitio, N_FRAMES)
    video = codificar(dfr, dvid + f"{m}_{sitio}_flujo")
    return Z, video


def codificar(dfr, base):
    """mp4 con ffmpeg si esta instalado; si no, avi con los escritores de VTK que trae ParaView; si no, quedan los PNG"""
    frames = sorted(glob.glob(dfr + "f_*.png"))
    ff = shutil.which("ffmpeg")
    if ff:
        lst = dfr + "lista.txt"
        with open(lst, "w") as f:
            for _ in range(BUCLES):
                for p in frames: f.write(f"file '{p}'\nduration {1.0 / FPS}\n")
        r = subprocess.run([ff, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", base + ".mp4"],
                           capture_output=True)
        if r.returncode == 0: log("   video", base + ".mp4"); return base + ".mp4"
    from vtkmodules.vtkIOImage import vtkPNGReader
    for mod, cls in (("vtkmodules.vtkIOFFMPEG", "vtkFFMPEGWriter"), ("vtkmodules.vtkIOMovie", "vtkAVIWriter"), ("vtkmodules.vtkIOMovie", "vtkOggTheoraWriter")):
        try:
            W = getattr(__import__(mod, fromlist=[cls]), cls)
        except Exception:
            continue
        ext = ".ogv" if "Ogg" in cls else ".avi"
        try:
            rd = vtkPNGReader(); w = W(); w.SetInputConnection(rd.GetOutputPort()); w.SetFileName(base + ext)
            try: w.SetRate(FPS)
            except Exception: pass
            for f_, a_ in (("SetQuality", 2), ("SetCompression", True), ("SetBitRate", 6000000), ("SetBitRateTolerance", 600000)):
                try: getattr(w, f_)(a_)
                except Exception: pass
            rd.SetFileName(frames[0]); rd.Update(); w.Start()
            for _ in range(BUCLES):
                for p in frames:
                    rd.SetFileName(p); rd.Modified(); rd.Update(); w.Write()
            w.End(); log("   video", base + ext); return base + ext
        except Exception as e:
            log("   no se pudo con", cls, e)
    log("   sin codificador de video: quedan los fotogramas en", dfr); return dfr


# ---------------------------------------------------------------- valores numericos de la zona
def valores(vol, wall, centro):
    from paraview import servermanager as sm
    from vtkmodules.numpy_interface import dataset_adapter as dsa
    import numpy as np
    W = dsa.WrapDataObject(sm.Fetch(CellCenters(Input=wall)))
    p = np.asarray(W.Points); wss = np.asarray(W.PointData["WSS"])
    dentro = np.sum((p - np.asarray(centro)) ** 2, axis=1) < R_ZONA ** 2
    V = dsa.WrapDataObject(sm.Fetch(vol)); pv = np.asarray(V.Points); vel = np.linalg.norm(np.asarray(V.PointData["Velocity"]), axis=1)
    dv = np.sum((pv - np.asarray(centro)) ** 2, axis=1) < R_ZONA ** 2
    r = dict(wss_medio_pared_Pa=float(wss.mean()), wss_zona_medio_Pa=float(wss[dentro].mean()) if dentro.any() else float("nan"),
             wss_zona_p99_Pa=float(np.percentile(wss[dentro], 99)) if dentro.any() else float("nan"),
             wss_zona_min_Pa=float(wss[dentro].min()) if dentro.any() else float("nan"),
             vel_max_modelo_m_s=float(vel.max()), vel_zona_media_m_s=float(vel[dv].mean()) if dv.any() else float("nan"),
             vel_zona_max_m_s=float(vel[dv].max()) if dv.any() else float("nan"),
             pct_nodos_lentos_zona=float(100 * np.mean(vel[dv] < 0.05)) if dv.any() else float("nan"))
    return r


# ---------------------------------------------------------------- bucle principal
os.makedirs(OUT, exist_ok=True); filas = []
csv = OUT + "resumen_todos.csv"
for m in MODELOS:
    log(f"== {m}"); antes = set(GetSources().values())
    dm = OUT + m + "/"; dcap = dm + "capturas/"; dvid = dm + "video/"
    os.makedirs(dcap, exist_ok=True); os.makedirs(dvid, exist_ok=True)
    pv = ROOT + f"models/{m}/4_results/paraview/"
    fv = sorted(glob.glob(pv + f"{m}_flow-volume_*.vtu")); fw = sorted(glob.glob(pv + f"{m}_wall_*.vtp"))
    if not fv or not fw:
        log("   faltan archivos en", pv); continue
    vol = XMLUnstructuredGridReader(FileName=[fv[-1]])
    wall = XMLPolyDataReader(FileName=[fw[-1]])
    globales(m, vol, wall, dcap)
    txt = [f"{TITULO[m]} ({m})", f"volumen: {os.path.basename(fv[-1])}", f"pared:   {os.path.basename(fw[-1])}", ""]
    for sitio in SITIOS_DE[m]:
        Z, video = zona(m, sitio, vol, wall, dcap, dvid)
        r = valores(vol, wall, Z["centro"])
        txt += [f"Zona {sitio}: {SITIOS[sitio][2]}", f"  centro (m): {[round(x, 5) for x in Z['centro']]}, esfera de radio {R_ZONA * 1000:.0f} mm",
                f"  video: {os.path.basename(video)}"] + [f"  {k}: {v:.3f}" for k, v in r.items()] + [""]
        filas.append([m, sitio] + [f"{v:.4f}" for v in r.values()]); claves = list(r)
    open(dm + f"{m}_resumen.txt", "w", encoding="utf-8").write("\n".join(txt))
    borrar_nuevos(antes)
    if filas:   # se reescribe tras cada modelo para no perder nada si se corta
        prev = []
        if os.path.exists(csv):
            prev = [l.rstrip("\n").split(",") for l in open(csv, encoding="utf-8").readlines()[1:]]
        hechos = {(f[0], f[1]) for f in filas}; prev = [p for p in prev if (p[0], p[1]) not in hechos]
        with open(csv, "w", encoding="utf-8") as f:
            f.write(",".join(["modelo", "sitio"] + claves) + "\n")
            for fila in prev + filas: f.write(",".join(fila) + "\n")
log("TERMINADO. Resultados en", OUT)
