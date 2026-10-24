# 09 — Repository workflow

Repo: <https://github.com/hugojal/CoW-Aneurysms> (private). Rule in one line: **nobody pushes to `main`; each finished step of one model goes up on its own branch and is merged only after validation.**

## Branches
`main` holds only validated files. Everything else lives on a branch named

```
<MODEL>/<step>        e.g.  D1_A/volume-mesh    D2_R/aneurysm-removal    H1/surface-remesh
```

- `<MODEL>` is one of `H1`, `H2`, `D1_A`, `D1_R`, `D2_A`, `D2_R` (D1 = IntrA AN208, D2 = IntrA AN213; A = with aneurysm, R = aneurysm removed).
- `<step>` is the step just completed, one of:

| step | pipeline step ([02](02-pipeline.md)) | folder in `models/<MODEL>/` | file name |
|---|---|---|---|
| `segmentation` | 3a (healthy only) | `0_input/` | `<MODEL>_segmentation_<variant>_<date>.nii.gz` |
| `surface-clean` | 3b | `0_input/` | `<MODEL>_surface-clean_<date>.stl` |
| `aneurysm-removal` | 3d (R models) | `0_aneurysm-removal/` | `<MODEL>_filled-raw_<variant>_<date>.stl` |
| `surface-remesh` | 3c | `1_surface/` | `<MODEL>_surface-remesh_<date>.stl`, `<MODEL>_zones_<date>/`, openings JSON |
| `volume-mesh` | 4 | `2_volume-mesh/` | `<MODEL>_volume-mesh_<tool>_<date>.msh.h5` + `NOTES.md` |
| `fluent-setup` | 5 | `3_fluent-setup/` | `<MODEL>_fluent-setup_<date>.cas.h5` (small) + notes |
| `results` | 6 | `4_results/` | tables and figures, `<MODEL>_results_<what>_<date>.*` |

File names are `<MODEL>_<step>_<variant>_<date>`: the step in a name is the last step applied, so a file name says where the project is. Details: [../models/README.md](../models/README.md). Each model has its own `README.md` with a status table; update it in the same commit.

If the same step is redone, add the date: `D1_A/volume-mesh-20261105`.

## Doing a step (everyone)
```bash
git clone https://github.com/hugojal/CoW-Aneurysms.git
cd CoW-Aneurysms
git checkout main && git pull
git checkout -b D1_A/volume-mesh
# work in Meshmixer / MeshLab / Fluent Meshing, starting from the files of the previous step
git add models/D1_A/
git commit -m "D1_A volume-mesh: Fluent Meshing, 412k cells, min orthogonal quality 0.21"
git push -u origin D1_A/volume-mesh
```
Then open a pull request into `main`, or tell the model owner. **The previous step's file is the input**: take it from `main`, or from the previous step's branch if that is not merged yet (`git checkout -b D1_A/volume-mesh origin/D1_A/surface-remesh`).

## Rules
1. **Never push to `main`**, never force-push, never rewrite a branch someone else has started.
2. One model and one step per branch. Do not mix models.
3. **Never overwrite a file**: save a new file with the date suffix `_YYYYMMDD` and keep the old one.
4. Every step branch carries a short `NOTES.md` in the folder you worked in: tool and version, settings used, counts (faces or cells), quality numbers, anything unusual. The commit message gives the headline numbers.
5. Same recipe for all six models ([02](02-pipeline.md), [03](03-parameters.md), [08](08-model-matrix-and-aneurysm-removal.md)). If you must deviate, say so in `NOTES.md`.
6. Names and units: mm, ring frame, zone names exactly as in [models/README.md](../models/README.md). A mesh with different zone names cannot be compared.
7. **No raw third-party data in the repo** (`data/` is git-ignored: IntrA and the MRA images are licensed for research use, not redistribution) and **no patient identifiers**. Derived models of IntrA cases stay in this private repo only.
8. **Size:** GitHub rejects files over 100 MB; keep each file under 50 MB. Fluent `.dat.h5` and big `.cas.h5` go to the team drive; put only a link in `NOTES.md`.
9. Python tools: `python -m venv --system-site-packages .venv`, then `.venv/Scripts/pip install -r requirements.txt` (details in [../tools/README.md](../tools/README.md)).

## Merging (validation)
- A step is merged into `main` when the owner confirms that step's checks: watertight surface with named zones (surface steps); at most 500k cells, minimum orthogonal quality above 0.1 and maximum skewness below 0.9 (volume mesh); residuals below 1e-5 and mass balance error below 0.1 % (run).
- Owners (merge decision): D1_*, D2_* — Hugo; H1, H2 — to be assigned. Update this line when it changes.
- Use a normal merge, not squash, so the step history stays visible.

## Suggested GitHub setting (not applied)
Settings → Branches → protect `main`: require a pull request and block force pushes. Without it, rule 1 depends on discipline.
