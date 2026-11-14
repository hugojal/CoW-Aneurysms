# 4_check_cut.py  -- NOMES PER MIRAR, no canvia cap fitxer.
# Mostra: la malla ABANS dels talls (gris transparent, fantasma),
#         la malla DESPRES dels talls (blanca) i
#         els extrems de les centerlines (boles vermelles).
# Si veus "fantasma" gris on hi hauria d'haver vas blanc, aquell tros s'ha tallat de mes.
import os, vtk
BASE = os.path.dirname(os.path.abspath(__file__))
BEFORE = os.path.join(BASE, "2_remeshed_regenerated_candidate.vtp")
AFTER  = os.path.join(BASE, "3_cut_open_regenerated_candidate.stl")
CL     = os.path.join(BASE, "1_centerlines_regenerated_candidate.vtp")

def rd_vtp(p):
    r = vtk.vtkXMLPolyDataReader(); r.SetFileName(p); r.Update(); return r.GetOutput()
def rd_stl(p):
    r = vtk.vtkSTLReader(); r.SetFileName(p); r.Update(); return r.GetOutput()
def actor(pd, color, opacity):
    m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); m.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(m)
    a.GetProperty().SetColor(*color); a.GetProperty().SetOpacity(opacity)
    return a

before, after, cl = rd_vtp(BEFORE), rd_stl(AFTER), rd_vtp(CL)
print("Abans :", before.GetNumberOfCells(), "triangles")
print("Despres:", after.GetNumberOfCells(), "triangles")

ren = vtk.vtkRenderer(); ren.SetBackground(0.1, 0.1, 0.12)
ren.AddActor(actor(before, (0.6, 0.6, 0.65), 0.25))   # fantasma gris
ren.AddActor(actor(after,  (1.0, 1.0, 1.0), 1.0))     # resultat blanc

# boles vermelles als extrems de les centerlines
ids = vtk.vtkIdList(); lines = cl.GetLines(); lines.InitTraversal()
while lines.GetNextCell(ids):
    n = ids.GetNumberOfIds()
    for pid in (ids.GetId(0), ids.GetId(n - 1)):
        s = vtk.vtkSphereSource(); s.SetCenter(cl.GetPoint(pid)); s.SetRadius(0.6)
        s.SetThetaResolution(16); s.SetPhiResolution(16)
        m = vtk.vtkPolyDataMapper(); m.SetInputConnection(s.GetOutputPort())
        a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(1, 0.2, 0.2)
        ren.AddActor(a)

win = vtk.vtkRenderWindow(); win.AddRenderer(ren); win.SetSize(1200, 850)
it = vtk.vtkRenderWindowInteractor(); it.SetRenderWindow(win)
it.SetInteractorStyle(vtk.vtkInteractorStyleTrackballCamera())
win.Render(); it.Start()
