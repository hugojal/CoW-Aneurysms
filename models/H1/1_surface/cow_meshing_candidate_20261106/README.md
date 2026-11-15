# H1 CoW meshing candidate bundle

Received 06/11/2026 and copied together from `Downloads/cow_meshing/`. The owner confirms that the labelled 68-year-old case is the same participant as the later-shared IXI072 MRA. These are preserved legacy processing files, not an accepted CFD-ready surface. The corrected scripts write new candidate filenames rather than replacing these supplied files.

## Contents and sequence

1. `CoW_patient_68years.stl` — input surface.
2. `1_interactive_centerline_generation.py` and `1_centerlines.vtp` — interactive endpoint selection and generated centerlines.
3. `2_radius_aware_remeshing.py` and `2_remeshed.vtp` — supplied radius-aware remesh and smoothed intermediate.
4. `3_cow_cut_generation.py` and `3_cut_open.stl` — supplied cut output; openings are deliberately uncapped.
5. `4_check_cut.py` — supplied visual comparison of the remeshed and cut surfaces.
6. `1_interactive_centerline_generation_validated.py` — corrected endpoint picker: rejects picks closer than 5 mm, stores names/coordinates, and stops on paths shorter than 5 mm.
7. `2_radius_aware_remeshing_validated.py` — uses the regenerated centerlines, skips the damaging post-remesh smoothing pass, and rejects topology errors or volume changes over 1%.
8. `3_cow_cut_generation_validated.py` and `4_check_cut_regenerated_candidate.py` — use the regenerated centerlines and guarded remesh; check open-boundary and non-manifold edges before allowing a cut output.
9. `5_repair_remesh_topology.py` — tests MeshFix and reports geometry deviation; it does not overwrite supplied files.
10. `H1_surface-remesh_meshfix_test_rejected_20261114.stl` — topology closes, but the repair deletes geometry and is rejected; **do not use it**.
11. `H1_surface-remesh_meshfix_test_rejected_20261114.json` — topology and geometry-deviation results for the rejected repair.
12. `H1_geometry_qc_20261114.json` — measured topology, volume, and centerline diagnostics.
13. `6_validate_h1_candidate.py` — rerunnable preflight; exits with an error until the regenerated remesh, cut and centerlines pass.

The scripts use paths relative to their own folder, so keeping the input, intermediates, and scripts together preserves their expected layout. They require VTK and VMTK; the source `Downloads/cow_meshing/vmtk-venv` environment was not copied.

## Before this can count as `H1 surface-remesh`

- Review the visual cut check and confirm all intended inlets/outlets and branches.
- Confirm units, orientation, connectivity, and alignment to the shared ring frame.
- Cap the openings and assign the required named zones and openings JSON.
- Check watertightness and geometry quality; document tool versions and settings.
- Save the accepted, dated outputs according to the repository workflow. Keep this candidate bundle as provenance.

## Findings and repair (14/11/2026)

The source STL is one closed manifold component (30,346 triangles; 2,434.17 mm³). The supplied remeshed VTP has 40 non-manifold edges and is 3.4% smaller by volume. The supplied cut STL has 218 boundary edges, 34 non-manifold edges, and only seven cut loops.

The supplied centerline file has nine paths, but seven are degenerate: their lengths are only 0.10–0.53 mm. Only two paths are substantial (139 and 142 mm). This is why the cut does not provide a reliable set of CFD openings. Do not use the supplied centerlines or cut STL to generate a Fluent mesh.

MeshFix did make the remesh topologically closed (zero boundary and non-manifold edges), but the deviation check showed it deleted substantial geometry: 95th-percentile distance from the remesh is 10.6 mm and the maximum is 30.6 mm. The resulting STL is retained only as a **rejected test**. Do not use it. No repaired H1 surface is currently accepted.

## Next H1 preparation steps

- Start again from `CoW_patient_68years.stl` and re-pick the nine primary named endpoints using `1_interactive_centerline_generation_validated.py`: RICA, LICA, one BA inlet, and the left/right ACA, MCA and PCA endpoints. The old picker incorrectly had separate RBA and LBA prompts, although the project BC uses one BA inlet. The new picker rejects picks closer than 5 mm, stores endpoint labels/coordinates, and stops if a generated path is shorter than 5 mm.
- Check whether additional distal outlet branches must be included so H1 has boundary coverage comparable to the diseased models.
- Validate every generated path before cutting. A path shorter than 5 mm or whose endpoints are less than 5 mm apart is invalid.
- Run `2_radius_aware_remeshing_validated.py`; it keeps the projected remesh without the old 30-iteration smoothing, checks for manifold topology and limits volume change to 1%.
- Run `3_cow_cut_generation_validated.py` and visually inspect with `4_check_cut_regenerated_candidate.py`. The cut script refuses invalid centerlines and non-manifold output.
- Do not use the MeshFix test output. Cut only intended vessel ends, then create flat caps, named zone STLs and openings JSON in the common frame.
- Pass the standard mesh checks before running Fluent.
