import vtk
from vmtk import vmtkscripts

# ----------------- I/O -----------------
SURF_DIR       = "C:/Users/natal/cow/clean_seg"      # donde está el STL (tu antiguo INPUT_DIR)
CENTERLINE_DIR = "C:/Users/natal/cow/centerlines"    # donde está el .vtp limpio (tu antiguo OUTPUT_DIR)
OUT_DIR        = "C:/Users/natal/cow/surface_mesh"   # carpeta nueva para la malla remallada
FILENAME_N = "patient57"

INPUT_FILENAME = "topcow_mr_"+FILENAME_N+"_binary.stl"
CL_FILENAME = "topcow_mr_"+FILENAME_N+".vtp"
OUT_FILENAME = "topcow_mr_"+FILENAME_N+".vtp"

SURF_IN     = f"{SURF_DIR}/{INPUT_FILENAME}"
CL_IN       = f"{CENTERLINE_DIR}/{CL_FILENAME}"
SURF_OUT    = f"{OUT_DIR}/{OUT_FILENAME}"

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

# ----------------- zero-shrink smoothing (windowed-sinc/Taubin) -----------------
sm = vmtkscripts.vmtkSurfaceSmoothing()
sm.Surface = remeshed
sm.SmoothingMethod = 'taubin'         # zero area/volume shrink
sm.PassBand = 0.1                     # 0.05–0.2 typical; lower = stronger smoothing
sm.NumberOfIterations = 30
sm.FeatureEdgeSmoothing = 1
sm.FeatureAngle = 50.0                # preserve edges sharper than this
sm.BoundarySmoothing = 0
sm.NonManifoldSmoothing = 1
sm.Execute()
smoothed = sm.Surface

# ----------------- write -----------------

cd = smoothed.GetCellData()
while cd.GetNumberOfArrays():
    cd.RemoveArray(0)

w = vtk.vtkXMLPolyDataWriter()
w.SetFileName(SURF_OUT)
w.SetInputData(smoothed)
w.Write()

print(f"Done: {SURF_OUT}")
