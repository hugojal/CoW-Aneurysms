# 04 — Literature

**Rule: parameters come only from papers published 2022–2026 (≤ 4 years before 18/10/2026).** Older papers are listed in section C as background only and are never a parameter source.

Method: PubMed search (date filter 2022/01/01–2026/12/31), then full text read from PubMed Central where available. Status: ✅ full text read · 📄 abstract only · ❓ not verified.

## A. Core papers (all ≤ 4 years old)

| ID | Paper | Status | Used for |
|---|---|---|---|
| A1 | *Greater hemodynamic stresses initiate aneurysms on major cerebral arterial bifurcations.* Front Neurol 2023. doi:10.3389/fneur.2023.1265484 | ✅ | **Closest match to our question.** 80 aneurysm + 80 control patients, ICA / MCA / ACA(AComA) / basilar bifurcations, steady rigid-wall CFD in Fluent. |
| A2 | *Influence of circle of Willis modeling on hemodynamic parameters in anterior communicating artery aneurysms…* Sci Rep 2024. doi:10.1038/s41598-024-59042-2 | ✅ | Model choice (complete CoW), fluid properties, Re range, laminar/Newtonian, outlet BC. |
| A3 | *Establishing the distribution of cerebrovascular resistance using CFD and 4D flow MRI.* Sci Rep 2024. doi:10.1038/s41598-024-65431-4 | ✅ | Total cerebral inflow, fluid properties, steady rigid-wall CoW model, territorial resistances. |
| A4 | *Reliability of using generic flow conditions to quantify aneurysmal haemodynamics…* Comput Methods Programs Biomed 2022. doi:10.1016/j.cmpb.2022.107034 | 📄 | Steady cycle-averaged inlet vs transient; outflow strategy. |
| A5 | *Influence of blood viscosity models and boundary conditions on the computation of hemodynamic parameters in cerebral aneurysms…* Acta Neurochir 2022. doi:10.1007/s00701-022-05467-5 | 📄 | Zero-pressure outlets and plug inlet acceptable if entrance length is sufficient; Newtonian vs non-Newtonian difference shrinks with flow rate. |
| A6 | *Hemodynamic characteristics and mechanism for intracranial aneurysms initiation with the circle of Willis anomaly.* Comput Methods Biomech Biomed Engin 2023. doi:10.1080/10255842.2023.2199902 | 📄 | Jet flow with high WSS and pressure at the A1–AComA bifurcation initiates aneurysms; AComA flow ≈ 0 in a complete CoW. |
| A7 | *Higher cerebral blood flow on 4D flow MRI in young women.* Sci Prog 2024. doi:10.1177/00368504241266371 | ✅ | Healthy total flow distal to CoW: women ≈ 831 ± 204, men ≈ 695 ± 154 mL/min (aged ≤ 40s). Context for inflow range. |
| A9 | *Endovascular Treatment of Intracranial Aneurysm: The Importance of the Rheological Model in Blood Flow Simulations.* Bioengineering 2024. doi:10.3390/bioengineering11060522 | ✅ | **Carreau and Carreau–Yasuda constants** (03). Newtonian vs non-Newtonian differ substantially in aneurysm flow. ρ = 1060 kg/m³. |
| A10 | *Investigating the role of blood models in predicting rupture status of intracranial aneurysms.* Biomed Phys Eng Express 2025. doi:10.1088/2057-1976/adcc34 | ✅ | 112 aneurysms: WSS metrics differ by more than 15 % between Newtonian and Carreau–Yasuda; gross flow patterns agree. Non-Newtonian gives lower peak WSS. Constants not recoverable from the extracted text. |
| A8 | *Automated hemodynamic modeling to explore arterial curvature effects on intracranial aneurysm initiation.* Comput Methods Programs Biomed 2026. doi:10.1016/j.cmpb.2026.109245 | 📄 | Normalised TAWSS 1.31 ± 0.09 (aneurysm sites) vs 1.14 ± 0.07 (controls): a *relative* WSS measure. |

### A-bis. Studies that use the same design as ours (added 20/10/2026, for the supervisor's question)
Design in common: take patients with an aneurysm, **virtually remove the aneurysm to rebuild the pre-aneurysm artery**, run CFD, and ask whether the site where the aneurysm formed already had a distinct flow signature.

