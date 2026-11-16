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
2. **Healthy models:** H2 numbers from the last 14/11/2026 run (tetrahedra, same round-4 set-up, second left M2 restored, A2s split, superior cerebellar arteries removed; docs/10 I-15 to I-17).
   - **Outlet split** ACA / MCA / PCA 31.3 / 40.7 / 28.0 %. ACA is a little above the healthy range; MCA is still about 8-10 points below healthy and D2. This is reported as a limitation (docs/05 decision 15), so compare flow-dependent numbers in the MCA territory with care.
   - **What is in the model:** the left MCA bifurcation, but not the right one (one MCA outlet on that side).
   - The 12/11 numbers (6 outlets) are superseded; they are in `archive/superseded/H2/`.

   | H2 region | Angle (deg) | Mean WSS (Pa) | p99 | WSS / parent | Gradient p99 (Pa/mm) | Static pressure at the apex (Pa) | Velocity in front of the apex (m/s) |
   |---|---|---|---|---|---|---|---|
   | ICA end L | 139 | 5.34 | 13.2 | 1.16 | 8.2 | 624 | 0.09 |
   | ICA end R | 150 | 7.25 | 19.3 | 1.10 | 13.5 | 791 | 0.30 |
   | MCA split L | 91 | 5.54 | 14.3 | 1.17 | 11.2 | 592 | 0.29 |
   | basilar tip | 127 | 3.91 | 10.7 | 1.30 | 5.3 | 738 | 0.26 |

   - **ICA ends:** in the range of the diseased models' non-aneurysm ICA ends (6.0-10.5 Pa mean). The WSS relative to the parent is higher (1.1-1.2 vs 0.6-0.9).
   - **Left MCA split:**
     - Mean WSS 5.5 Pa, close to D2's non-aneurysm MCA split (6.7 Pa) and below D1's (12-13 Pa). Relative to the parent it is 1.17.
     - Its branch flow passes the 10 % check: 37 % to MCA_L_1 and 63 % to MCA_L_2.
   - **Branch-flow checks:** the left ICA end (MCA 65 / A1 35 %) and the basilar tip (P1 L 56 / R 44 %) now pass too; the right ICA end fails (its PCom carries flow between the planes).
   - **Angles vs 12/11:** the ICA-end and basilar-tip angles moved by 2-6 deg after the second smoothing pass.
   - **Not comparable:** wall pressures are lower than on 12/11 (one more outlet at 0 Pa), so compare them only within H2.
   - H1 has a new segmentation (07/11/2026) but no surface yet.
   - **Files:**
     - `results/comparison/roi_metrics_H2_preliminary-round4_sca-removed_20261114.json`, `results/comparison/fig_centrelines_H2_sca-removed_20261114.png`;
     - `models/H2/4_results/*_sca-removed_20261114*`.
   - **H1** (16/11/2026, tube-rebuild surface, 95 iterations; docs/10 I-20; 30 mm crop, open ring on the left): outlet split ACA / MCA / PCA 20.0 / 46.5 / 33.5 %.

     | H1 region | Angle (deg) | Mean WSS (Pa) | WSS / parent | Branch flow (check) |
     |---|---|---|---|---|
     | ICA end L | 104 | 9.73 | 1.03 | MCA 60 / A1 40 % (passes) |
     | ICA end R | 116 | 7.30 | 0.77 | MCA 80 / A1 20 % (passes) |
     | MCA split L | 114 | 11.14 | 1.15 | M2 67 / 33 % (passes) |
     | basilar tip | 109 | 10.33 | 1.34 | P1 L 53 / R 47 % (passes) |

     - H1 is loaded more than H2 in absolute terms (wall mean 6.9 vs 4.3 Pa; its inlets are small, so the inlet velocity is 0.38 m/s), and its ICA-end WSS (9.7 and 7.3 Pa) lies between D2's (6.0-7.2 Pa) and D1's (10.2-10.5 Pa). Relative to the parent artery the ICA ends are 0.8-1.0, like D2, not 1.1-1.2 as in H2.
     - Its bifurcation angles (104-116 deg) are narrower than H2's and D1/D2's ICA ends (136-150 deg),. Not explained yet; the 30 mm crop and the coiled ICAs both change where the junction angle is measured.
     - Files: `results/comparison/roi_metrics_H1_preliminary-round4_tube-rebuild_20261116.json`, `models/H1/4_results/*_tube-rebuild_20261116*`.
3. **With vs without the aneurysm (A vs R at the site):** the dome is a low-stress pocket in both patients (mean WSS 0.85 Pa in D1, 3.9 Pa in D2; 0.05 and 0.49 x the parent artery), against 5.4 and 11.8 Pa on the rebuilt patch. The flow away from the site hardly changes (outlet split, other bifurcations within a few %). Same direction as A1/A17.
4. **Does the smaller-angle daughter carry the higher WSS?** Yes at 9 of the 10 bifurcations of the R models (exception: D1 MCA split L). At the ICA ends this is the MCA, which also takes about 70 % of the flow, so it partly reflects flow, not only angle. Where the flow split passed its check (7 bifurcations), the smaller-angle daughter also took the larger share of the flow at all 7.
   - Aneurysm direction: in both patients the aneurysm points towards the larger-angle daughter (docs/10), unlike A1's majority. Two cases only.

## Right MCA split in both healthy models (16/11/2026, supersedes the H1 and H2 numbers above)
Both healthy models now have an MCA bifurcation on the right (docs/10 I-21; tables in `models/H1/README.md` and `models/H2/README.md`). Like-for-like with D2's aneurysm site (the right MCA bifurcation):

