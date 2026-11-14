# cow_perp_cut_batch_no_caps.py
# Local perpendicular cuts with planar selections ONLY (NO CAPPING).
# HANDLES DISCONNECTED COMPONENTS from the start
# FIXED OFFSET independent of vessel radius
# UPDATED: Cutting plane normal from centerline direction at offset position

import json, math, vtk
from vmtk import vmtkscripts

import os
BASE = os.path.dirname(os.path.abspath(__file__))  # carpeta on hi ha aquest script

SURF_IN = os.path.join(BASE, "2_remeshed_regenerated_candidate.vtp")
CL_IN   = os.path.join(BASE, "1_centerlines_regenerated_candidate.vtp")
OUT_STL = os.path.join(BASE, "3_cut_open_regenerated_candidate.stl")
QC_JSON = os.path.join(BASE, "3_cut_open_regenerated_candidate_qc.json")

# ---------- knobs ----------
FIXED_OFFSET_MM = 3.0        # CONSTANT offset distance in mm (independent of radius)
DEDUP_ENDPOINT_TOL = 0.0     # keep endpoints separate (set small >0 only if you truly want merging)
MIN_LOOP_POINTS    = 4       # permissive
WELD_TOL_SCALE     = 1e-5    # kept for consistency, but not used without capping
RETRY_OFFSETS      = [1.0, 1.5, 2.0]    # multipliers for the fixed offset
TRY_BOTH_NORMALS   = True    # also try flipped plane normal if needed
DEDUP_LOOP_TOL     = 0.6     # dedup loops by centroid distance (model units)
MAX_LOOP_DIST_MM   = 4.0     # NOU: el cercle de tall ha d'estar a menys d'aixo (mm) del punt previst; si no, es descarta
KEEP_AREA_FLOOR    = 0.60    # if kept mesh < 60% of current, invert selection (safety)

# ---------- utils ----------
def tri_clean(pd):
    t=vtk.vtkTriangleFilter(); t.SetInputData(pd); t.Update()
    c=vtk.vtkCleanPolyData();  c.SetInputData(t.GetOutput()); c.Update()
    return c.GetOutput()

def read_surface(path):
    r = vtk.vtkSTLReader() if path.lower().endswith(".stl") else vtk.vtkXMLPolyDataReader()
    r.SetFileName(path); r.Update()
    return tri_clean(r.GetOutput())

def read_polydata(path):
    r=vtk.vtkXMLPolyDataReader(); r.SetFileName(path); r.Update(); return r.GetOutput()

def vnorm(v):
    n=math.sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]) or 1.0
    return [v[0]/n, v[1]/n, v[2]/n]

def add_centerline_radii(cl):
    a=vmtkscripts.vmtkCenterlineAttributes(); a.Centerlines=cl; a.Execute()
    cl2=a.Centerlines
    rad=cl2.GetPointData().GetArray("MaximumInscribedSphereRadius")
    if rad is None: raise RuntimeError("Centerlines missing 'MaximumInscribedSphereRadius'.")
    return cl2, rad

def endpoints_with_inward(cl):
    out=[]; ids=vtk.vtkIdList(); lines=cl.GetLines(); lines.InitTraversal()
    while lines.GetNextCell(ids):
        n=ids.GetNumberOfIds()
        if n<2: continue
        a,b=ids.GetId(0),ids.GetId(1); pa,pb=cl.GetPoint(a),cl.GetPoint(b)
        z,y=ids.GetId(n-1),ids.GetId(n-2); pz,py=cl.GetPoint(z),cl.GetPoint(y)
        out.append({'pid':a,'pos':pa,'inward':vnorm([pb[i]-pa[i] for i in range(3)])})
        out.append({'pid':z,'pos':pz,'inward':vnorm([py[i]-pz[i] for i in range(3)])})
    return out

def dedup_endpoints(ends, tol):
    if tol <= 0: return ends[:]
    uniq=[]
    for e in ends:
        if all((e['pos'][0]-o['pos'][0])**2+(e['pos'][1]-o['pos'][1])**2+(e['pos'][2]-o['pos'][2])**2>tol*tol for o in uniq):
            uniq.append(e)
    return uniq

