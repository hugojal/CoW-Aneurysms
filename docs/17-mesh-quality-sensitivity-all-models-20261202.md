# Mesh quality and wall shear stress sensitivity across all six models

## Method

The reference for each comparison is the corresponding 02/12/2026 mesh and solution from the [first quality rerun](15-mesh-quality-rerun-20261202.md). The follow-up uses the same zoned geometries, three nominal wall prism layers and the same steady Carreau Fluent setup. The trial targets were minimum orthogonal quality above 0.15, maximum volume-cell skewness below 0.85 and at most 500,000 volume cells. Fluent Meshing reports the extrema and counts in the flagged ranges. The maps use the average of each flagged reference cell's vertices, stored in metres for ParaView. [D1_R study and method](16-d1-r-mesh-quality-sensitivity-20261202.md)

Each model uses the same wall regions in both solutions. The five bifurcation spheres are centred at their reference apices with radii of 1.5 parent diameters. The patient variants also use a 4 mm sphere around the saved aneurysm neck position. The mean and 99th percentile of wall shear stress (WSS) are weighted by wall-face area, with faces assigned by their centres.

These are paired mesh-quality sensitivity comparisons. A formal mesh-independence study remains open.

## Mesh quality

All six models met both trial quality targets, with zero flagged cells by either criterion in each repaired mesh. The five follow-up meshes in this batch retained their reference cell counts. D1_R, the pilot, used 6.2% more cells. D1_A used a Fluent improvement target of 0.19 to reach the trial thresholds. OQ denotes orthogonal quality.

- **H1** — 485,142 cells. Minimum OQ 0.1285 → 0.1604, maximum skewness 0.8715 → 0.8396. Reference flagged counts were 13 by OQ and 13 by skewness. [Quality measurements](../models/H1/4_results/H1_results_mesh-quality-sensitivity_prism-repair_20261202.json) · [ParaView map](../models/H1/4_results/H1_results_low-quality-cells_mesh-quality_20261202.vtp)
- **H2** — 479,885 cells. Minimum OQ 0.1221 → 0.1606, maximum skewness 0.8779 → 0.8394. Reference flagged counts were 8 by OQ and 8 by skewness. [Quality measurements](../models/H2/4_results/H2_results_mesh-quality-sensitivity_prism-repair_20261202.json) · [ParaView map](../models/H2/4_results/H2_results_low-quality-cells_mesh-quality_20261202.vtp)
- **D1_A** — 468,372 cells. Minimum OQ 0.1131 → 0.1607, maximum skewness 0.8869 → 0.8393. Reference flagged counts were 703 by OQ and 702 by skewness. [Quality measurements](../models/D1_A/4_results/D1_A_results_mesh-quality-sensitivity_prism-repair_20261202.json) · [ParaView map](../models/D1_A/4_results/D1_A_results_low-quality-cells_mesh-quality_20261202.vtp)
- **D1_R** — 442,503 cells. Minimum OQ 0.1064 → 0.1578, maximum skewness 0.8936 → 0.8422. Reference flagged counts were 507 by OQ and 506 by skewness. [Quality measurements](../models/D1_R/4_results/D1_R_results_mesh-quality-sensitivity_prism-repair_20261202.json) · [ParaView map](../models/D1_R/4_results/D1_R_results_low-quality-cells_mesh-quality_20261202.vtp)
- **D2_A** — 466,044 cells. Minimum OQ 0.1200 → 0.1573, maximum skewness 0.8800 → 0.8427. Reference flagged counts were 621 by OQ and 618 by skewness. [Quality measurements](../models/D2_A/4_results/D2_A_results_mesh-quality-sensitivity_prism-repair_20261202.json) · [ParaView map](../models/D2_A/4_results/D2_A_results_low-quality-cells_mesh-quality_20261202.vtp)
- **D2_R** — 448,317 cells. Minimum OQ 0.1200 → 0.1528, maximum skewness 0.8800 → 0.8472. Reference flagged counts were 587 by OQ and 587 by skewness. [Quality measurements](../models/D2_R/4_results/D2_R_results_mesh-quality-sensitivity_prism-repair_20261202.json) · [ParaView map](../models/D2_R/4_results/D2_R_results_low-quality-cells_mesh-quality_20261202.vtp)

## Fluent reruns and local WSS

All six Fluent checks passed and all six runs converged with the four scaled residuals below 10⁻⁵. The largest mass imbalance was 0.00005235%.

Across the five follow-up models, the largest absolute changes were 0.12% for regional mean WSS and 0.56% for regional 99th-percentile WSS, both at the D2_R left MCA bifurcation. Across all six models, the largest regional mean WSS change was +1.99% at the former aneurysm neck in D1_R. The largest 99th-percentile change was +6.87% at its basilar tip.

- **H1** — converged in 326 iterations. Largest regional mean WSS change −0.0044% at the left ICA terminus. Largest regional 99th-percentile change +0.0025% at the basilar tip. [Regional values](../models/H1/4_results/H1_results_wss-sensitivity_prism-repair_20261202.json) · [Fluent summary](../models/H1/3_fluent-setup/H1_fluent-setup_summary_prism-repair_20261202.json)
- **H2** — converged in 134 iterations. Largest regional mean WSS change +0.0012% at the left MCA bifurcation. Largest regional 99th-percentile change +0.0018% at the right MCA bifurcation. [Regional values](../models/H2/4_results/H2_results_wss-sensitivity_prism-repair_20261202.json) · [Fluent summary](../models/H2/3_fluent-setup/H2_fluent-setup_summary_prism-repair_20261202.json)
- **D1_A** — converged in 99 iterations. Largest regional mean WSS change +0.05% at ICA terminus L. Largest regional 99th-percentile change +0.09% at MCA bifurcation R. [Regional values](../models/D1_A/4_results/D1_A_results_wss-sensitivity_prism-repair_20261202.json) · [Fluent summary](../models/D1_A/3_fluent-setup/D1_A_fluent-setup_summary_prism-repair_20261202.json)
- **D1_R** — converged in 103 iterations. Largest regional mean WSS change +1.99% at Left ICA at former aneurysm neck. Largest regional 99th-percentile change +6.87% at Basilar tip. [Regional values](../models/D1_R/4_results/D1_R_results_wss-sensitivity_prism-repair_20261202.json) · [Fluent summary](../models/D1_R/3_fluent-setup/D1_R_fluent-setup_summary_prism-repair_20261202.json)
- **D2_A** — converged in 99 iterations. Largest regional mean WSS change +0.04% at MCA bifurcation L. Largest regional 99th-percentile change -0.19% at ICA terminus R. [Regional values](../models/D2_A/4_results/D2_A_results_wss-sensitivity_prism-repair_20261202.json) · [Fluent summary](../models/D2_A/3_fluent-setup/D2_A_fluent-setup_summary_prism-repair_20261202.json)
- **D2_R** — converged in 97 iterations. Largest regional mean WSS change +0.12% at MCA bifurcation L. Largest regional 99th-percentile change +0.56% at MCA bifurcation L. [Regional values](../models/D2_R/4_results/D2_R_results_wss-sensitivity_prism-repair_20261202.json) · [Fluent summary](../models/D2_R/3_fluent-setup/D2_R_fluent-setup_summary_prism-repair_20261202.json)
