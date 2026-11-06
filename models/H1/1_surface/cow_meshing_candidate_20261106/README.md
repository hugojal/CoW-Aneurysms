# H1 CoW meshing candidate bundle

Received 06/11/2026 and copied together from `Downloads/cow_meshing/`. These files are a processing candidate for H1 (68-year-old case), not an accepted CFD-ready surface. Originals were retained in Downloads.

## Contents and sequence

1. `CoW_patient_68years.stl` — input surface.
2. `1_interactive_centerline_generation.py` and `1_centerlines.vtp` — interactive endpoint selection and generated centerlines.
3. `2_radius_aware_remeshing.py` and `2_remeshed.vtp` — radius-aware remesh and smoothed intermediate.
4. `3_cow_cut_generation.py` and `3_cut_open.stl` — cut output. The script explicitly does **not** cap the openings.
5. `4_check_cut.py` — visual comparison of the remeshed and cut surfaces; it changes no files.

The scripts use paths relative to their own folder, so keeping the input, intermediates, and scripts together preserves their expected layout. They require VTK and VMTK; the source `Downloads/cow_meshing/vmtk-venv` environment was not copied.

## Before this can count as `H1 surface-remesh`

- Review the visual cut check and confirm all intended inlets/outlets and branches.
- Confirm units, orientation, connectivity, and alignment to the shared ring frame.
- Cap the openings and assign the required named zones and openings JSON.
- Check watertightness and geometry quality; document tool versions and settings.
- Save the accepted, dated outputs according to the repository workflow. Keep this candidate bundle as provenance.

No validation or CFD readiness is implied by adding this bundle to the repository.