def cut_loops(pd, plane):
    cut=vtk.vtkCutter(); cut.SetInputData(pd); cut.SetCutFunction(plane); cut.Update()
    st=vtk.vtkStripper(); st.SetInputData(cut.GetOutput()); st.Update()
    return st.GetOutput()

def pick_nearest_closed_loop(lines_pd, target, min_pts=4):
    cells=lines_pd.GetLines(); pts=lines_pd.GetPoints()
    if not cells or not pts or pts.GetNumberOfPoints()==0: return None, None
    idl=vtk.vtkIdList(); best=None; best_d2=1e99; best_centroid=None
    cells.InitTraversal()
    while cells.GetNextCell(idl):
        n=idl.GetNumberOfIds()
        if n < max(4, min_pts): continue
        p0=pts.GetPoint(idl.GetId(0)); pL=pts.GetPoint(idl.GetId(n-1))
        if (p0[0]-pL[0])**2+(p0[1]-pL[1])**2+(p0[2]-pL[2])**2 > 1e-10: continue
        cx=cy=cz=0.0
        for k in range(n-1):
            x=pts.GetPoint(idl.GetId(k)); cx+=x[0]; cy+=x[1]; cz+=x[2]
        m=n-1; cx/=m; cy/=m; cz/=m
        d2=(cx-target[0])**2+(cy-target[1])**2+(cz-target[2])**2
        if d2<best_d2:
            loop=vtk.vtkPoints()
            for k in range(n-1): loop.InsertNextPoint(pts.GetPoint(idl.GetId(k)))
            best=loop; best_d2=d2; best_centroid=(cx,cy,cz)
    return best, best_centroid

def largest_region(pd):
    cf=vtk.vtkConnectivityFilter(); cf.SetExtractionModeToLargestRegion()
    cf.SetInputData(pd); cf.Update(); return tri_clean(cf.GetOutput())

def poly_stats(pd):
    """Return (#points, #polys) for quick size checks."""
    return pd.GetNumberOfPoints(), pd.GetNumberOfPolys()

def get_all_connected_components(pd):
    """Extract all connected components from a mesh"""
    cf = vtk.vtkConnectivityFilter()
    cf.SetInputData(pd)
    cf.SetExtractionModeToAllRegions()
    cf.ColorRegionsOn()
    cf.Update()
    return cf.GetOutput()

def find_component_containing_point(pd, point, tolerance=1.0):
    """Find which connected component contains the given point"""
    components = get_all_connected_components(pd)
    region_ids = components.GetPointData().GetArray("RegionId")
    locator = vtk.vtkPointLocator()
    locator.SetDataSet(components)
    locator.BuildLocator()
    point_id = locator.FindClosestPoint(point)
    if point_id != -1:
        return int(region_ids.GetTuple1(point_id))
    return -1

def extract_component_by_region_id(pd, region_id):
    """Extract a specific connected component by region ID"""
    threshold = vtk.vtkThreshold()
    threshold.SetInputData(pd)
    threshold.SetInputArrayToProcess(0, 0, 0, vtk.vtkDataObject.FIELD_ASSOCIATION_POINTS, "RegionId")
    threshold.SetLowerThreshold(region_id)   # compatible amb VTK 9.1+ (ThresholdBetween ja no existeix)
    threshold.SetUpperThreshold(region_id)
    threshold.SetThresholdFunction(vtk.vtkThreshold.THRESHOLD_BETWEEN)
    threshold.Update()
    surface = vtk.vtkGeometryFilter()
    surface.SetInputData(threshold.GetOutput())
    surface.Update()
    return tri_clean(surface.GetOutput())

