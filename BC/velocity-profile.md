# Inlet velocity profile for the Circle of Willis CFD models

Updated: 29 October 2026 (reference authors corrected 31/10/2026 against PubMed; see [docs/03-parameters.md](../docs/03-parameters.md) for the profile used in the runs)

**Applied from round 4 (01/11/2026):** the main runs now use this recommendation, a parabolic profile with the flow per inlet unchanged (split by area). The profile files written for each run are in [profiles/](profiles/); how they are built is in docs/03.

## Recommendation

For the current steady, rigid-wall Circle of Willis (CoW) simulations, prescribe a fully developed laminar inlet profile at each inlet and preserve the flow rate assigned to that inlet. A parabolic (Poiseuille) profile is a literature-supported practical choice when the inlet section is approximately circular:

\[
u(r)=2\,U_{mean}\left(1-\frac{r^2}{R^2}\right),\qquad U_{mean}=Q/A
\]

Here, \(r\) is the radial distance from the section centre, \(R\) is the section radius, and \(Q\) is the inlet flow rate. The profile is zero at the wall and integrates to the specified flow rate. For a non-circular inlet, use a fully developed laminar profile appropriate to its cross-section rather than treating the section as circular.

### Consistency with the Carreau model

The exact parabolic profile is the fully developed solution for a Newtonian fluid in a straight circular pipe. Because this project uses Carreau blood, it is an approximation to the radial shape. The more consistent option is to develop the inlet profile in a straight extension using the same Carreau rheology and map that velocity field onto the CoW inlet. If that is not practical, use the parabolic profile as a clearly documented approximation and preserve the same prescription across all compared geometries.

The current project brief specifies a total inflow of 9.9 mL/s and equal mean velocity at the three inlets based on their combined inlet area. Keep the existing flow allocation and mean velocities unless the model plan is deliberately revised; applying a parabolic profile changes the local distribution over each section, not its integrated inlet flow rate. Confirm each boundary's area-integrated flow in Fluent.

## Why this is suitable

- In a patient-specific cerebral-flow CFD study, Vikström et al. applied COMSOL's fully developed flow boundary condition, described as a laminar parabolic flow-rate profile, and constructed inlet flow rates to conserve flow through the CoW. This is directly relevant to cerebral circulation and supports the proposed spatial profile and mass-conservation approach.
- Yang et al. compared plug and Womersley inlet conditions for cerebral aneurysm CFD and validated their CFD process against particle-image-velocimetry data. They reported that inlet/outlet choices did not affect results when sufficient entrance length was provided. This supports the use of a developed inlet condition but does not establish that the project's current 5-diameter extension is sufficient.
- Guo et al. used a steady uniform inlet velocity of 0.1 m/s in cerebral bifurcation CFD, but noted that this value may not represent actual flow when the inlet is at the beginning of the ICA. It is useful precedent for relative comparisons, not evidence that this project's absolute velocities are physiologically validated.

A conventional Newtonian laminar-pipe entrance-length estimate is \(L_e/D\approx0.05Re\). For the project's reported Reynolds-number range (roughly 220–830), this gives approximately 11–42 diameters. This is only a rule-of-thumb estimate for a straight circular Newtonian pipe, not a validation for the CoW geometry or Carreau rheology. It suggests not assuming that a 5-diameter extension will fully develop a plug profile. Prescribing a developed profile at the inlet avoids relying on that short extension to generate the radial profile.

## Spatial profile versus pulsatile waveform

A radial/spatial velocity profile describes how velocity varies across an inlet section. A pulsatile waveform describes how flow changes over time. Studies using 4D-flow MRI in the CoW provide measured or population-averaged flow rates and support physiologically informed flow allocation; they do not, by themselves, provide a patient-specific radial inlet profile for this case. A Womersley profile is time-dependent and would belong in a transient model, not the current steady setup.

There are no patient-specific inlet velocity measurements available for this case. Therefore, this recommendation is a defensible modelling prescription, not a patient-specific validated profile. The thickened communicating arteries are a geometry limitation that may affect flow distribution; keeping inlet conditions consistent is especially important when comparing geometries.

## References

1. Vikström A, Holmlund P, Holmgren M, Wåhlin A, Zarrinkoob L, Malm J, Eklund A. *Establishing the distribution of cerebrovascular resistance using computational fluid dynamics and 4D flow MRI*. Scientific Reports. 2024. https://doi.org/10.1038/s41598-024-65431-4. Methods: fully developed laminar parabolic inlet profiles and flow-rate conservation.
2. Yang H, Hong I, Kim YB, Cho K-C, Oh JH. *Influence of blood viscosity models and boundary conditions on the computation of hemodynamic parameters in cerebral aneurysms using computational fluid dynamics*. Acta Neurochirurgica. 2023. https://doi.org/10.1007/s00701-022-05467-5. Plug and Womersley inlets, PIV validation, and sensitivity to entrance length.
3. Guo H, Liu J-F, Li C-H, Wang J-W, Li H, Gao B-L. *Greater hemodynamic stresses initiate aneurysms on major cerebral arterial bifurcations*. Frontiers in Neurology. 2023. https://doi.org/10.3389/fneur.2023.1265484. Steady uniform inlet velocity and authors' limitation about physiological representativeness.
4. Yang H, Cho K-C, Hong I, Kim Y, Kim YB, Kim J-J, Oh JH. *Influence of circle of Willis modeling on hemodynamic parameters in anterior communicating artery aneurysms and recommendations for model selection*. Scientific Reports. 2024. https://doi.org/10.1038/s41598-024-59042-2. Population-averaged pulsatile flow-rate inputs and flow-phantom validation; relevant to temporal flow rates, not a patient-specific spatial profile here.

## Implementation checklist

1. Use a fully developed laminar profile at each inlet; use a parabolic profile as the practical approximation unless a Carreau-developed profile is generated.
2. Normalize each profile to the inlet's assigned flow rate and check the area-integrated flow in Fluent.
3. Keep flow allocation, profile type, direction, and inlet convention consistent across all compared geometries.
4. Record that the profile is an approximation and that the case has no patient-specific inlet flow measurement.
5. If resources permit, compare one representative model with a second inlet prescription to estimate sensitivity before interpreting local WSS or velocity differences.
