"""Read a saved steady case/data and write a JSON summary (flows, WSS, pressure, mesh quality).

Usage: python tools/fluent-setup/report_case.py <case.cas.h5> <summary.json> [--model D2_A]
The numbers are parsed from the Fluent transcript of the report commands.
"""
import argparse, json, re, tempfile
from pathlib import Path
import ansys.fluent.core as pf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case"); ap.add_argument("out"); ap.add_argument("--model", default="")
    a = ap.parse_args()
    case = Path(a.case).resolve()
    tmp = Path(tempfile.mkdtemp()); tr = tmp / "t.txt"
    s = pf.launch_fluent(mode="solver", dimension=3, precision="double", processor_count=4, ui_mode="no_gui", cwd=str(tmp))
    s.settings.file.read_case_data(file_name=str(case))
    s.tui.file.start_transcript(str(tr))
    zones = [z for z in s.settings.setup.boundary_conditions.velocity_inlet.keys()] + \
            [z for z in s.settings.setup.boundary_conditions.pressure_outlet.keys()]
    s.settings.results.report.fluxes.mass_flow(zones=zones, write_to_file=False)
    s.tui.surface.zone_surface("ws", "wall")
    r = s.tui.report.surface_integrals
    for f in ("wall-shear", "pressure"):
        r.area_weighted_avg("ws", "()", f, "no"); r.facet_max("ws", "()", f, "no")
    s.tui.mesh.quality()
    try:
        s.tui.mesh.report_quality()
    except Exception:
        pass
    ncell = s.settings.mesh.get_info() if False else None
    s.tui.file.stop_transcript(); s.exit()
    txt = tr.read_text(errors="ignore")
    flows = {m.group(1): float(m.group(2)) for m in re.finditer(r"^\s+((?:inlet|outlet)_\w+)\s+(-?[\d.e+-]+)\s*$", txt, re.M)}
    vals = [float(m.group(1)) for m in re.finditer(r"^\s+ws\s+(-?[\d.e+-]+)\s*$", txt, re.M)]
    net = re.search(r"Net\s+(-?[\d.e+-]+)", txt)
    oq = re.search(r"Minimum Orthogonal Quality =\s+([\d.e+-]+)", txt); ar = re.search(r"Maximum Aspect Ratio =\s+([\d.e+-]+)", txt)
    sk = re.search(r"Maximum cell skewness\s*[=:]\s*([\d.e+-]+)", txt, re.I)
    out = {"model": a.model, "case": case.name, "mass_flow_kg_s": flows, "net_mass_imbalance_kg_s": float(net.group(1)) if net else None,
           "wall_shear_stress_pa": {"area_avg": vals[0], "facet_max": vals[1]}, "wall_static_pressure_pa": {"area_avg": vals[2], "facet_max": vals[3]},
           "mesh_quality": {"min_orthogonal_quality": float(oq.group(1)), "max_aspect_ratio": float(ar.group(1)), "max_cell_skewness": float(sk.group(1)) if sk else None}}
    Path(a.out).write_text(json.dumps(out, indent=2)); print(json.dumps(out))


if __name__ == "__main__":
    main()