| ID | Paper | Status | What it did |
|---|---|---|---|
| A1 | Front Neurol 2023 (see above) | ✅ full text | 80 aneurysm patients at ICA/MCA/ACA/basilar bifurcations plus 80 controls. Aneurysm virtually removed. Stresses at the initiation site were higher than on the dome (e.g. WSS 18.0 vs 3.85 Pa; total pressure 401 vs 142 Pa), so the aneurysm "relieves" the local stress. |
| A11 | Csippa et al., Cardiovasc Eng Technol 2025. doi:10.1007/s13239-025-00771-4 | ✅ full text | 30 ICA sidewall aneurysms analysed in the **virtually reconstructed pre-aneurysmal state**. Initiation sites coincide with the arterial bends of highest curvature and highest secondary flow. **Method:** uses the objective centreline-interpolation algorithm of Ford et al. as implemented in VMTK to rebuild the healthy parent vessel. States that most studies resort to virtual removal, that it may not capture the morphological change during growth, and that for sidewall ICA aneurysms the parent vessel is relatively unaffected. Control cases were not included (a stated limitation). Uses Newtonian blood, rigid walls. |
| A12 | Yang et al., J Cereb Blood Flow Metab 2023. doi:10.1177/0271678X231218589 | 📄 abstract | 58 patients with a one-sided paraclinoid aneurysm. The aneurysm was removed and the **same patient's opposite, non-aneurysmal ICA was used as the control**. High WSS and strain matched the aneurysm site in the aneurysmal artery; no such relation was found in the non-aneurysmal artery. |
| A13 | Yi et al., Neurol Res 2026. doi:10.1080/01616412.2026.2666886 | 📄 abstract | 45 aneurysms: blebs virtually removed to give the pre-bleb state. Blebs form near the edge of the impacted region, driven by high WSS and WSS gradient. Findings depend on location. |
| A6 | CMBBE 2023 (see above) | 📄 abstract | Aneurysms removed virtually to obtain the "pre-IA" geometry in a CoW with an absent A1; jet with high WSS and pressure at the bifurcation. |
| A8 | CMPB 2026 (see above) | 📄 abstract | Aneurysmal vs control arteries compared with a normalised TAWSS (1.31 vs 1.14). |

Older, background only: Gao et al., J Clin Neurosci, published 28/12/2021, doi:10.1016/j.jocn.2021.12.005 (same group and method as A1, for the AComA).

