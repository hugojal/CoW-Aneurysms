# D1_R prism-transition repair and WSS sensitivity

## Mesh quality

The D1_R follow-up used the same zoned geometry, three nominal wall prism layers and 0.04 mm first height. It used stair-stepping on exposed prism quadrilaterals, a 0.43–0.95 mm surface size range and an orthogonal-quality improvement target of 0.16. Cell count increased from 416,838 to **442,503** (+6.2%). The largest absolute change in any inlet or outlet cap area was 0.395%. [Meshing settings and files](../models/D1_R/2_volume-mesh/NOTES.md)

- Minimum orthogonal quality increased from **0.106415 to 0.157846**. The number of volume cells below 0.15 fell from **507 to zero**.
- Maximum volume-cell skewness fell from **0.893585 to 0.842154**. The number of volume cells above 0.85 fell from **506 to zero**.
- Mean orthogonal quality was 0.7225 before and 0.7240 after. Mean skewness was 0.2757 before and 0.2742 after. The strongest change was at the low-quality end of the distribution.

Counts and extrema are from Fluent Meshing's volume-cell distribution and limits reports. The thresholds of 0.15 and 0.85 are trial criteria for this comparison. [Ansys report utilities](https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/flu_tcl/tgd_api_utility_report.html)

Fluent's cell lists identified **507 unique flagged cells** in the reference mesh. Of these, **291 were pyramids**, 156 tetrahedra and 60 prisms. The centres of **502** were within 0.2 mm of the wall. The fixed WSS spheres contained 62 flagged centres at the left ICA terminus and five at the basilar tip. The point map places each flag at the average of its cell vertices and uses metres for overlay in ParaView. [Point map](../models/D1_R/4_results/D1_R_results_low-quality-cells_mesh-quality_20261202.vtp) · [Quality diagnostics](../models/D1_R/4_results/D1_R_results_mesh-quality-sensitivity_prism-repair_20261202.json)

## Fluent rerun and local wall shear stress

The repaired mesh passed the solver mesh check. The same steady Carreau case converged in **103 iterations**, with a final continuity residual of 9.3654 × 10⁻⁶ and mass imbalance of 0.00001104%. Whole-wall mean WSS increased from 5.325 to 5.337 Pa (+0.22%). [Fluent summary and transcript](../models/D1_R/3_fluent-setup/NOTES.md)

The local comparison used six fixed regions in the same coordinate frame. The five bifurcation spheres use the baseline apex and the repository's radius of 1.5 parent diameters. The former aneurysm site uses a separate 4 mm sphere centred at the saved left ICA neck coordinate. Wall faces were selected by centre and weighted by area for both the mean and the 99th percentile. The largest relative change in the selected wall area was 0.34%. [Regional measurements and coordinates](../models/D1_R/4_results/D1_R_results_wss-sensitivity_prism-repair_20261202.json)

- The six regional mean WSS changes ranged from −0.81% to +1.99%. At the former aneurysm neck, mean WSS rose from 9.31 to 9.49 Pa (+1.99%).
- The basilar tip had the largest change in 99th-percentile WSS, from **15.83 to 16.92 Pa (+6.87%)**. Its mean WSS changed by −0.41%.

The comparison tests the effect of this remeshing change on one anatomy at two mesh configurations. A formal mesh-independence study remains open.

[Reference wall fields](../models/D1_R/4_results/D1_R_results_wall-fields_mesh-quality_20261202.npz) · [Repaired wall fields](../models/D1_R/4_results/D1_R_results_wall-fields_prism-repair_20261202.npz)