def get_centerline_direction_at_point(centerlines, point):
    """Get the centerline direction at the closest point to the given position"""
    locator = vtk.vtkPointLocator()
    locator.SetDataSet(centerlines)
    locator.BuildLocator()
    closest_point_id = locator.FindClosestPoint(point)
    if closest_point_id == -1:
        return None
    cell_ids = vtk.vtkIdList()
    centerlines.GetPointCells(closest_point_id, cell_ids)
    if cell_ids.GetNumberOfIds() == 0:
        return None
    cell_id = cell_ids.GetId(0)
    point_ids = vtk.vtkIdList()
    centerlines.GetCellPoints(cell_id, point_ids)
    num_points = point_ids.GetNumberOfIds()
    for i in range(num_points):
        if point_ids.GetId(i) == closest_point_id:
            if i == 0:
                next_point_id = point_ids.GetId(1)
                current_pos = centerlines.GetPoint(closest_point_id)
                next_pos = centerlines.GetPoint(next_point_id)
                direction = [next_pos[j] - current_pos[j] for j in range(3)]
            elif i == num_points - 1:
                prev_point_id = point_ids.GetId(i-1)
                current_pos = centerlines.GetPoint(closest_point_id)
                prev_pos = centerlines.GetPoint(prev_point_id)
                direction = [current_pos[j] - prev_pos[j] for j in range(3)]
            else:
                prev_point_id = point_ids.GetId(i-1)
                next_point_id = point_ids.GetId(i+1)
                current_pos = centerlines.GetPoint(closest_point_id)
                prev_pos = centerlines.GetPoint(prev_point_id)
                next_pos = centerlines.GetPoint(next_point_id)
                dir1 = [current_pos[j] - prev_pos[j] for j in range(3)]
                dir2 = [next_pos[j] - current_pos[j] for j in range(3)]
                direction = [(dir1[j] + dir2[j])/2 for j in range(3)]
            return vnorm(direction)
    return None

# ---------- Phase A: collect loops on ORIGINAL surface ----------
print("Loading and analyzing mesh...")
surface = read_surface(SURF_IN)
if surface.GetNumberOfPoints() == 0:
    raise RuntimeError("La malla d'entrada (2_remeshed.vtp) esta buida o no es pot llegir.")
center  = read_polydata(CL_IN)
center, rad = add_centerline_radii(center)

# Reject duplicated/degenerate centerlines before they can create bad cuts.
path_ids = vtk.vtkIdList(); path_lines = center.GetLines(); path_lines.InitTraversal()
path_lengths = []
while path_lines.GetNextCell(path_ids):
    points = [center.GetPoint(path_ids.GetId(i)) for i in range(path_ids.GetNumberOfIds())]
    length = sum(math.dist(points[i], points[i + 1]) for i in range(len(points) - 1))
    end_distance = math.dist(points[0], points[-1]) if len(points) > 1 else 0.0
    path_lengths.append((length, end_distance))
if not path_lengths or any(length < 5.0 or end < 5.0 for length, end in path_lengths):
    raise RuntimeError(f"Centerline preflight failed; paths (length, endpoint distance) mm: {path_lengths}")

# Check for disconnected components
components = get_all_connected_components(surface)
region_ids = components.GetPointData().GetArray("RegionId")
if region_ids:
    unique_regions = set()
    for i in range(components.GetNumberOfPoints()):
        unique_regions.add(int(region_ids.GetTuple1(i)))
    print(f"Found {len(unique_regions)} disconnected components in the input mesh")

ends = dedup_endpoints(endpoints_with_inward(center), DEDUP_ENDPOINT_TOL)
print(f"Endpoints (kept): {len(ends)}")

