# 05 — Open decisions

Defaults are set so the project can start. Change only if the team decides otherwise.

| # | Decision | Default | Basis |
|---|---|---|---|
| 1 | One patient or more | **4 geometries: 2 healthy + 2 with aneurysm** (decided 19/10/2026). Run one geometry fully first, then the rest. | See [06-geometries.md](06-geometries.md) |
| 1a | What to do with the aneurysm in the diseased models | **Three states, as in A1, A11, A12:** (i) healthy models; (ii) each diseased model with the **aneurysm virtually removed** (pre-aneurysm state), used to test whether the site that later formed an aneurysm already shows the high-risk signature and whether the healthy models show the same signature at the equivalent bifurcations; (iii) optionally the diseased model **with** the aneurysm, only to describe what the flow does after it forms (lower WSS in the dome, A1). **Decided 20/10/2026** by the team; the supervisor (Manal Barrouhou) agreed with the approach by e-mail and asked for supporting literature (04 §A-bis). Full plan in [08](08-model-matrix-and-aneurysm-removal.md). | 04 §A-bis, 08 |
| 1b | Blood model | **Carreau non-Newtonian** (decided 19/10/2026) | A9, A10 (03). Newtonian run kept as a comparison on one geometry. |
| 2 | Steady or pulsatile | **Steady** (cycle-averaged flow); pulsatile only if time remains | A4: steady with cycle-averaged inflow gave unbiased WSS |
| 3 | Where do flow and pressure come from | **Flow: A3 (9.9 mL/s total). Pressure: 0 Pa outlets (A1, A2).** | See 03 |
| 4 | WSS thresholds | **None fixed; compare relatively** | No validated 2022+ threshold found (04 §B) |
| 5 | ICA/BA flow ratio | **Split by inlet area** | Open gap in 04 §D; revisit if a source appears |
| 6 | Include PComAs | **Yes, if segmented** | A2: model completeness changes results |
