"""Remove a region of the surface and reopen the vessels that cross into it as new outlets.

For H2 (14/11/2026): the two A2s fuse into one 3.0 mm outlet beyond 25 mm anterior of the ring centre. Both are cut
where they are still apart and each gets its own outlet; the fused part and the thin branch beyond are dropped.
Steps:
1. everything inside the box (--box xmin xmax ymin ymax zmin zmax, ring frame, mm) is removed (pymeshlab boolean
   difference; the vessels crossing the box face are closed flat there)
2. for each --outlet (name, a point on the vessel axis at the cut, the outward direction, the diameter): a cylinder of
   that diameter from 1.5 mm inside the vessel to 3 diameters out is added (boolean union), as the straight extension
3. --drop removes openings from the JSON (those inside the box); the new outlets are added
The caps are not final: run smooth_rebuild.py on the result (it blends the joints and cuts each cap flat at its
plane, perpendicular to the given direction).

    python recut_region.py <in.stl> <openings.json> <out.stl> <out_openings.json> --box ... \
        --outlet NAME X Y Z NX NY NZ D [--outlet ...] [--drop NAME ...]
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "surface-remesh"))
from fix_edited_surface import boolean                 # noqa: E402
from make_cfd_surface import repair                    # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    for k in ("stl", "openings", "out", "out_openings"): ap.add_argument(k)
    ap.add_argument("--box", type=float, nargs=6, required=True)
    ap.add_argument("--outlet", nargs=8, action="append", default=[])
    ap.add_argument("--drop", nargs="+", default=[])
    ap.add_argument("--ext", type=float, default=3.0)
    a = ap.parse_args()
    M = trimesh.load(a.stl, force="mesh"); J = json.load(open(a.openings))
    b = np.array(a.box).reshape(3, 2)
    box = trimesh.creation.box(extents=b[:, 1] - b[:, 0]); box.apply_translation(b.mean(1))
    V0 = M.volume; M = boolean(M, box, "difference")
    print(f"removed inside the box: {V0 - M.volume:.1f} mm3")
    new = []
    for name, *v in a.outlet:
        v = np.array(v, float); c, n, D = v[:3], v[3:6] / np.linalg.norm(v[3:6]), v[6]
        L = a.ext * D
        cyl = trimesh.creation.cylinder(radius=D / 2, segment=[c - 1.5 * n, c + L * n], sections=64)
        M = boolean(M, cyl, "union")
        new.append(dict(name=name, type="outlet", centre_mm=[round(float(x), 3) for x in c + L * n],
                        outward_normal=[round(float(x), 4) for x in n], equivalent_diameter_mm=round(D, 3),
                        area_mm2=round(np.pi * D * D / 4, 3), straight_extension_mm=round(L, 1),
                        recut=dict(axis_point_at_cut=[round(float(x), 2) for x in c], box=a.box)))
        print(f"{name}: cut at {c.round(2)}, direction {n.round(3)}, D {D:.2f}, extension {L:.1f} mm")
    if not M.is_watertight: M = repair(M.vertices, M.faces)
    J["openings"] = [o for o in J["openings"] if o["name"] not in a.drop and o["name"] not in [x["name"] for x in new]] + new
    M.export(a.out); json.dump(J, open(a.out_openings, "w"), indent=1)
    print(f"wrote {a.out}: faces {len(M.faces)} watertight {M.is_watertight} volume {M.volume / 1000:.3f} mL; "
          f"openings {[o['name'] for o in J['openings']]}")


if __name__ == "__main__":
    main()