collected = []   # {loop, centroid, seed, original_pos, region_id}
for idx, e in enumerate(ends, 1):
    pos=list(e['pos'])
    d_off_base = FIXED_OFFSET_MM  # Constant offset in mm

    region_id = find_component_containing_point(components, pos)
    if region_id == -1:
        print(f"[A {idx}] SKIP: endpoint not found in any mesh component")
        continue

    found=False
    for mult in RETRY_OFFSETS:
        d_off = mult * d_off_base
        origin=[pos[0]+d_off*e['inward'][0], pos[1]+d_off*e['inward'][1], pos[2]+d_off*e['inward'][2]]

        offset_direction = get_centerline_direction_at_point(center, origin)
        if offset_direction is None:
            offset_direction = e['inward']
            print(f"      Using original centerline direction as fallback")

        outward=[-offset_direction[0],-offset_direction[1],-offset_direction[2]]

        normals = (outward, [-outward[0], -outward[1], -outward[2]]) if TRY_BOTH_NORMALS else (outward,)
        for nvec in normals:
            plane=vtk.vtkPlane(); plane.SetOrigin(origin); plane.SetNormal(nvec)

            component_mesh = extract_component_by_region_id(components, region_id)
            loops_pd = cut_loops(component_mesh, plane)

            loop_on, centroid = pick_nearest_closed_loop(loops_pd, origin, MIN_LOOP_POINTS)
            if loop_on and loop_on.GetNumberOfPoints() >= 3:
                _d = math.sqrt(sum((centroid[i]-origin[i])**2 for i in range(3)))
                if _d > MAX_LOOP_DIST_MM:
                    print(f"      loop descartat: esta a {_d:.1f} mm del punt previst (massa lluny)")
                    continue
                seed_offset = 0.5  # mm inside the vessel
                seed=[pos[0]-seed_offset*offset_direction[0], pos[1]-seed_offset*offset_direction[1], pos[2]-seed_offset*offset_direction[2]]
                collected.append({
                    'loop': loop_on,
                    'centroid': centroid,
                    'seed': seed,
                    'original_pos': pos,
                    'region_id': region_id
                })
                print(f"[A {idx}] loop OK | offset={d_off:.3f} mm | pts={loop_on.GetNumberOfPoints()} | region={region_id}")
                found=True; break
        if found: break
    if not found:
        print(f"[A {idx}] SKIP: no closed loop")

# dedup loops by centroid proximity
pruned=[]
for item in collected:
    c=item['centroid']; keep=True
    for q in pruned:
        cq=q['centroid']
        if (c[0]-cq[0])**2+(c[1]-cq[1])**2+(c[2]-cq[2])**2 <= DEDUP_LOOP_TOL**2:
            keep=False; break
    if keep: pruned.append(item)

print(f"Collected loops: {len(collected)} → after dedup: {len(pruned)}")

# ---------- Phase B: cut (NO CAPS) - PROCESS EACH COMPONENT SEPARATELY ----------
print("Phase B: Processing OPEN cuts on each component...")

# Group loops by region ID
loops_by_region = {}
for item in pruned:
    region_id = item['region_id']
    if region_id not in loops_by_region:
        loops_by_region[region_id] = []
    loops_by_region[region_id].append(item)

