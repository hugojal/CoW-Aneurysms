# Mesh quality rerun — 02/12/2026

This rerun uses the zoned surfaces from the report's round-4 cases, including the restored right MCA split for H1 and H2. It uses three nominal wall prism layers with a 0.04 mm first height and the round-4 steady Carreau solver settings. The healthy models use smaller maximum tetrahedral cell lengths to reduce the cell-count gap. The comparison uses actual solver cell counts. The round-4 patient meshes were converted to polyhedra. The new meshes were solved directly, so their written and solved counts are equal.

## Acceptance criteria

- At most 500,000 volume cells, minimum orthogonal quality greater than 0.1 and maximum volume-cell skewness below 0.9. The mesher reports the extrema on all volume cells after any mesh-improvement operation. The solver checks the final mesh and reports the count, minimum orthogonal quality and maximum aspect ratio again. [Project criteria](09-repo-workflow.md) · [Ansys volume-mesh quality reporting](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_tcl/tgd_api_utility_report.html)
- The solver uses a 9.9 mL/s total parabolic inflow, split by inlet area, and 0 Pa gauge pressure at every outlet. Each of the four scaled residuals must be below 10⁻⁵. The mass balance error is the absolute net mass flow divided by total inlet mass flow, expressed as a percentage, and must be below 0.1%. [Solver and boundary conditions](03-parameters.md)

## Round-4 reference

The saved solver transcripts give the volume-cell counts and minimum orthogonal qualities. Fluent Meshing 2026 R1 reread the mesh from each saved `.cas.h5` and measured maximum volume-cell skewness and aspect ratio with the same diagnostic used for the rerun meshes. Values for the patient models are from after conversion to polyhedra. [Full baseline measurements](../results/comparison/mesh_quality_round4_20261202.json)

- H1 — 247,266 cells, minimum orthogonal quality 0.110423, maximum skewness 0.889577, maximum aspect ratio 37.4875. [Transcript](../models/H1/3_fluent-setup/H1_fluent-setup_transcript_preliminary-round4_tube-rebuild_mca-split_20261116.txt)
- H2 — 262,502 cells, minimum orthogonal quality 0.119994, maximum skewness 0.880006, maximum aspect ratio 29.7439. [Transcript](../models/H2/3_fluent-setup/H2_fluent-setup_transcript_preliminary-round4_mca-split_20261116.txt)
- D1_A — 496,347 cells, minimum orthogonal quality 0.0215210, maximum skewness 0.978479, maximum aspect ratio 133.168. [Transcript](../models/D1_A/3_fluent-setup/D1_A_fluent-setup_transcript_preliminary-round4_20261101.txt)
- D1_R — 495,030 cells, minimum orthogonal quality 0.100108, maximum skewness 0.899892, maximum aspect ratio 63.7997. [Transcript](../models/D1_R/3_fluent-setup/D1_R_fluent-setup_transcript_preliminary-round4_20261101.txt)
- D2_A — 514,543 cells, minimum orthogonal quality 0.00394850, maximum skewness 0.996052, maximum aspect ratio 520.022. [Transcript](../models/D2_A/3_fluent-setup/D2_A_fluent-setup_transcript_preliminary-round4_20261101.txt)
- D2_R — 506,608 cells, minimum orthogonal quality 0.00323462, maximum skewness 0.996765, maximum aspect ratio 659.225. [Transcript](../models/D2_R/3_fluent-setup/D2_R_fluent-setup_transcript_preliminary-round4_20261101.txt)

## Refined volume meshes

- H1 — 485,142 cells (+96.2%), minimum orthogonal quality 0.128533, maximum volume-cell skewness 0.871467. [Meshing settings](../models/H1/2_volume-mesh/NOTES.md)
- H2 — 479,885 cells (+82.8%), minimum orthogonal quality 0.122128, maximum volume-cell skewness 0.877872. [Meshing settings](../models/H2/2_volume-mesh/NOTES.md)
- D1_A — 468,372 cells, minimum orthogonal quality 0.113100, maximum volume-cell skewness 0.886900. [Meshing settings](../models/D1_A/2_volume-mesh/NOTES.md)
- D1_R — 416,838 cells, minimum orthogonal quality 0.106415, maximum volume-cell skewness 0.893585. [Meshing settings](../models/D1_R/2_volume-mesh/NOTES.md)
- D2_A — 466,044 cells, minimum orthogonal quality 0.120011, maximum volume-cell skewness 0.879989. [Meshing settings](../models/D2_A/2_volume-mesh/NOTES.md)
- D2_R — 448,317 cells, minimum orthogonal quality 0.120005, maximum volume-cell skewness 0.879995. [Meshing settings](../models/D2_R/2_volume-mesh/NOTES.md)

All six meshes pass the project limits. Across the six models, the largest-to-smallest cell-count ratio fell from 2.08 to 1.16. The refined meshes range from 416,838 to 485,142 cells. They have minimum orthogonal qualities from 0.1064 to 0.1285 and maximum volume-cell skewness values from 0.8715 to 0.8936.

## Fluent reruns

