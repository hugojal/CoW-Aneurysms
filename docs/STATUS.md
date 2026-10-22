# STATUS

Last update: 18/10/2026

## Done
- Brain CT downloaded.
- Project scaffold and docs. Literature redone with a 2022–2026 limit (PubMed + full texts); parameters in [03-parameters.md](03-parameters.md) all come from those papers.

## Update 19/10/2026
- Blood is now **non-Newtonian (Carreau)**: constants in [03-parameters.md](03-parameters.md), source A9 (full text read).
- Plan is now **4 geometries (2 healthy, 2 aneurysm)**: candidate sources in [06-geometries.md](06-geometries.md). Nothing downloaded yet; waiting for the user to approve which files.
- The seminar deck still says one patient and Newtonian blood on slides 6 and 7 (user is editing it).

## Update 19/10/2026 (later): IntrA inspected
- `data/diseased/` holds IntrA (repo plus data). Only `complete/` (103 whole intracranial trees, OBJ) is usable; the other folders are fragments. Details and screening in [06-geometries.md](06-geometries.md) and `intra_complete_screening.csv`.
- Meshes need repair and cropping. Aneurysm locations are not given; to be identified by eye. No licence stated.
- `data/healthy/` does not exist yet (CASILab/UNC MRA still to be downloaded by the team).

- Aneurysm is part of the complete mesh (verified for 90 of 116 cases). Two diseased cases extracted to `geometry/` (AN208, AN213; main component only). Locations tentative, to confirm by eye.

## Update 20/10/2026: diseased models processed
- `geometry/meshmixer_processed/` has AN208 and AN213 cropped, cut, aligned (ring-plane frame) and remeshed (0.4 mm, sharp edges kept), with zone STLs, JSON and README. Surfaces only (no volume mesh yet).
- **Correction:** AN208's aneurysm is on the ICA terminus, not the AComA/ACA (see 06). AN213 is on the MCA bifurcation. No AComA case yet.
- Inlet velocities: AN208 0.241 m/s, AN213 0.249 m/s (07).
- Left to do: 2 healthy geometries (same frame/recipe), volume meshes, Fluent runs. The seminar deck and Google Doc still say "one patient" and "Newtonian".

## Update 20/10/2026 (evening): supervisor question
- Supervisor (Manal Barrouhou) agreed with the approach and asked for studies that did something similar. Found: A1, A11, A12, A13 (04 §A-bis), all using virtual aneurysm removal.
- Proposed design (05, row 1a): healthy / diseased with aneurysm removed / diseased with aneurysm. **This needs two extra geometries** (AN208 and AN213 with the dome removed and the wall rebuilt). Not made yet.
- Methodology presentation is on Wednesday 21/10/2026.

## Update 20/10/2026 (night): plan changed to six models, repo reorganised
- **Plan:** [08](08-model-matrix-and-aneurysm-removal.md). Six models: H1, H2, D1_A, D1_R, D2_A, D2_R (D1 = AN208, D2 = AN213). R = aneurysm virtually removed.
- **Repo:** `geometry/` reorganised (map in `geometry/README.md`); `mesh/`, `sim/`, `results/` have one folder per model ID plus `results/comparison/`; first-pass files moved to `geometry/_superseded/`; new skill `skills/aneurysm-removal/`.
- **Done for the R models:** the expert dome label was transferred to the processed models (dome area AN208 44.4 mm², AN213 92.2 mm²); Meshmixer inputs in `geometry/aneurysm_removal/inputs_for_meshmixer/`; a **script-made** fill (comparison only) and the finishing script (`finish_removed.py`, with acceptance checks). The script candidate removes 0.033 mL (AN208) and 0.094 mL (AN213).
- **Next (user):** fill the two necks in Meshmixer → save in `geometry/aneurysm_removal/final_meshmixer/` → agent runs `finish_removed.py`. Then healthy models, volume meshes, Fluent runs.
- **Open:** how the WSS gradient is computed (to decide, probably ParaView surface gradient); ROI size rule is 1.5 parent diameters (08 §2). Seminar deck and Google Doc still describe the old plan (one patient, Newtonian).

## Update 21/10/2026: volume meshing and repo
- Gmsh cannot tetrahedralise the 85k-triangle surfaces (wall not parametrisable: Null bucket in octree / Wrong topology); TetGen rejects them (self-intersections); fTetWild works but takes about 10 min and alters the surface. **Decision: volume meshes are made by hand in Fluent Meshing (Watertight Geometry workflow, prism layers, at most 500k cells).** `mesh/scripts/make_volume_mesh.py` (fTetWild, writes BDF) is an unvalidated fallback; no volume mesh exists yet.
- The script fills of the necks (`geometry/aneurysm_removal/candidate_script/`) are used as D1_R and D2_R for now (watertight; they remove 0.033 and 0.094 mL); a Meshmixer fill can replace them later.
- Project env: `Project/.venv` (see requirements.txt). Repo: github.com/hugojal/CoW-Aneurysms; workflow in [09](09-repo-workflow.md): branches `<MODEL>/<step>`, nothing pushed to `main` directly.

## In progress
- Binarising segmentations in Python (user).

## Next
1. Binary masks → STL in 3D Slicer → named inlets/outlets → mesh (≤ 1 M cells).
2. Compute inlet velocity from the real inlet areas (03).
3. Fluent run with lab partners (Paula, Joel).
4. Optional: find an ICA/BA flow ratio from 2022+ literature (04 §D).

## Notes
- Brief said Meng 2014 was in *Stroke*; it is in *AJNR*. WSS thresholds dropped (unconfirmed).
- `/deep-research` is not available here; a project version is in `skills/deep-research/`.
- Abstract-only papers (A4–A6, A8) should have their full text checked before they go in the report.