**Methods for the removal itself** (what we cite for the protocol in [08](08-model-matrix-and-aneurysm-removal.md) §4):
- A1 (full text): surface smoothing, virtual removal and reconstruction in **MeshLab**, "similar to" Gao et al. and Mantha et al. (those two not read ❓).
- A11 (full text): Ford et al. algorithm in **VMTK** (centrelines + interpolation). The Ford et al. paper (understood to be Br J Radiol 2009) is cited there and **not read ❓**: check the reference before citing it.
- **Meshmixer Erase & Fill, Smooth fill:** Autodesk help page ([link](https://help.autodesk.com/cloudhelp/2019/ENU/MSHMXR/files/GUID-A39BD725-0326-480B-AA34-4387964AB846.htm), 2019 version; only seen as a search summary ❓). It describes a patch that blends across the boundary, with Scale and Bulge sliders. Not a research paper: cite as software documentation, and say that we used the IntrA expert label to define the region.
- No paper that uses Meshmixer for aneurysm removal was found; the team's choice of Meshmixer is a practical one and is a limitation to state.

**Reading across these:** (1) virtual removal is a standard way to recover the pre-aneurysm flow; (2) the aneurysm sac itself has a different flow (A1: lower stress on the dome), so the post-aneurysm flow is not the thing that predicts initiation; (3) A12 warns that high-stress spots also occur in arteries that never formed an aneurysm, so a hotspot is a necessary-looking signature, not a prediction. Limitation shared by all: the reconstruction is an estimate and the parent vessel may have remodelled.

### A-ter. Added 01/11/2026 for the comparison of results ([11](11-results-vs-literature.md))
DOIs checked against PubMed on 01/11/2026.

| ID | Paper | Status | Used for |
|---|---|---|---|
| A14 | Luo M et al. Repeatability and reproducibility of hemodynamic measurements by intracranial 4D Flow MRI. BMC Med Imaging 2025;25:494. doi:10.1186/s12880-025-02039-8 | ✅ | Healthy ICA/basilar velocities and territorial flow split |
| A15 | Abdelmohsen L et al. CFD analysis of cerebrovascular hemodynamic differences in adults with sickle cell disease. Ann Biomed Eng 2026;54(8):2665-2684. doi:10.1007/s10439-026-04112-x | ✅ | CoW TAWSS in healthy controls; boundary-layer mesh check |
| A16 | Weiss AJ et al. Hemodynamic predictors of cerebral aneurysm growth (matched-pair CFD). Front Physiol 2023;14:1300754. doi:10.3389/fphys.2023.1300754 | ✅ | Mesh-independence criterion (WSS change below 5 %), peak/mean WSS |
| A17 | Gao BL et al. Aneurysms at major bifurcations and the smaller-angle branch. Sci Rep 2022;12:5106. doi:10.1038/s41598-022-09000-7 | ✅ | Initiation-site vs dome WSS (same group as A1) |
| A18 | Bai X et al. WSS in the curved MCA by 4D flow MRI. Quant Imaging Med Surg 2022;12(12):5462-5473. doi:10.21037/qims-22-67 | ✅ | Measured MCA WSS (lower bound) |
| A19 | Gaidzik F et al. Image-based hemodynamic simulations for intracranial aneurysms: the impact of complex vasculature. Int J CARS 2024;19(4):687-697. doi:10.1007/s11548-023-03045-3 | ✅ | Outflow and vasculature effects |
| A20 | Bruneau DA et al. Steady flow rates for approximating flow instabilities in intracranial aneurysms. J Biomech 2024;173:112237. doi:10.1016/j.jbiomech.2024.112237 | 📄 | Steady vs pulsatile (abstract only) |

**Note on A1 (found 01/11/2026):** the Results text of A1 gives WSS 6.2 vs 1.9 Pa and total pressure 141.0 vs 126.2 Pa (initiation site vs dome), while its Table 1 gives 18.03 vs 3.85 Pa and 400.8 vs 142.4 Pa. We quote Table 1 and mention the inconsistency.

## B. What the papers say (only what was read)

**Where aneurysms form.** AComA aneurysms are 30–35 % of the total (A2) and over 25 % (A1). Aneurysms form at ICA, MCA, ACA and basilar bifurcations (A1).

**Haemodynamic and geometric features (A1, 2023, steady CFD).**
- Total pressure peaks at the flow-impingement centre; WSS, vorticity and strain rate are lowest there and rise to two peaks on the daughter branches. The mean WSS at the aneurysm initiation site after virtual aneurysm removal was 18.0 Pa, versus 3.85 Pa on the aneurysm dome.
- Aneurysm bifurcations had wider angles: ICA 145.6° vs 131.7°, MCA 148.7° vs 106.6°, ACA 145.2° vs 106.1°, basilar 141.4° vs 105.5°.
- 85 % of aneurysms leaned toward the branch forming the smaller angle with the parent artery, where the stresses were higher.
- Caveat: inlet was 0.1 m/s and outlets 0 Pa in every case, so the absolute Pa values are not physiological. Read the relative differences.

**AComA/A1 (A2, A6).** Flow through the AComA depends on the A1/A2 resistances (A2). In a complete CoW the mean AComA flow is almost zero, and an absent A1 produces a jet (A6). Use the complete CoW, since half models gave 62 % TAWSS error in one of five cases (A2).

**Thresholds.** No 2022+ source I found gives a validated numeric WSS threshold for aneurysm initiation. Older work (meta-analysis of ruptured vs unruptured, rabbit studies) reports inconsistent cut-offs, and the Malek 1999 numbers (< 0.4 Pa, > 10–15 Pa) were not confirmed. **Therefore the project compares WSS between bifurcations and against the non-bifurcation arteries (relative), and does not apply fixed thresholds.**

## C. Background only (older than 4 years: not parameter sources)
Cite only after checking the full text, and flag as classic references: Meng et al. 2007 Stroke (apex remodelling, dogs); Kulcsár et al. 2011 AJNR (high WSS + positive WSS gradient, 3 patients); Alnæs et al. 2007 Stroke (CoW tube model); Meng et al. 2014 **AJNR** (not *Stroke*, as in the brief); Malek et al. 1999 JAMA (atherosclerosis).

## D. Still missing
1. Healthy per-vessel ICA and basilar flows (the 2022+ PubMed search found only totals). Option: read the population-averaged ICA/BA waveform in the supplementary figure of A2.
2. A 2022+ reference reporting the ICA-to-basilar flow ratio. Until found, inlets are split by area (see 03).
