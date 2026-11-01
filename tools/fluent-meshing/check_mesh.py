"""Read a .msh.h5 in the Fluent solver, convert to polyhedra (as the set-up does) and print cell count and quality.
Usage: python tools/fluent-meshing/check_mesh.py <mesh.msh.h5> [--no-poly]
"""
import re, sys, tempfile
from pathlib import Path
import ansys.fluent.core as pf

mesh = str(Path(sys.argv[1]).resolve())
tr = Path(tempfile.mkdtemp()) / "t.txt"
s = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=4, ui_mode="no_gui")
s.tui.file.start_transcript(str(tr))
s.settings.file.read_mesh(file_name=mesh)
s.tui.mesh.quality()
if "--no-poly" not in sys.argv:
    s.tui.mesh.polyhedra.convert_domain()
    s.tui.mesh.check()
    s.tui.mesh.quality()
    s.tui.mesh.size_info()  # prints the cell count after the conversion
s.tui.file.stop_transcript()
s.exit()
t = tr.read_text(errors="ignore")
oq = re.findall(r"Minimum Orthogonal Quality =\s+([\d.e+-]+)", t)
ar = re.findall(r"Maximum Aspect Ratio =\s+([\d.e+-]+)", t)
cells = re.findall(r"(\d+) cells,", t)
# size-info table after the conversion: "Level Cells Faces Nodes ..." then "0 <cells> <faces> <nodes> ..."
size = re.findall(r"^\s*0\s+(\d+)\s+\d+\s+\d+", t, flags=re.M)
if size:
    cells.append(size[-1])
# first count = mesh as written, last = after the polyhedra conversion (what Fluent solves; can be 2-5 % higher)
print("CHECK", Path(mesh).name, "cells", cells[-1] if cells else "?", "written", cells[0] if cells else "?", "minOQ tet->poly", oq, "maxAR", ar)
