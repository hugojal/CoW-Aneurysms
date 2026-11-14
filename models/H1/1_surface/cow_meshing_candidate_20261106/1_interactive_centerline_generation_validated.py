# cow_centerlines_guided_picker_with_flags.py
# Guided endpoint picking with anatomy flags, then vmtkCenterlines.

import vtk
from vmtk import vmtkscripts

import os
import json
import math
BASE = os.path.dirname(os.path.abspath(__file__))  # carpeta on hi ha aquest script

INPUT_SURFACE       = os.path.join(BASE, "CoW_patient_68years.stl")   # la teva segmentacio
OUT_CENTERLINES_VTP = os.path.join(BASE, "1_centerlines_regenerated_candidate.vtp")
OUT_ENDPOINTS_JSON = os.path.join(BASE, "1_centerlines_regenerated_candidate_endpoints.json")
MIN_PICK_DISTANCE_MM = 5.0
MIN_PATH_LENGTH_MM = 5.0
if os.path.exists(OUT_CENTERLINES_VTP) or os.path.exists(OUT_ENDPOINTS_JSON):
    raise FileExistsError("Centerline candidate output already exists; rename it with a new date before rerunning.")

# Guided order (one click per item)
VASC_ORDER = [
    "RICA", "LICA", "BA", "RMCA", "LMCA", "RACA", "LACA", "RPCA", "LPCA"
]

# Flag defaults (toggle in the viewer)
FLAGS = {
    "ACOMM_PRESENT": True,   # key '1'
    "RPCOMM_PRESENT": True,  # key '2'
    "LPCOMM_PRESENT": True,  # key '3'
}

# Colors per label (nice to have)
COLOR_MAP = {
    "RICA": (0.90, 0.25, 0.20),
    "LICA": (0.20, 0.60, 0.95),
    "RMCA": (0.95, 0.70, 0.15),
    "LMCA": (0.25, 0.85, 0.55),
    "RACA": (0.85, 0.40, 0.85),
    "LACA": (0.50, 0.50, 1.00),
    "RPCA": (0.30, 0.85, 0.85),
    "LPCA": (0.80, 0.55, 0.25),
    "BA":   (0.90, 0.90, 0.20),
}

# ---------- helpers ----------
def triangulate(poly):
    tf = vtk.vtkTriangleFilter()
    tf.SetInputData(poly)
    tf.Update()
    return tf.GetOutput()

def make_text(x, y, size=18, color=(1,1,1), opacity=0.95):
    t = vtk.vtkTextActor()
    t.GetTextProperty().SetFontSize(size)
    t.GetTextProperty().SetColor(*color)
    t.GetTextProperty().SetOpacity(opacity)
    t.SetDisplayPosition(x, y)
    return t

def add_sphere(renderer, center, radius=0.9, color=(1,1,0)):
    s = vtk.vtkSphereSource()
    s.SetCenter(center)
    s.SetRadius(radius)
    s.SetThetaResolution(20)
    s.SetPhiResolution(20)
    m = vtk.vtkPolyDataMapper()
    m.SetInputConnection(s.GetOutputPort())
    a = vtk.vtkActor()
    a.SetMapper(m)
    a.GetProperty().SetOpacity(0.95)
    a.GetProperty().SetColor(*color)
    renderer.AddActor(a)
    return a

# ---------- load surface ----------
reader = vtk.vtkSTLReader()
reader.SetFileName(INPUT_SURFACE)
reader.Update()
surface = triangulate(reader.GetOutput())

# ---------- renderer ----------
mapper = vtk.vtkPolyDataMapper()
mapper.SetInputData(surface)
actor = vtk.vtkActor()
actor.SetMapper(mapper)

renderer = vtk.vtkRenderer()
renderer.AddActor(actor)
renderer.SetBackground(0.1, 0.1, 0.12)

renwin = vtk.vtkRenderWindow()
renwin.AddRenderer(renderer)
renwin.SetSize(1200, 850)

iren = vtk.vtkRenderWindowInteractor()
iren.SetRenderWindow(renwin)
style = vtk.vtkInteractorStyleTrackballCamera()
iren.SetInteractorStyle(style)

picker = vtk.vtkPointPicker()
picker.SetTolerance(0.01)
iren.SetPicker(picker)

# ---------- picking state ----------
picked = {}              # name -> {"pid": int, "pos": [x,y,z], "actor": vtkActor}
markers_stack = []       # names in pick order for undo
pick_idx = 0

