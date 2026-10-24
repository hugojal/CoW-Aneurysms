---
name: aneurysm-removal
description: Make the "aneurysm removed" (R) version of a diseased Circle of Willis model using the IntrA expert labels, a Meshmixer fill and the finishing script. Use when preparing D1_R / D2_R or any new diseased case.
---

# aneurysm-removal

Read `docs/08-model-matrix-and-aneurysm-removal.md` and `tools/aneurysm-removal/README.md` first.

1. `python tools/aneurysm-removal/make_removal_aids.py <AN id>` (needs raw IntrA in `data/`; outputs go to `models/<ID>_R/0_aneurysm-removal/`) makes the dome selection, the model with the dome removed (open neck) and a script-made candidate. Labels come from the IntrA annotated `.ad` file (0 vessel, 1 dome, 2 neck line) and are transferred only where the point is within 0.9 mm and the normals agree (dot > 0.5).
2. The user fills the neck in Meshmixer (Erase & Fill, Smooth, Bulge 0) and saves it as `models/<ID>_R/0_aneurysm-removal/<ID>_R_filled-raw_meshmixer_YYYYMMDD.stl`. Never replace their fill silently; the script fill (`..._script_...`) is the default R model until they provide one.
3. `python tools/aneurysm-removal/finish_removed.py <AN id> <in.stl> models/<ID>_R/1_surface <tag>` (tag like `meshmixer-fill_YYYYMMDD`) registers, cleans, remeshes (0.4 mm, sharp edges kept) and splits the zones.
4. Check the report: watertight, all caps found, registration residual < 0.05 mm, volume removed plausible.
5. Never overwrite existing files; add a date. Commit as `<ID>_R aneurysm-removal: ...` or `<ID>_R surface-remesh: ...` (docs/09).
6. State the limits: the fill is an estimate, bifurcation necks are more uncertain, the parent vessel may have remodelled.