# Process each component separately
processed_components = []
for region_id, region_loops in loops_by_region.items():
    print(f"Processing component {region_id} with {len(region_loops)} loops...")

    work_component = extract_component_by_region_id(components, region_id)
    prev_pts, prev_polys = poly_stats(work_component)

    for j, it in enumerate(region_loops, 1):
        loop_on = it['loop']; seed = it['seed']

        print(f"[B {region_id}.{j}] Processing OPEN cut {j}/{len(region_loops)}...")

        def select_patch(mode):
            sel=vtk.vtkSelectPolyData()
            sel.SetInputData(work_component)
            sel.SetLoop(loop_on)
            sel.GenerateSelectionScalarsOn()
            if mode == "smallest":
                sel.SetSelectionModeToSmallestRegion()
            else:
                sel.SetSelectionModeToClosestPointRegion()
                sel.SetClosestPoint(*seed)
            sel.Update()

            # Outside (keep): remove patch inside loop
            clip_out=vtk.vtkClipPolyData()
            clip_out.SetInputData(sel.GetOutput())
            clip_out.SetValue(0.0)
            clip_out.SetInsideOut(0)   # keep scalars < 0 (outside the selection)
            clip_out.GenerateClippedOutputOff()
            clip_out.Update()
            outside = tri_clean(clip_out.GetOutput())

            # Inside (the removed part)
            clip_in=vtk.vtkClipPolyData()
            clip_in.SetInputData(sel.GetOutput())
            clip_in.SetValue(0.0)
            clip_in.SetInsideOut(1)   # keep scalars >= 0 (inside the selection)
            clip_in.GenerateClippedOutputOff()
            clip_in.Update()
            inside = tri_clean(clip_in.GetOutput())

            return outside, inside

        out_small, in_small = select_patch("smallest")
        out_close, in_close = select_patch("closest")

        _, polys_in_small = poly_stats(in_small)
        _, polys_in_close = poly_stats(in_close)

        if polys_in_small == 0 and polys_in_close == 0:
            print(f"[B {region_id}.{j}] SKIP: selection produced empty patches")
            continue

        if 0 < polys_in_small <= polys_in_close:
            kept_candidate = out_small
            removed_patch  = in_small
            mode_used = "SmallestRegion"
        else:
            kept_candidate = out_close
            removed_patch  = in_close
            mode_used = "ClosestPointRegion"

        kept_candidate = largest_region(kept_candidate)

        # SAFETY: don't accidentally delete most of the component
        pts_kept, polys_kept = poly_stats(kept_candidate)
        if prev_polys > 0 and polys_kept < KEEP_AREA_FLOOR * prev_polys:
            kept_candidate, removed_patch = removed_patch, kept_candidate
            kept_candidate = largest_region(kept_candidate)
            pts_kept, polys_kept = poly_stats(kept_candidate)
            mode_used += " (inverted)"

        # NO CAP: we simply adopt the kept_candidate as the new work_component
        work_component = tri_clean(kept_candidate)
        new_pts, new_polys = poly_stats(work_component)
        print(f"[B {region_id}.{j}] OPEN cut OK | mode={mode_used} | polys: {prev_polys} → {new_polys}")
        prev_pts, prev_polys = new_pts, new_polys

    processed_components.append(work_component)

# Combine all processed components back together
print("Combining all processed components...")
if len(processed_components) > 1:
    appender = vtk.vtkAppendPolyData()
    for component in processed_components:
        appender.AddInputData(component)
    appender.Update()
    work = tri_clean(appender.GetOutput())
else:
    work = processed_components[0] if processed_components else tri_clean(surface)

# ---------- validate and write ----------
def edge_count(mesh, kind):
    edges=vtk.vtkFeatureEdges(); edges.SetInputData(mesh)
    edges.FeatureEdgesOff(); edges.ManifoldEdgesOff()
    edges.BoundaryEdgesOff(); edges.NonManifoldEdgesOff()
    getattr(edges, kind + "EdgesOn")(); edges.Update()
    return edges.GetOutput().GetNumberOfCells()

boundary_edges = edge_count(work, "Boundary")
nonmanifold_edges = edge_count(work, "NonManifold")
edge_filter=vtk.vtkFeatureEdges(); edge_filter.SetInputData(work)
edge_filter.FeatureEdgesOff(); edge_filter.ManifoldEdgesOff(); edge_filter.NonManifoldEdgesOff(); edge_filter.BoundaryEdgesOn(); edge_filter.Update()
stripper=vtk.vtkStripper(); stripper.SetInputConnection(edge_filter.GetOutputPort()); stripper.JoinContiguousSegmentsOn(); stripper.Update()
loop_count=stripper.GetOutput().GetNumberOfLines()
report={"surface":os.path.basename(SURF_IN),"centerlines":os.path.basename(CL_IN),"path_count":len(path_lengths),
        "boundary_edges":boundary_edges,"nonmanifold_edges":nonmanifold_edges,"boundary_loops":loop_count}
with open(QC_JSON,"w",encoding="utf-8") as f: json.dump(report,f,indent=2)
if boundary_edges == 0 or nonmanifold_edges:
    raise RuntimeError(f"Cut surface topology check failed: {report}")
if os.path.exists(OUT_STL):
    raise FileExistsError(f"Refusing to overwrite {OUT_STL}; choose a new dated output name.")
w2=vtk.vtkSTLWriter(); w2.SetFileName(OUT_STL); w2.SetInputData(work); w2.SetFileTypeToBinary(); w2.Write()
print(f"Done → {OUT_STL}")
print(f"Final mesh has {work.GetNumberOfPoints()} points and {work.GetNumberOfCells()} cells")
