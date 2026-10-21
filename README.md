# CoW-Aneurysms

CFD of Circle of Willis bifurcations and aneurysm susceptibility (Modelling of Organs and Systems, UPF). Six models in three states: healthy (H1, H2), diseased with aneurysm (D1_A, D2_A) and the same diseased models with the aneurysm virtually removed (D1_R, D2_R). Steady, laminar, rigid-wall, Carreau-blood simulations in Ansys Fluent.

- Start with [CLAUDE.md](CLAUDE.md) (reading order for people and agents) and [docs/STATUS.md](docs/STATUS.md).
- **How to contribute: [docs/09-repo-workflow.md](docs/09-repo-workflow.md).** Short version: never push to `main`; push each finished step of a model to a branch named `<MODEL>/<step>` (for example `D1_A/volume-mesh`).
- Raw datasets (IntrA, healthy MRA) are not in the repo; see [docs/06-geometries.md](docs/06-geometries.md).
