# 08 — Model matrix and aneurysm removal

Plan agreed 20/10/2026 after the supervisor (Manal Barrouhou) approved the approach and asked for supporting literature. Written 20/10/2026.

## 1. The design: six models, three states

Question: do the places where aneurysms form already show a distinct flow signature *before* the aneurysm exists, and do healthy anatomies show the same signature at the equivalent bifurcations?

| State | Meaning | Purpose |
|---|---|---|
| **H** | Healthy circle of Willis | Baseline map of the flow metrics at every bifurcation |
| **R** | Diseased anatomy with the **aneurysm virtually removed** (pre-aneurysm estimate) | Is the future aneurysm site already a high-risk site? Do the healthy models match? (the validation) |
| **A** | Diseased anatomy **with** the aneurysm | Descriptive only: what the flow does once the aneurysm exists (e.g. lower stress on the dome) |

| ID | Anatomy | State | Where / source | Status 29/10/2026 |
|---|---|---|---|---|
| H1 | healthy volunteer 1 (68 y) | H | CASILab/UNC MRA, `models/H1/` | segmented by the team; surface not in the repo yet |
| H2 | MRA case, 58 y (provisional H2; source and healthy-control status pending) | H provisional | files named topcow_mr_sano2, models/H2/ | binary segmentation surface supplied; replacement candidates pending validation |
| D1_A | IntrA AN208, ICA terminus aneurysm | A | `models/D1_A/` | surface **done**; volume mesh next |
| D1_R | same, aneurysm removed | R | `models/D1_R/` | script fill done and finished; a Meshmixer fill is optional |
| D2_A | IntrA AN213, MCA bifurcation aneurysm | A | `models/D2_A/` | surface **done**; volume mesh next |
| D2_R | same, aneurysm removed | R | `models/D2_R/` | script fill done and finished; a Meshmixer fill is optional |

D1 = AN208 and D2 = AN213 everywhere in `models/<ID>/` and `results/`. All six models must use the same ring frame, the same opening names, the same boundary conditions and the same remesh settings (see [07](07-meshing-and-fluent-brief.md)). H2 is provisional until its dataset and healthy-control eligibility are confirmed.

## 2. What is compared

**Regions of interest (ROI).**
- On D*_R: the **neck patch**, i.e. the wall that replaced the dome (known exactly from the IntrA label).
- On H1, H2: the **equivalent bifurcation**: ICA terminus (for D1) and MCA bifurcation (for D2), on both sides.
- On D*_R: the **same bifurcation on the opposite side**, which never formed an aneurysm in this patient (same design as A12 in 04).
- Everywhere: the other bifurcations, as controls.
- ROI size: wall within 1.5 parent-artery diameters of the apex or neck centre; keep the same rule for all.

**Metrics per ROI:** peak and area-averaged WSS; WSS divided by the mean WSS of the straight parent arteries of the same model (relative, since no validated threshold exists); WSS gradient (peak); total and static pressure at the apex; velocity at the apex and the impingement point; bifurcation angle and daughter/parent diameter ratio.

**Questions and how they are answered** (descriptive, n = 2 + 2, no statistical tests):
1. On D*_R, is the neck patch among the highest-ranked ROIs for WSS, WSS gradient and pressure, compared with the other bifurcations of the same model and with the opposite side?
2. Do H1 and H2 show the same signature at the equivalent bifurcation?
3. D*_A vs D*_R at the site: how does the flow change once the aneurysm exists (expected: lower stress on the dome, A1 in 04)?
4. Does the narrower-angle daughter carry the higher stress, as in A1?

Outcome that is NOT a failure: if the neck patch is not a hotspot. A12 reports high-stress spots also in arteries that never formed an aneurysm, so a hotspot is neither necessary nor sufficient. Report what is found.

## 3. Literature supporting the design (details in [04-literature.md](04-literature.md) §A-bis)

- **A1** Front Neurol 2023 (full text read): virtual removal, 80 patients and 80 controls. Stresses at the initiation site higher than on the dome.
- **A11** Csippa et al., Cardiovasc Eng Technol 2025 (full text read): 30 ICA aneurysms analysed in the virtually reconstructed pre-aneurysmal state. States that most studies resort to virtual removal because pre-aneurysm images are rare and incidental.
- **A12** Yang et al., J Cereb Blood Flow Metab 2023 (abstract): aneurysm removed, opposite non-aneurysmal ICA as control in the same patient.
- **A13** Yi et al., Neurol Res 2026 (abstract): same design for blebs.

## 4. Method for removing the aneurysm

