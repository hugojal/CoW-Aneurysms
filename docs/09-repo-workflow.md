# 09 — Repository workflow

Repo: <https://github.com/hugojal/CoW-Aneurysms> (private). Rule in one line: **everyone pushes directly to `main`; each commit is one finished step of one model, with a commit message that says which.** No branches are needed. Updated 24/10/2026 (before that, steps went on `<MODEL>/<step>` branches).

## Doing a step
```bash
git clone https://github.com/hugojal/CoW-Aneurysms.git      # once
cd CoW-Aneurysms
git pull --rebase                                           # always before you start and before you push
# ... work in Meshmixer / MeshLab / Fluent Meshing, starting from the files of the previous step
git add models/D1_A/2_volume-mesh/ models/D1_A/README.md
git commit -m "D1_A volume-mesh: Fluent Meshing, 412k cells, min orthogonal quality 0.21"
git pull --rebase && git push
```
**The previous step's file is the input**: it is already in `models/<MODEL>/` on `main` (for example `1_surface/` is the input of `2_volume-mesh/`). Put your result in the next step's folder, not over the input.

## Commit messages
`<MODEL> <step>: <what you did>, <headline numbers>` (in English; checked by the hook below), for example `H1 surface-remesh: same recipe as D1_A, 0.4 mm, 31k faces`. The model is one of `H1`, `H2`, `D1_A`, `D1_R`, `D2_A`, `D2_R` (D1 = IntrA AN208, D2 = IntrA AN213; A = with aneurysm, R = aneurysm removed). The step is one of:

| step | pipeline step ([02](02-pipeline.md)) | folder in `models/<MODEL>/` | file name |
|---|---|---|---|
| `segmentation` | 3a (healthy only) | `0_input/` | `<MODEL>_segmentation_<variant>_<date>.nii.gz` |
| `surface-clean` | 3b | `0_input/` | `<MODEL>_surface-clean_<date>.stl` |
| `aneurysm-removal` | 3d (R models) | `0_aneurysm-removal/` | `<MODEL>_filled-raw_<variant>_<date>.stl` |
| `surface-remesh` | 3c | `1_surface/` | `<MODEL>_surface-remesh_<date>.stl`, `<MODEL>_zones_<date>/`, openings JSON |
| `volume-mesh` | 4 | `2_volume-mesh/` | `<MODEL>_volume-mesh_<tool>_<date>.msh.h5` + `NOTES.md` |
| `fluent-setup` | 5 | `3_fluent-setup/` | `<MODEL>_fluent-setup_<date>.cas.h5` (small) + notes |
| `results` | 6 | `4_results/` | tables and figures, `<MODEL>_results_<what>_<date>.*` |

File names are `<MODEL>_<step>_<variant>_<date>`: the step in a name is the last step applied, so a file name says where the project is. Details: [../models/README.md](../models/README.md).

## Rules
1. **One model and one step per commit.** Do not mix models; it keeps the history readable (`git log -- models/D1_A`). Commits that only touch docs, scripts or repo settings start `docs:`, `tools:` or `repo:` instead of a model.
2. **`git pull --rebase` before every push.** Never force-push (`--force`), never rewrite history that is already on GitHub.
3. **Never overwrite or delete a file from a previous step**: save a new file with the date suffix `_YYYYMMDD` and keep the old one. If you redo a step, add a new dated file.
4. Every step carries a short `NOTES.md` in the folder you worked in: tool and version, settings used, counts (faces or cells), quality numbers, anything unusual. Update the status table in `models/<MODEL>/README.md` (and `docs/STATUS.md` if the overall state changes) in the same commit.
5. Same recipe for all six models ([02](02-pipeline.md), [03](03-parameters.md), [07](07-meshing-and-fluent-brief.md), [08](08-model-matrix-and-aneurysm-removal.md)). If you must deviate, say so in `NOTES.md`.
6. Names and units: mm, ring frame, zone names exactly as in [models/README.md](../models/README.md). A mesh with different zone names cannot be compared.
7. Keep original scans, unprocessed dataset downloads and patient identifiers out of Git. Store source data in the ignored data directory. Attribute processed IntrA and IXI models as described in the [README](../README.md#data-provenance).
8. **Size:** GitHub rejects files over 100 MB; keep each file under 50 MB. Fluent `.dat.h5` and big `.cas.h5` go to the team drive; put only a link in `NOTES.md`.
9. **Install the hooks once after cloning**: `git config core.hooksPath .githooks`. They reject commit messages in the wrong format, files over 50 MB, `*.dat.h5`, DICOMs and anything under `data/`. A commit that bypasses them (`--no-verify`) will be reverted.
10. **Scripts committed to `tools/` use repo-relative paths** (find the root from `__file__`, as in `tools/aneurysm-removal/`), no `C:/Users/...`, and say in their README which step and model they serve. Notes and READMEs are in English.
11. **Naming:** files are `<MODEL>_<step>_<variant>_<date>`; unfinished outputs use the variant `candidate`; do not add sub-folders inside step folders (only `<MODEL>_zones_<variant>_<date>/`). Segmentation labels are allowed in `0_input/` (compressed if large); the MRA images themselves are not.
12. Python tools: `python -m venv --system-site-packages .venv`, then `.venv/Scripts/pip install -r requirements.txt` (details in [../tools/README.md](../tools/README.md)).

## Checking a step (validation)
A step is accepted when its owner has looked at the commit and the checks of that step hold: watertight surface with named zones (surface steps); at most 500k cells, minimum orthogonal quality above 0.1 and maximum skewness below 0.9 (volume mesh); residuals below 1e-5 and mass balance error below 0.1 % (run). Owners: D1_*, D2_* — Hugo; H2 — Natalia Pérez; H1 — to be assigned (update this line when it changes). If a check fails, fix it in a **new** dated commit and say so in the message; do not rewrite the old one.

## If two people push at once
`git pull --rebase` will normally just work because each person edits a different `models/<MODEL>/<step>/` folder. The shared files are `docs/STATUS.md` and the per-model `README.md`; if Git reports a conflict there, keep both lines, then `git add` the file and `git rebase --continue`.
