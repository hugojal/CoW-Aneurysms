# 12 — Bifurcation metrics and the plan questions (diseased models, round 4)

Written 06/11/2026. Answers the questions of [08](08-model-matrix-and-aneurysm-removal.md) §2 for the four diseased models with the round-4 runs (preliminary: mesh quality and mesh independence open, 0 Pa outlets, docs/10). Question 2 (healthy models) cannot be answered yet.

## How the numbers were made
| Step | Script | Output |
|---|---|---|
| Centrelines, five main bifurcations (ICA ends L/R, MCA splits L/R, basilar tip), angle between daughters at 3 mm (range 2-4 mm in docs/10), diameters | `tools/postproc/bifurcation_angles.py` | `models/<ID>/4_results/<ID>_results_bifurcation-angles_20261101.json` |
| Apex (wall point closest to the bisector of the daughters, within 1.5 parent diameters of the junction); ROI = wall within 1.5 parent diameters of the apex (08 rule); mean and 99th-percentile WSS; WSS relative to the parent artery (wall 1-4 radii upstream); 99th-percentile WSS gradient along the wall; static wall pressure at the apex; mean WSS on each daughter (1 radius + 3 mm downstream); dome (A) and rebuilt patch (R: R wall inside the dome's neck line) | `tools/postproc/roi_metrics.py` | `results/comparison/roi_metrics_preliminary-round4_20261101.json`, `fig_site_ranking_*.png` |
| Velocity, static and total pressure 0.5 parent radius in front of the apex; flow in parent and daughters through planes (connected piece of the cut); check: daughters add up to the parent within 10 % | `tools/fluent-setup/sample_bifurcations.py` (reads case and data, nothing solved) | `models/<ID>/4_results/<ID>_results_bifurcation-flow_preliminary-round4_20261101.json` |

The single-cell maximum WSS is not used (mesh dependent); "peak" = 99th percentile. The flow split fails the 10 % check at the three basilar tips that could be checked (D1_R, D2_A, D2_R) and at D1_A MCA R and D1_R ICA end L: those splits are not used.

## R models (anatomy before the aneurysm)
| Model | Region | Mean WSS (Pa) | p99 WSS | WSS / parent | Gradient p99 (Pa/mm) | Total pressure in front of the apex (Pa) | Velocity there (m/s) |
|---|---|---|---|---|---|---|---|
| D1_R | ICA end L (aneurysm side) | 10.2 | 27.8 | 0.60 | 55 | 741 | 0.27 |
| | rebuilt patch (7.3 mm²) | **5.4** | 10.5 | **0.32** | 22 | | |
| | ICA end R (opposite side) | 10.5 | 30.3 | 0.67 | 55 | 589 | 0.26 |
| | MCA split L / R | 12.7 / 11.9 | 40.6 / 32.8 | 1.17 / 0.96 | 63 / 44 | 917 / 246 | 0.46 / 0.19 |
| | basilar tip | 4.9 | 15.7 | 1.52 | 33 | 945 | 0.22 |
| D2_R | MCA split R (aneurysm side) | 9.2 | 28.4 | 1.12 | 40 | 420 | 0.69 |
| | rebuilt patch (21.3 mm²) | **11.8** | **30.7** | **1.45** | **49** | | |
| | MCA split L (opposite side) | 6.7 | 19.5 | 0.95 | 30 | 375 | 0.62 |
| | ICA end L / R | 6.0 / 7.2 | 13.8 / 14.2 | 0.74 / 0.94 | 14 / 19 | 474 / 519 | 0.23 / 0.36 |
| | basilar tip | 2.4 | 7.7 | 0.75 | 12 | 423 | 0.14 |

## Answers
1. **Is the aneurysm site a hotspot before the aneurysm (R models)?**
   - **D2 (MCA bifurcation): yes.** The rebuilt patch has the highest mean WSS, the highest 99th-percentile WSS, the highest WSS relative to its parent artery and the highest WSS gradient of all six regions of the model, and its bifurcation is more loaded than the same bifurcation on the other side (also higher total pressure and velocity in front of the apex). The bifurcation is also much wider than the opposite one (132 vs 50 deg).
   - **D1 (ICA terminus): no.** The rebuilt patch is a low-WSS spot (0.32 x its parent artery), and the aneurysm-side ICA end is not different from the opposite one. Only the total pressure in front of the apex is higher on the aneurysm side, which follows from the left ICA carrying more of the inflow (52 % vs 40 %). The aneurysm sits beside the junction, on the wall of the terminal ICA, which behaves more like a sidewall aneurysm. 08 states that a non-hotspot is not a failure (A12: hotspots are neither necessary nor sufficient).
2. **Healthy models:** first H2 numbers (run 12/11/2026, tetrahedra, same round-4 set-up). Not yet a fair comparison, because H2's MCA territory is under-perfused (one 2 mm outlet per MCA, MCA share 33 % instead of about 50 %, docs/10). Its MCA bifurcations are outside the model.

   | H2 region | Mean WSS (Pa) | p99 | WSS / parent | Gradient p99 (Pa/mm) | Static pressure at the apex (Pa) | Velocity in front of the apex (m/s) |
   |---|---|---|---|---|---|---|
   | ICA end L | 5.28 | 12.7 | 1.04 | 5.7 | 1074 | 0.11 |
   | ICA end R | 7.23 | 18.2 | 1.16 | 15.3 | 1152 | 0.29 |
   | basilar tip | 2.45 | 3.2 | 0.93 | 1.3 | 962 | 0.06 |

   - The ICA ends of H2 are in the range of the diseased models' non-aneurysm ICA ends (6.0-10.5 Pa mean; WSS / parent 0.6-0.9). The relative WSS is a bit higher.
   - None of H2's three branch-flow splits passes the 10 % check: the PComs carry flow between the planes; at the basilar tip almost none goes through the P1s. Not used.
   - H1 has a new segmentation (07/11/2026) but no surface yet.
   - Files: `results/comparison/roi_metrics_H2_preliminary-round4_20261112.json`, `models/H2/4_results/`.
3. **With vs without the aneurysm (A vs R at the site):** the dome is a low-stress pocket in both patients (mean WSS 0.85 Pa in D1, 3.9 Pa in D2; 0.05 and 0.49 x the parent artery), against 5.4 and 11.8 Pa on the rebuilt patch. The flow away from the site hardly changes (outlet split, other bifurcations within a few %). Same direction as A1/A17.
4. **Does the smaller-angle daughter carry the higher WSS?** Yes at 9 of the 10 bifurcations of the R models (exception: D1 MCA split L). At the ICA ends this is the MCA, which also takes about 70 % of the flow, so it partly reflects flow, not only angle. Where the flow split passed its check (7 bifurcations), the smaller-angle daughter also took the larger share of the flow at all 7.
   - Aneurysm direction: in both patients the aneurysm points towards the larger-angle daughter (docs/10), unlike A1's majority. Two cases only.

## Still missing to answer the questions fully
- Mesh-independence test (results can change on a finer mesh); mesh quality decision (supervisor).
- Healthy models (question 2).
- Sensitivity of the answers to the definitions: ROI size, angle reach (2-4 mm changes angles by up to 20 deg), patch definition.
- Optional: second fill for one R model (08 §4), fixed inflow shares for D1 (decision 5).