**What the literature does.**
- A1 (full text): surface smoothing, virtual removal and reconstruction of the aneurysm and arteries in **MeshLab**, "similar to" Gao et al. and Mantha et al. (those two were not read).
- A11 (full text): an **objective algorithm of Ford et al., implemented in VMTK**: it computes the vessel centrelines and interpolates them to rebuild the healthy parent vessel. The authors say virtual removal may not capture the true change of morphology during growth, and that for sidewall ICA aneurysms the parent vessel is relatively unaffected. The Ford paper itself is cited there; I have not read it (❓).
- A12, A13: the aneurysm or bleb is "eliminated"/"virtually removed"; abstracts do not give the tool.

**What this project does (decided 20/10/2026).** Because VMTK is not installed here and the team works in Meshmixer, we use a **manual fill in Meshmixer guided by the expert aneurysm label**, and check it against a script-made fill:

1. **Where to cut is not guessed.** The IntrA experts labelled each aneurysm (annotated `.ad` files: dome points and the neck line). I transferred those labels to our models, matching points by distance and by surface normal (the normal test is needed because at a bifurcation the daughter vessel lies within 0.5 mm of the dome).
2. **Inputs for Meshmixer** (`models/D1_R/0_aneurysm-removal/`, `models/D2_R/0_aneurysm-removal/`): `<ID>_dome-removed-with-hole.stl` (model with the dome deleted; this is what you import), `<ID>_dome-selection.stl` (the removed dome, as a visual reference) and `<ID>_neck-markers.csv`.
3. **Fill in Meshmixer** (menus and hotkeys are from tutorials of 2014–2019 and the Autodesk help page for Erase & Fill; check them in your version):
   - Open the `*_dome_removed_with_hole.stl`. Units are mm; do not move, scale or rotate it.
   - Select tool (hotkey S): select the triangles around the open neck. Expand the selection by 2–3 rings and smooth the selection boundary (B).
   - Edit > **Erase & Fill** (hotkey F), type **Smooth** (tangent-continuous patch). Keep Bulge at 0, so the patch does not bulge. If the patch looks wrong, undo and widen the selection ring.
   - Analysis > Inspector: auto-repair, then check there are no holes or non-manifold edges left.
   - Do not run Make Solid, global smoothing or any brush elsewhere: everything outside the neck must stay identical to the A model.
   - Export as binary STL, in mm, to `models/<ID>/0_aneurysm-removal/<ID>_filled-raw_meshmixer_YYYYMMDD.stl`. (Meshmixer moved the previous models in z; that is handled in the next step.)
4. **Finish** (`tools/aneurysm-removal/finish_removed.py`, the agent or anyone can run it): registers the file back to the common frame (point-to-surface, tested to 0.01 mm on simulated shifts), fills any leftover 1-triangle holes, remeshes at 0.4 mm with sharp edges, splits wall and caps, and writes the zone STLs, JSON report and a watertightness check into `models/<ID>/1_surface/` as `<ID>_surface-remesh_meshmixer-fill_YYYYMMDD.stl` plus zones folder and report.
5. **Script fill** (`<ID>_filled-raw_script_20261020.stl`, 20/10/2026): hole fill + fairing of the patch by MeshLab filters. **It is the R model used for now** (decision 7 in [05](05-open-decisions.md)); a Meshmixer fill can replace it, and then it serves as the comparison.

**Acceptance checks for each R model** (reported in the JSON and the README):
- Watertight; all openings and caps intact; same opening names as the A model.
- Outside the neck, the surface is unchanged (maximum distance to the A model under 0.05 mm away from the patch).
- Volume removed is of the size of the sac (script fill: AN208 0.033 mL, AN213 0.094 mL).
- The restored wall continues the parent vessel: no bulge, no dent, no new sharp ridge at the neck; the vessel diameter before and after the patch agrees.
- Maximum distance between the Meshmixer patch and the script candidate is reported. A difference of the order of the vessel wall features is accepted; a larger one is discussed.

**Known weaknesses to state in the report.**
- The reconstruction is an estimate, and the parent vessel may have remodelled as the aneurysm grew (A11).
- At a bifurcation aneurysm (AN213) the neck sits where the daughters leave, so the rebuilt bifurcation is more uncertain than for a sidewall aneurysm.
- Different people filling the same neck give slightly different surfaces; the fill is not "objective" like the centreline method. Mitigation: the expert label, the script candidate, and a sensitivity check (run one R model with both fills if time allows).

## 5. Order of work

1. **Done:** D1_R, D2_R from the script fill. Optional: Meshmixer fill (section 4) → `finish_removed.py`, to compare.
2. In parallel: healthy models H1, H2 (segmentation, same recipe and frame as the diseased models).
3. **Now:** volume meshes of the four diseased models (Fluent Meshing by hand, at most 500k cells, [07](07-meshing-and-fluent-brief.md)), one mesh-independence check.
4. Fluent runs, all with the same settings (03): Carreau blood, steady, same total inflow split by area, 0 Pa outlets.
5. ROI metrics, comparison, report.