- H1 converged in 327 iterations, with a final continuity residual of 9.9684 × 10⁻⁶ and 0.00000530% mass imbalance. The mean wall WSS was 7.418 Pa and mean wall static pressure was 1057.1 Pa. [JSON summary](../models/H1/3_fluent-setup/H1_fluent-setup_summary_mesh-quality_20261202.json) · [Solver transcript](../models/H1/3_fluent-setup/H1_fluent-setup_transcript_mesh-quality_20261202.txt)
- H2 converged in 132 iterations, with a final continuity residual of 9.9583 × 10⁻⁶ and 0.00002194% mass imbalance. The mean wall WSS was 4.474 Pa and mean wall static pressure was 738.0 Pa. [JSON summary](../models/H2/3_fluent-setup/H2_fluent-setup_summary_mesh-quality_20261202.json) · [Solver transcript](../models/H2/3_fluent-setup/H2_fluent-setup_transcript_mesh-quality_20261202.txt)
- D1_A converged in 97 iterations, with a final continuity residual of 9.8282 × 10⁻⁶ and 0.00002104% mass imbalance. The mean wall WSS was 5.334 Pa and mean wall static pressure was 912.2 Pa. [JSON summary](../models/D1_A/3_fluent-setup/D1_A_fluent-setup_summary_mesh-quality_20261202.json) · [Solver transcript](../models/D1_A/3_fluent-setup/D1_A_fluent-setup_transcript_mesh-quality_20261202.txt)
- D1_R converged in 97 iterations, with a final continuity residual of 9.2108 × 10⁻⁶ and 0.00002120% mass imbalance. The mean wall WSS was 5.325 Pa and mean wall static pressure was 909.0 Pa. [JSON summary](../models/D1_R/3_fluent-setup/D1_R_fluent-setup_summary_mesh-quality_20261202.json) · [Solver transcript](../models/D1_R/3_fluent-setup/D1_R_fluent-setup_transcript_mesh-quality_20261202.txt)
- D2_A converged in 99 iterations, with a final continuity residual of 9.9594 × 10⁻⁶ and 0.00003177% mass imbalance. The mean wall WSS was 4.222 Pa and mean wall static pressure was 505.9 Pa. [JSON summary](../models/D2_A/3_fluent-setup/D2_A_fluent-setup_summary_mesh-quality_20261202.json) · [Solver transcript](../models/D2_A/3_fluent-setup/D2_A_fluent-setup_transcript_mesh-quality_20261202.txt)
- D2_R converged in 99 iterations, with a final continuity residual of 9.2733 × 10⁻⁶ and 0.00000741% mass imbalance. The mean wall WSS was 4.244 Pa and mean wall static pressure was 507.3 Pa. [JSON summary](../models/D2_R/3_fluent-setup/D2_R_fluent-setup_summary_mesh-quality_20261202.json) · [Solver transcript](../models/D2_R/3_fluent-setup/D2_R_fluent-setup_transcript_mesh-quality_20261202.txt)

All six Fluent mesh checks passed. The runs converged in 97–327 iterations with all four scaled residuals below 10⁻⁵ and a maximum mass imbalance of 0.00003177%. The saved cases retained their round-4 inlet and outlet names. Recomputing each cap area from the saved model coordinates gave maximum absolute changes of 0.30% for H1, 0.78% for H2, 2.07% for D1_A, 1.92% for D1_R, 2.74% for D2_A and 2.19% for D2_R, relative to their round-4 solver cases.

To reproduce a solve, use `tools/fluent-setup/setup_steady_cow.py MODEL MESH OPENINGS OUTPUT_DIR --profile parabolic --tag TAG` with the dated refined mesh and the model's round-4 openings JSON. D1_R uses the D1_A openings JSON and D2_R uses `D2_R_openings_aca2-open_20261101.json`. Use a fresh tag for each repeat. The local case/data files are under `models/<ID>/3_fluent-setup/`. The matching solver transcripts, summaries and inlet profiles are versioned on the branch.

## Patient mesh trials

These three trials used uniform three-layer prisms with a 0.04 mm first height and Fluent's volume quality improvement. They missed the two cell-shape limits and were excluded from the solver batch.

- D1_A — 416,691 cells, minimum orthogonal quality 0.00104015, maximum volume-cell skewness 0.998960.
- D2_A — 435,347 cells, minimum orthogonal quality 0.0427695, maximum volume-cell skewness 0.957230.
- D2_R — 422,177 cells, minimum orthogonal quality 0.0488480, maximum volume-cell skewness 0.951152.

Enabling stair-stepping on exposed prism quadrilaterals removed the need for transition pyramids at those exposed faces. A 0.39 mm minimum surface size passed the cell-shape limits for D1_A, D2_A and D2_R. Those candidates had 502,029, 535,929 and 515,315 cells, respectively, so their surface sizing was adjusted again to meet the cell-count limit. [Fluent volume meshing options](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/flu_ug/tgd_user_workflow_guided_tasks_vol_mesh_gen.html)

The final report's round-4 flow figures refer to the round-4 solutions. The quality checks above concern the new meshes. A mesh-independence assessment requires a separate refinement series on the same anatomy and a comparison of the selected local flow and WSS metrics.

The [D1_R follow-up](16-d1-r-mesh-quality-sensitivity-20261202.md) records the stricter prism-transition repair and the fixed-region WSS comparison.

The [six-model follow-up](17-mesh-quality-sensitivity-all-models-20261202.md) reports the same checks for the full model set.
