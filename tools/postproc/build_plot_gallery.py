"""Build and validate the gallery of figures from the final CFD runs."""

import argparse
import filecmp
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
GALLERY = ROOT / "results/plots"
REPORT = Path("report/CoW_Final_Report_20261202")
FIGURES = REPORT / "figures"
ANNEX = REPORT / "annex_figures"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".svg", ".pdf"}

# Explicit sources keep figures from preliminary runs out of the gallery.
PLOTS = {
    "geometry": (FIGURES / "processed_surfaces_enlarged.png", FIGURES / "removal_geometry_enlarged.png"),
    "boundary-conditions": (FIGURES / "inlet_profile.pdf", FIGURES / "inlet_profile_healthy.pdf"),
    "solver-and-mesh": (FIGURES / "solver_residuals.pdf",),
    "streamlines": (FIGURES / "overview.png", FIGURES / "regional_paths.png", FIGURES / "sac_velocity.png"),
    "flow-distribution": (FIGURES / "sac_trajectories.pdf", ANNEX / "outlet_shares.pdf"),
    "wall-shear-stress": (FIGURES / "whole_wss.png", FIGURES / "regional_wss.pdf", ANNEX / "flat_wss.pdf"),
    "wall-shear-and-velocity": (FIGURES / "site_fields.png",),
    "pressure": (ANNEX / "neck_pressure.pdf",),
    "lumen-volume": (FIGURES / "lumen_volumes.pdf",),
}


def main(check):
    inventory = {f"{topic}/{source.name}": source.as_posix()
                 for topic, sources in PLOTS.items() for source in sources}
    serialized = json.dumps(inventory, indent=2, sort_keys=True) + "\n"
    manifest = GALLERY / "sources.json"
    if check and (not manifest.is_file() or manifest.read_text(encoding="utf-8") != serialized):
        raise SystemExit("Gallery inventory is out of date.")

    for relative, source in inventory.items():
        src, dest = ROOT / source, GALLERY / relative
        if not src.is_file():
            raise SystemExit(f"Final-run source plot is missing: {source}")
        if not dest.is_file() or not filecmp.cmp(src, dest, shallow=False):
            if check:
                raise SystemExit(f"Gallery plot is out of date: {relative}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
    if not check:
        manifest.write_text(serialized, encoding="utf-8")

    images = {path.relative_to(GALLERY).as_posix() for path in GALLERY.rglob("*")
              if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES}
    extra = images - inventory.keys()
    if extra:
        raise SystemExit("Remove retired gallery plots: " + ", ".join(sorted(extra)))
    print(f"Verified {len(inventory)} plots in {len(PLOTS)} topics.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the gallery without writing files")
    main(parser.parse_args().check)
