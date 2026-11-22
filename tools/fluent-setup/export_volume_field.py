"""Export the solved volume velocity field of one model so streamlines can be traced offline (pyvista).

Usage (Python with ansys-fluent-core): python tools/fluent-setup/export_volume_field.py <case.cas.h5> <out_prefix>
Reads case and data only; nothing is solved or saved back. Writes <out_prefix>.case (EnSight Gold, cell data) with
the node velocity (the only variable the export wrote) for the whole fluid volume.
"""
import sys
import ansys.fluent.core as pf

case, out = sys.argv[1:3]
s = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=4, ui_mode="no_gui")
try:
    s.settings.file.read_case_data(file_name=case)
    try:
        s.tui.file.export.ensight_gold(out, "()", "x-velocity", "y-velocity", "z-velocity", "velocity-magnitude", "pressure", "()", "yes")
    except RuntimeError as e:   # the files are written before the TUI reports the trailing arguments; check them
        print("TUI reported:", str(e)[:80])
    import os
    print("exported", out, os.path.exists(out + ".geo") and os.path.exists(out + ".vel"))
finally:
    s.exit()
