"""Build the topic-organized plot gallery from versioned simulation outputs."""

import argparse
import filecmp
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
GALLERY = ROOT / "results/plots"
LATEST = "CoW_Final_Report_20261202"
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".svg", ".pdf"}


def topic(path):
    name = path.stem.lower()
    if "schematic" in name:
        return None
    if any(key in name for key in ("rank", "spotlight", "ladder", "slide12", "variables", "relationships", "scatter", "map_diff", "bifurcation_compare")):
        return "comparisons"
    if "residual" in name or "convergence" in name or "skewness" in name or "mesh_quality" in name:
        return "solver-and-mesh"
    if "inlet_profile" in name:
        return "boundary-conditions"
    if "pressure" in name:
        return "pressure"
    if "site_fields" in name:
        return "wall-shear-and-velocity"
    if "wss" in name:
        return "wall-shear-stress"
    if "lumen_volumes" in name:
        return "lumen-volume"
    if any(key in name for key in ("surface", "centrelines", "geometry", "removal", "aneurysm_location", "diseased_models")):
        return "geometry"
    if any(key in name for key in ("neck_inflow", "flow_sac", "flow_split", "territories", "sac_trajectories", "flow_in_aneurysm")):
        return "flow-distribution"
    if any(key in name for key in ("vectors", "corte_velocidad", "map_velocity")):
        return "velocity-sections"
    if any(key in name for key in ("streamline", "paths", "routes", "overview", "sac_velocity", "site_flow", "pv_sac_all")):
        return "streamlines"
    raise ValueError(f"Assign a plot topic for {path}")


def sources():
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "results/comparison", "results/paraview_videos_y_capturas", "report"],
        cwd=ROOT, text=True, encoding="utf-8",
    ).split("\0")
    for path in sorted(Path(p) for p in set(paths) if p):
        if path.suffix.lower() not in IMAGE_SUFFIXES:
            continue
        if path.parts[0] == "report" and "figures" not in path.parts:
            continue
        yield path


def gallery_entries():
    seen = set()
    for source in sources():
        category = topic(source)
        if category is None:
            continue
        if source.parts[0] == "report":
            run = "latest" if source.parts[1] == LATEST else f"earlier/{source.parts[1]}"
        elif source.parts[1] == "comparison":
            run = "earlier/comparison"
        else:
            run = "earlier/paraview"
        relative = Path(category) / run / source.name
        if relative in seen:
            raise ValueError(f"Duplicate gallery destination {relative}")
        seen.add(relative)
        yield relative, source


def main(check):
    inventory = {target.as_posix(): source.as_posix() for target, source in gallery_entries()}
    serialized = json.dumps(inventory, indent=2, sort_keys=True) + "\n"
    manifest = GALLERY / "sources.json"
    if check and (not manifest.is_file() or manifest.read_text(encoding="utf-8") != serialized):
        raise SystemExit("Gallery inventory is out of date.")
    if not check:
        GALLERY.mkdir(parents=True, exist_ok=True)
        for relative, source in inventory.items():
            dest = GALLERY / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.is_file() or not filecmp.cmp(ROOT / source, dest, shallow=False):
                shutil.copyfile(ROOT / source, dest)
        manifest.write_text(serialized, encoding="utf-8")
    for relative, source in inventory.items():
        dest = GALLERY / relative
        if not dest.is_file() or not filecmp.cmp(ROOT / source, dest, shallow=False):
            raise SystemExit(f"Gallery plot is out of date: {relative}")
    extra = {path.relative_to(GALLERY).as_posix() for path in GALLERY.rglob("*")
             if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES} - inventory.keys()
    if extra:
        raise SystemExit("Remove retired gallery plots: " + ", ".join(sorted(extra)))
    print(f"Verified {len(inventory)} plots in {len({path.split('/')[0] for path in inventory})} topics.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the gallery without writing files")
    main(parser.parse_args().check)
