# 03 — Parameters

Every value below comes from a 2022–2026 paper in [04-literature.md](04-literature.md) (IDs A1–A8) or from the project brief where the papers agree with it.

| Parameter | Value | Source |
|---|---|---|
| Geometry | Complete CoW (ICA ×2, BA inlets; ACA, MCA, PCA outlets; AComA, PComA kept) | A2 (half models can give a 62 % TAWSS error) |
| Solver | Pressure-based, **steady**, laminar | A1, A3 (steady rigid-wall CFD); A4 (cycle-averaged steady inlet gave unbiased WSS: difference 0.66 ± 1.36 Pa vs transient) |
| Wall | Rigid, no-slip | A1, A2, A3 |
| Fluid | **Non-Newtonian, Carreau** (constants below), ρ = 1060 kg/m³ | A9 (Bioengineering 2024, full text). Newtonian gave lower TAWSS and different recirculation than Carreau / Carreau–Yasuda in an aneurysm. A10 (2025): WSS metrics differ by more than 15 % between Newtonian and Carreau–Yasuda, flow patterns agree. A5: the difference shrinks as flow rises, so it matters most in low-shear regions (aneurysm sacs, AComA). |

### Blood rheology constants (A9, Fluent: Viscosity → non-Newtonian power law → Carreau)

μ(γ̇) = μ∞ + (μ0 − μ∞)·[1 + (λγ̇)²]^((n−1)/2)

| Constant | Carreau (use this) | Carreau–Yasuda (sensitivity check) |
|---|---|---|
| Zero-shear viscosity μ0 | 0.056 Pa·s | 0.16 Pa·s |
| Infinite-shear viscosity μ∞ | 0.0035 Pa·s | 0.0035 Pa·s |
| Time constant λ | 3.313 s | 8.2 s |
| Power-law index n | 0.3568 | 0.2128 |
| Yasuda exponent a | 2 (Carreau) | 0.64 |

Notes: μ∞ = 0.0035 Pa·s is the same value as the brief's Newtonian viscosity, so the Newtonian run is the high-shear limit and can serve as a comparison case. The Carreau set is the one Fluent implements directly; Carreau–Yasuda needs a UDF or a Yasuda-capable setup, so use it only if time remains. The Carreau constants also appear in other 2024–2025 aneurysm CFD papers found by web search, which agree with A9 (not read in full).
| Laminar check | Re ≈ 220–830 | A2; verify from the mesh: Re = ρ·U·D/μ |
| Inlets (3) | Velocity inlet, equal mean velocity, set so total flow = **9.9 mL/s (≈ 594 mL/min)**; parabolic shape from round 4 (below) | Total cerebral inflow in the controls of A3: 9.9 ± 1.4 mL/s. Range 9.0–11.3 mL/s. Context: A7 reports 695–831 mL/min distal flow in younger adults. |
| Outlets | Pressure outlets, 0 Pa gauge | A1, A2 (both use zero gauge pressure). A4: outflow strategy did not change WSS significantly. A5: zero-pressure outlets are acceptable. |
| Mesh | At most 500k cells (project deck; Student limit 1 M), 5 prism layers, mesh-independence check on one model | A1 used ≈ 1 M cells; recipe in [07](07-meshing-and-fluent-brief.md) |
| Convergence | Residuals < 1e-5 and mass imbalance < 0.1 % | Project |

## Inlet profile
From round 4 (01/11/2026) the runs use a **developed parabolic profile** normal to each inlet, as recommended in [BC/velocity-profile.md](../BC/velocity-profile.md); rounds 1-3 used a uniform velocity. The flow through each inlet is the same as before (same mean velocity U, split by area). How it is built (`setup_steady_cow.py --profile parabolic`):

u = k · d (2R − d) / R², with d the distance from the face centre to the rim of the inlet (capped at R) and R = √(A/π) the equivalent radius.

On a circle this is Poiseuille, u = 2U(1 − r²/R²). On a non-circular cut it is still zero on the whole rim. k is set so the area-averaged velocity equals U. The face values are written as a Fluent point profile (`BC/profiles/<MODEL>_inlet-profile_parabolic<tag>.prof`) and read as the velocity magnitude of each inlet. Check on D1_A (01/11/2026): peak / mean 1.95 (BA), 1.99 and 1.96 (ICAs), against 2 for an exact parabola on a fine grid; inlet mass flows unchanged to 6 digits.

The shape is the Newtonian one; with Carreau blood the real developed profile is a little blunter (BC/velocity-profile.md). The 5-diameter inlet extensions remain.

## Inlet velocity (how to compute it)
Splitting the total inflow by inlet area makes every inlet have the same mean velocity:

U = Q_total / Σ A_inlets, with Q_total = 9.9e-6 m³/s

Take the A_inlets from the mesh cuts. Rough check with ICA d ≈ 4.5 mm (×2) and BA d ≈ 3.5 mm: ΣA ≈ 41 mm², giving U ≈ 0.24 m/s (expect about 0.2–0.3 m/s). Use the measured areas, not these diameters.

If you prefer the simplest published option, A1 used a uniform 0.1 m/s with zero-pressure outlets. That is fine for relative comparisons but gives non-physiological absolute WSS, so we prefer the flow-based value.

## Outputs to extract
At every bifurcation (apex, both daughters): area-averaged and peak WSS, WSS relative to the mean WSS of the straight arteries (normalised, as in A8), total and static pressure at the apex, velocity at the apex, flow in each daughter. Geometry: bifurcation angle, daughter/parent diameter, which daughter has the smaller angle (A1).

## Limits to state in the report
Rigid wall; steady flow (no OSI/TAWSS); inlet split by area, not measured; no validated WSS threshold, so comparisons are relative; one anatomy.
