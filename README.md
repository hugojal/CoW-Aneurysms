# CoW-Aneurysms

CFD of Circle of Willis bifurcations and aneurysm susceptibility (Modelling of Organs and Systems, UPF). Six models in three states: healthy (H1, H2), diseased with aneurysm (D1_A, D2_A) and the same diseased models with the aneurysm virtually removed (D1_R, D2_R). Steady, laminar, rigid-wall, Carreau-blood simulations in Ansys Fluent.

## Project status
All six models were meshed with prism layers and solved in Fluent using steady Carreau flow and 9.9 mL/s total inflow. Browse the regenerated figures in the [plot gallery](results/plots/README.md), the convergence and WSS checks in the [six-model record](docs/17-mesh-quality-sensitivity-all-models-20261202.md), and the [final report](report/CoW_Final_Report_20261202.pdf). The [project status](docs/STATUS.md) tracks remaining limitations, including mesh independence.

## Repository map
| Folder | What |
|---|---|
| `models/<ID>/` | every model file, one subfolder per step: `0_input`, `1_surface`, `2_volume-mesh`, `3_fluent-setup`, `4_results` (R models also `0_aneurysm-removal`) |
| `tools/` | scripts that make the files; install notes in [tools/README.md](tools/README.md) |
| `docs/` | plan, parameters, literature, decisions, status; start at [CLAUDE.md](CLAUDE.md) |
| [`results/plots/`](results/plots/README.md) | simulation figures organized by topic, with the latest set identified |
| `results/comparison/` | cross-model data and source plots |
| `report/` | seminar deck, first-draft paper (`CoW_Group_First_Draft/`) results draft (`CoW_Group_Preliminary_Results_Draft/`) and preliminary report with all issues and questions (`CoW_Group_Preliminary_Report/`); each with LaTeX source, `.pdf` and `.zip` for Overleaf |
| `skills/`, `archive/` | agent skills, superseded files |

File names are `<MODEL>_<step>_<variant>_<date>`: the step in the name is the last step applied.

## How to contribute
**Push directly to `main`**, one commit per finished step of one model, with a message that starts `<MODEL> <step>:` (for example `D1_A volume-mesh: Fluent Meshing, 412k cells`). Run `git pull --rebase` before pushing and never force-push. After cloning run `git config core.hooksPath .githooks` (enforces the message format and size limits). Rules: [docs/09-repo-workflow.md](docs/09-repo-workflow.md).

## What to install
Python 3.11+ with the packages in `requirements.txt` (`python -m venv --system-site-packages .venv`, then `pip install -r requirements.txt`), **Ansys Fluent** (Student licence is enough: Fluent Meshing and solver), **Meshmixer** and **MeshLab** for surface work, **3D Slicer** for segmentation, **ParaView** for post-processing.

Raw datasets (IntrA, healthy MRA) are not in the repo; see [docs/06-geometries.md](docs/06-geometries.md).