# HUD
prompt_text = make_text(10, 10, size=20, color=(1,1,1))
status_text = make_text(10, 42, size=16, color=(0.8,0.9,1.0), opacity=0.85)
flags_text  = make_text(10, 70, size=16, color=(0.9,0.9,0.6), opacity=0.9)
help_text   = make_text(10, 100, size=14, color=(0.9,0.9,0.9), opacity=0.7)

help_text.SetInput(
    "Left-click: pick | n: skip this vessel | Backspace: undo | c: clear | p: print IDs | "
    "1: ACOMM | 2: RPCOMM | 3: LPCOMM | q/Enter: finish"
)

renderer.AddActor2D(prompt_text)
renderer.AddActor2D(status_text)
renderer.AddActor2D(flags_text)
renderer.AddActor2D(help_text)

def flags_str():
    return f"Flags  [1]ACOMM={int(FLAGS['ACOMM_PRESENT'])}  [2]RPCOMM={int(FLAGS['RPCOMM_PRESENT'])}  [3]LPCOMM={int(FLAGS['LPCOMM_PRESENT'])}"

def update_hud():
    if pick_idx < len(VASC_ORDER):
        need = VASC_ORDER[pick_idx]
        prompt_text.SetInput(f"Click endpoint: {need}")
    else:
        prompt_text.SetInput("All endpoints picked. Press Enter/q to finish, or Backspace to undo.")
    done = ", ".join([f"{k}:{picked[k]['pid']}" for k in VASC_ORDER if k in picked])
    status_text.SetInput(f"Collected ({len(picked)}/{len(VASC_ORDER)}): {done}")
    flags_text.SetInput(flags_str())
    renwin.Render()

def on_left_click(obj, evt):
    global pick_idx
    if pick_idx >= len(VASC_ORDER):
        obj.OnLeftButtonDown()
        return
    x, y = iren.GetEventPosition()
    if picker.Pick(x, y, 0, renderer):
        pid = picker.GetPointId()
        if pid != -1:
            pos = [0.0, 0.0, 0.0]
            surface.GetPoint(pid, pos)
            too_close = [(name, math.dist(pos, record["pos"])) for name, record in picked.items()]
            too_close = [(name, distance) for name, distance in too_close if distance < MIN_PICK_DISTANCE_MM]
            if too_close:
                name, distance = min(too_close, key=lambda item: item[1])
                print(f"Rejected {VASC_ORDER[pick_idx]}: only {distance:.2f} mm from {name}; pick the distal end of the intended vessel.")
                update_hud()
                obj.OnLeftButtonDown()
                return
            name = VASC_ORDER[pick_idx]
            color = COLOR_MAP.get(name, (1,1,0))
            a = add_sphere(renderer, pos, radius=0.9, color=color)
            picked[name] = {"pid": int(pid), "pos": pos, "actor": a}
            markers_stack.append(name)
            pick_idx += 1
            print(f"[{len(picked)}/{len(VASC_ORDER)}] {name}  -> ID={pid}  @ ({pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f})")
            update_hud()
    obj.OnLeftButtonDown()

def on_key(obj, evt):
    global pick_idx
    k = iren.GetKeySym().lower()

    if k in ('q', 'return'):
        iren.TerminateApp()

    elif k == 'n':
        # saltar el vas actual (si no existeix al teu model)
        if pick_idx < len(VASC_ORDER):
            print(f"Skipped: {VASC_ORDER[pick_idx]}")
            pick_idx += 1
            update_hud()

    elif k == 'backspace':
        if markers_stack:
            last = markers_stack.pop()
            renderer.RemoveActor(picked[last]["actor"])
            del picked[last]
            pick_idx = VASC_ORDER.index(last)
            print(f"Undid: {last}")
            update_hud()

    elif k == 'c':
        while markers_stack:
            nm = markers_stack.pop()
            renderer.RemoveActor(picked[nm]["actor"])
        picked.clear()
        pick_idx = 0
        print("Cleared all picks.")
        update_hud()

    elif k == 'p':
        if picked:
            print("Current picks:")
            for nm in VASC_ORDER:
                if nm in picked:
                    print(f"  {nm}: {picked[nm]['pid']}")
        else:
            print("No picks yet.")

    elif k == '1':
        FLAGS["ACOMM_PRESENT"] = not FLAGS["ACOMM_PRESENT"]
        print(f"ACOMM_PRESENT = {FLAGS['ACOMM_PRESENT']}")
        update_hud()

    elif k == '2':
        FLAGS["RPCOMM_PRESENT"] = not FLAGS["RPCOMM_PRESENT"]
        print(f"RPCOMM_PRESENT = {FLAGS['RPCOMM_PRESENT']}")
        update_hud()

    elif k == '3':
        FLAGS["LPCOMM_PRESENT"] = not FLAGS["LPCOMM_PRESENT"]
        print(f"LPCOMM_PRESENT = {FLAGS['LPCOMM_PRESENT']}")
        update_hud()

    obj.OnKeyPress()