| MCA split R | Angle (deg) | Mean WSS (Pa) | WSS / parent |
|---|---|---|---|
| D2_R (aneurysm site) | 132 | 9.2 | 1.12 |
| D1_R | 133 | 11.9 | 0.96 |
| H1 | 142 | 15.8 | 1.10 |
| H2 | 54 | 11.1 | 2.61 |

- **D2's site is not unusual next to the healthy models:** its angle (132 deg) is between H2's (54) and H1's (142), its relative WSS (1.12) equals H1's (1.10), and its absolute WSS is lower than both healthy right splits. The earlier reading (wider than the healthy left splits) compared different sides.
- **H2's right split** is narrow (54 deg) and its relative WSS (2.61) is inflated by a slow, wide parent and narrow daughters; H1's second daughter is 1 mm wide. Both are observations from single, imperfect healthy anatomies, not a test.
- Updated values at the other bifurcations: H1 ICA ends 109 / 122 deg (rel. 0.97 / 0.85), MCA split L 114 deg (1.17), basilar tip 109 deg (1.31); H2 ICA ends 143 / 144 deg (1.13 / 1.09), MCA split L 89 deg (1.11), basilar tip 120 deg (1.30).

## Both healthy models on the flat map and in the comparison (16/11/2026)
- **Map:** `results/comparison/cow_map/*_20261116.png` (six models; H1 has no left PCom and no right M2s, shown dotted). `cow_map.py` now takes the midline from the midpoint of the two ICA ends (H1's ring frame is not centred on the midline) and keeps an AComm of 0.3 mm or more; the other five maps are unchanged.
- **MCAs:** averaged over the M1s and M2s the WSS is 1.7 times the model mean in D1_R and D2_R, 1.2 in H1 and 1.3 in H2 (with the right MCA split in both).
- **D2's MCA split:** compared with the healthy right splits (see the section above), not unusual: 132 deg against 142 (H1) and 54 (H2), relative WSS 1.12 against 1.10 and 2.61.
- **D1's ICA end:** relative WSS 0.60 against 0.77-1.16 in the healthy ICA ends: the lowest of all; its angle (142 deg) is within the healthy range (104-150 deg).
- **The healthy models differ** (wall mean 6.9 vs 4.3 Pa, outlet split 20/46/34 vs 31/41/28 %): treat differences of the size between them as within healthy spread.
- Figures: `fig_*_h1-h2_20261116.png` (flow split, ring WSS, bifurcation compare) from `healthy_comparison.py`.

## Still missing to answer the questions fully
- Mesh-independence test (results can change on a finer mesh); mesh quality decision (supervisor).
- Healthy models (question 2).
- Sensitivity of the answers to the definitions: ROI size, angle reach (2-4 mm changes angles by up to 20 deg), patch definition.
- Optional: second fill for one R model (08 §4), fixed inflow shares for D1 (decision 5).

## Standard 2D map of the Circle of Willis (14/11/2026)
`tools/postproc/cow_map.py` draws every model on one template (top view, anterior up, labelled left on the right). Each vessel segment (ICA, M1, M2, A, AComm, PCom, BA, P) is found on the centreline network between fixed landmarks. Its wall is unrolled into a strip: along the vessel, and around it (the strip's centre line is the wall facing the ring centre).

The figures are in `results/comparison/cow_map/`, together with the per-model grids and the segment lengths and diameters:
- `fig_cow_map_wss_*`, `fig_cow_map_wssnorm_*`, `fig_cow_map_pressure_*`: WSS, WSS relative to the model's mean, and wall pressure, for the five models;
- `fig_cow_map_diff_*`: D1_R − H2 and D2_R − H2 (relative WSS), and the effect of the aneurysm (A − R);
- `fig_cow_paths_*`: WSS along ICA → M1 → M2 and BA → P1/P2;
- `fig_bifurcation_scatter_*`: angle against WSS relative to the parent, at all bifurcations of all models.

**First reading:**
- The aneurysm changes the wall only around itself (A − R is white elsewhere).
- **D1:** the aneurysm sits at the origin of the left PCom on the ICA. It maps there, not at the ICA–MCA–ACA split, which supports the side-wall reading.
- **Against H2, both patients load their MCAs and the wall near the ICA termini more,** relative to their own mean.
- **H2's left P1 carries almost no shear** (the PComs feed its PCAs).
- **Scatter:** both MCA-type aneurysm sites (D2) sit with the wide, loaded bifurcations; D1's site is the least loaded ICA end of all models.

**Caveats:**
- Point-to-point differences between different anatomies are noisy (the circumferential reference only roughly aligns), so read them at segment scale.
- Segments missing in a model are drawn as dotted grey lines. Checked on the centreline network (14/11/2026):
  - **D2's left PCom is absent** already in the input surface (`0_input`), so the pipeline did not lose it. The path from the left ICA end to the basilar tip goes round through the AComm and the right PCom (82 mm).
  - **H1's left PCom is absent** in its MRA (docs/05 limitations); the AComm and the right PCom are in the model.
  - **The AComm is very short in D1 and D2** (1.7 and 0.8 mm: the A1s almost meet). The A segments now stay on their own side of the midline, so the AComm is mapped.
  - **H2's AComm** was hidden by its fused A2 outlet. After the A2 split (14/11, docs/10 I-16) it is mapped.
  - **H2 has no right M2s** (one MCA_R outlet; the side branch is about 1.0 mm).
