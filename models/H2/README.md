# H2 — provisional 58-year-old MRA

The model owner replaced the 57-year-old candidate with the 58-year-old case supplied on 29/10/2026. The input files use the prefix topcow_mr_sano2; confirm the exact dataset and whether the case qualifies as a healthy control before including it in healthy-versus-diseased conclusions.

| Step | Commit message starts with | Status | Files |
|---|---|---|---|
| segmentation | H2 segmentation: | binary surface provided; source volume not included | models/H2/0_input/H2_segmentation_binary_20261029.stl |
| surface-clean | H2 surface-clean: | done by script inside the surface-remesh step (thin sheets, extra loops, side branches removed); thickening of the communicating arteries still to quantify | models/H2/0_input/ |
| surface-remesh | H2 surface-remesh: | **done 07/11/2026**: `H2_surface-remesh_clean_20261106.stl` + `H2_openings_clean_20261106.json` (3 inlets, 6 outlets, ring frame); see `1_surface/NOTES.md` | models/H2/1_surface/ |
| volume-mesh | H2 volume-mesh: | **done**: `H2_volume-mesh_fluent-meshing-3layers-cfd_20261112.msh.h5` (240,649 tetrahedra, minimum orthogonal quality 0.104; run without `--poly`, the conversion lowers it to 0.017). Surface `../1_surface/H2_surface-remesh_cfd_20261112.stl` | models/H2/2_volume-mesh/ |
| fluent-setup | H2 fluent-setup: | todo: ready to run (command below) | models/H2/3_fluent-setup/ |
| results | H2 results: | todo | models/H2/4_results/ |

The model owner reports slightly thickening the communicating arteries to connect two previously separate blocks. This is a geometry modification and must be recorded and checked before interpreting flow. The supplied candidates (`*_candidate_20261029`) are superseded by the `clean` files. They were made with tools/H2-processing/; the current files come from tools/healthy-surface/ (README there).

## Testing the mesh (round-4 set-up, as D1/D2)
From the repo root, with the Python that has PyFluent (mcp/.venv). One Fluent session at a time (Student licence), and confirm before running.

```bash
python tools/fluent-setup/setup_steady_cow.py H2 models/H2/2_volume-mesh/H2_volume-mesh_fluent-meshing-3layers-cfd_20261112.msh.h5 models/H2/1_surface/H2_openings_cfd_20261112.json models/H2/3_fluent-setup --profile parabolic --profile-dir BC/profiles --tag _preliminary-round4_20261112
```

Things to check in the first run:
- the mass balance;
- the outlet split, especially the right MCA, which has a single 1.9 mm outlet;
- that the six outlets were found by name.