style.AddObserver("LeftButtonPressEvent", on_left_click)
style.AddObserver("KeyPressEvent", on_key)

renwin.Render()
update_hud()
iren.Start()

# ---------- build pairs and run centerlines ----------
if not picked:
    print("No endpoints selected. Exiting.")
    raise SystemExit

def have(name):
    return name in picked

pairs = []

# always drive to ipsilateral ACA and MCA from ICA
if have("RICA") and have("RMCA"):
    pairs.append(("RICA", "RMCA"))
if have("LICA") and have("LMCA"):
    pairs.append(("LICA", "LMCA"))
if have("RICA") and have("RACA"):
    pairs.append(("RICA", "RACA"))
if have("LICA") and have("LACA"):
    pairs.append(("LICA", "LACA"))

# if ACOMM present, add a cross-ACA path that forces traversal of ACOMM
if FLAGS["ACOMM_PRESENT"] and have("RACA") and have("LACA"):
    pairs.append(("RACA", "LACA"))

# posterior supply paths from PComms or the single basilar inlet
if FLAGS["RPCOMM_PRESENT"] and have("RICA") and have("RPCA"):
    pairs.append(("RICA", "RPCA"))
if have("BA") and have("RPCA"):
    pairs.append(("BA", "RPCA"))

if FLAGS["LPCOMM_PRESENT"] and have("LICA") and have("LPCA"):
    pairs.append(("LICA", "LPCA"))
if have("BA") and have("LPCA"):
    pairs.append(("BA", "LPCA"))

if not pairs:
    print("No valid pairs could be formed. Exiting.")
    raise SystemExit

print("Using labeled pairs:")
for i, (source_name, target_name) in enumerate(pairs, 1):
    print(f"  [{i}] {source_name} -> {target_name}")

with open(OUT_ENDPOINTS_JSON, "w", encoding="utf-8") as f:
    json.dump({name: {"point_id": record["pid"], "position_mm": record["pos"]}
               for name, record in picked.items()}, f, indent=2)

append = vtk.vtkAppendPolyData()
for i, (source_name, target_name) in enumerate(pairs, 1):
    cl = vmtkscripts.vmtkCenterlines()
    cl.Surface = surface
    cl.SeedSelectorName = 'idlist'
    cl.SourceIds = [int(picked[source_name]["pid"])]
    cl.TargetIds = [int(picked[target_name]["pid"])]
    cl.AppendEndPoints = 1
    print(f"[{i}/{len(pairs)}] Centerline {source_name} -> {target_name}")
    cl.Execute()
    line_data = cl.Centerlines
    path_lengths = []
    path_ids = vtk.vtkIdList()
    line_cells = line_data.GetLines()
    line_cells.InitTraversal()
    while line_cells.GetNextCell(path_ids):
        points = [line_data.GetPoint(path_ids.GetId(j)) for j in range(path_ids.GetNumberOfIds())]
        length = sum(math.dist(points[j], points[j + 1]) for j in range(len(points) - 1))
        path_lengths.append(length)
    longest = max(path_lengths, default=0.0)
    print(f"    path length {longest:.2f} mm")
    if longest < MIN_PATH_LENGTH_MM:
        raise RuntimeError(f"Invalid centerline {source_name}->{target_name}: {longest:.2f} mm. Re-pick its endpoints; minimum is {MIN_PATH_LENGTH_MM:.1f} mm.")
    append.AddInputData(line_data)

append.Update()
clean = vtk.vtkCleanPolyData()
clean.SetInputData(append.GetOutput())
clean.Update()

writer = vtk.vtkXMLPolyDataWriter()
writer.SetFileName(OUT_CENTERLINES_VTP)
writer.SetInputData(clean.GetOutput())
writer.Write()

print(f"Done: {OUT_CENTERLINES_VTP}")
