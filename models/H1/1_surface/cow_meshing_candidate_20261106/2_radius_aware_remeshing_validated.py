import json, vtk
from vmtk import vmtkscripts

# ----------------- I/O -----------------

import os
BASE = os.path.dirname(os.path.abspath(__file__))  # carpeta on hi ha aquest script

SURF_IN  = os.path.join(BASE, "CoW_patient_68years.stl")  # la teva segmentacio
CL_IN    = os.path.join(BASE, "1_centerlines_regenerated_candidate.vtp")
SURF_OUT = os.path.join(BASE, "2_remeshed_regenerated_candidate.vtp")
QC_OUT   = os.path.join(BASE, "2_remeshed_regenerated_candidate_qc.json")

# ----------------- helpers -----------------
def read_surface(path):
    if path.lower().endswith(".stl"):
        r = vtk.vtkSTLReader()
    elif path.lower().endswith(".vtp"):
        r = vtk.vtkXMLPolyDataReader()
    else:
        raise ValueError("Surface must be .stl or .vtp")
    r.SetFileName(path); r.Update()
    return r.GetOutput()

def read_polydata(path):
    r = vtk.vtkXMLPolyDataReader()
    r.SetFileName(path); r.Update()
    return r.GetOutput()

def triangle_and_clean(poly):
    tri = vtk.vtkTriangleFilter(); tri.SetInputData(poly); tri.Update()
    cln = vtk.vtkCleanPolyData(); cln.SetInputData(tri.GetOutput()); cln.Update()
    return cln.GetOutput()

# nearest centerline point id for a 3D point
def make_point_locator(poly):
    loc = vtk.vtkPointLocator()
    loc.SetDataSet(poly)
    loc.BuildLocator()
    return loc

# ----------------- load -----------------
surface = triangle_and_clean(read_surface(SURF_IN))
centerlines = read_polydata(CL_IN)

# ensure centerline radii exist (MaximumInscribedSphereRadius)
cla = vmtkscripts.vmtkCenterlineAttributes()
cla.Centerlines = centerlines
cla.Execute()
centerlines = cla.Centerlines

# build locator on centerline points
cl_locator = make_point_locator(centerlines)
cl_pointdata = centerlines.GetPointData()
radius_array = cl_pointdata.GetArray("MaximumInscribedSphereRadius")
if radius_array is None:
    raise RuntimeError("Centerlines do not carry 'MaximumInscribedSphereRadius'.")

# ----------------- map per-vertex target edge length from local radius -----------------
# TargetEdgeLength = clamp(k * radius, min_h, max_h)
k = 0.45          # ~0.4–0.6 works well; smaller = denser mesh
min_h = 0.25      # mm (or whatever units your model uses)
max_h = 1.00

surf_pts = surface.GetPoints()
npts = surf_pts.GetNumberOfPoints()

target_edge = vtk.vtkDoubleArray()
target_edge.SetName("TargetEdgeLength")
target_edge.SetNumberOfComponents(1)
target_edge.SetNumberOfTuples(npts)

# also keep the mapped radius for debugging/QC
mapped_radius = vtk.vtkDoubleArray()
mapped_radius.SetName("MappedRadius")
mapped_radius.SetNumberOfComponents(1)
mapped_radius.SetNumberOfTuples(npts)

for pid in range(npts):
    x, y, z = surf_pts.GetPoint(pid)
    cl_id = cl_locator.FindClosestPoint((x, y, z))
    r = float(radius_array.GetTuple1(cl_id))
    h = max(min_h, min(max_h, k * r))
    target_edge.SetTuple1(pid, h)
    mapped_radius.SetTuple1(pid, r)

surface.GetPointData().AddArray(target_edge)
surface.GetPointData().AddArray(mapped_radius)

# ----------------- radius-aware remeshing -----------------
rm = vmtkscripts.vmtkSurfaceRemeshing()
rm.Surface = surface
rm.ElementSizeMode = 'edgelengtharray'                 # <- drive by array
rm.TargetEdgeLengthArrayName = "TargetEdgeLength"
rm.MinEdgeLength = min_h
rm.MaxEdgeLength = max_h
rm.NumberOfIterations = 5                              # a few passes
rm.Relaxation = 0.1
rm.Projection = 1                                      # keep on original surface
rm.Execute()
remeshed = rm.Surface

# Keep the projected remesh without a post-remesh smoothing pass. The supplied
# 30-pass smoothing created non-manifold edges and a 3.4% volume loss.
tri = vtk.vtkTriangleFilter(); tri.SetInputData(remeshed); tri.Update()
clean = vtk.vtkCleanPolyData(); clean.SetInputData(tri.GetOutput()); clean.Update()
geom = vtk.vtkPolyData()
geom.SetPoints(clean.GetOutput().GetPoints())
geom.SetPolys(clean.GetOutput().GetPolys())
print(f"Malla final: {geom.GetNumberOfPoints()} punts, {geom.GetNumberOfCells()} triangles")

def edge_count(mesh, kind):
    edges = vtk.vtkFeatureEdges()
    edges.SetInputData(mesh)
    edges.FeatureEdgesOff(); edges.ManifoldEdgesOff()
    edges.BoundaryEdgesOff(); edges.NonManifoldEdgesOff()
    getattr(edges, kind + "EdgesOn")()
    edges.Update()
    return edges.GetOutput().GetNumberOfCells()

boundary_edges = edge_count(geom, "Boundary")
nonmanifold_edges = edge_count(geom, "NonManifold")
def volume(mesh):
    mass = vtk.vtkMassProperties(); mass.SetInputData(mesh); mass.Update()
    return float(mass.GetVolume())

source_volume = volume(surface)
remesh_volume = volume(geom)
volume_change_percent = 100.0 * (remesh_volume / source_volume - 1.0)
report = {
    "input": os.path.basename(SURF_IN), "centerlines": os.path.basename(CL_IN),
    "points": geom.GetNumberOfPoints(), "triangles": geom.GetNumberOfCells(),
    "boundary_edges": boundary_edges, "nonmanifold_edges": nonmanifold_edges,
    "source_volume_mm3": source_volume, "remesh_volume_mm3": remesh_volume,
    "volume_change_percent": volume_change_percent,
    "post_remesh_smoothing": False,
}
with open(QC_OUT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
if boundary_edges or nonmanifold_edges:
    raise RuntimeError(f"Remesh failed topology check: {report}")
if abs(volume_change_percent) > 1.0:
    raise RuntimeError(f"Remesh changed volume by more than 1%: {report}")
if os.path.exists(SURF_OUT):
    raise FileExistsError(f"Refusing to overwrite {SURF_OUT}; choose a new dated output name.")

w = vtk.vtkXMLPolyDataWriter()
w.SetFileName(SURF_OUT)
w.SetInputData(geom)
w.Write()

# comprovem que el fitxer es pot tornar a llegir
chk = read_polydata(SURF_OUT)
if chk.GetNumberOfPoints() == 0:
    raise RuntimeError("El fitxer de sortida no es pot llegir (0 punts).")

print(f"Done: {SURF_OUT}")
