# archive

`superseded/`: first-pass extractions of 19/10/2026 (main connected component of IntrA AN208 and AN213 only, before Meshmixer repair). Replaced by `models/D*_A/0_input/` and `models/D*_A/1_surface/`. Kept for traceability; do not use for CFD.

`superseded/H2/` (moved 12/11/2026): every earlier H2 surface, openings JSON and mesh, with the full notes of each step (`1_surface/NOTES_history.md`, `2_volume-mesh/NOTES_history.md`). It holds:
- the supplied candidates of 29/10;
- the first and the cleaned scripted surfaces of 06/11 and their meshes;
- the team's two hand edits of 12/11 and the fixed and smoothed versions.
- the 12/11 CFD surface (6 outlets), its mesh and its run (summary, transcript, results; `3_fluent-setup/`, `4_results/`, `results-comparison/`), superseded on 13/11 when MCA_L_2 was restored; and the 13/11 surface, mesh and run (fused A2 outlet), superseded on 14/11; and the A2-split version of 14/11 (files `*_20261114` without variant), superseded the same day when the superior cerebellar arteries were removed.

The current files are in `models/H2/` (README there). Do not use these for CFD.
- `superseded/H1/`: H1 thr025 volume meshes and setup-only case of 15/11/2026, replaced by the tube rebuild (docs/10 I-19).
- `superseded/report/` (moved 26/11/2026): earlier report versions, kept for traceability:
  - the first draft (26/10);
  - the preliminary results draft;
  - the four preliminary reports (01/11, 13/11, 14/11, 16/11);
  - the Seminar 2 deck;
  - supervisor-update deck v1 (with pressure figures) and its `build.js`.
  Current versions are in `report/`; see docs/STATUS.md.
- `superseded/results/comparison/` (moved 26/11/2026): figures not from the latest analysis. Their data files (`.json`, `.npz`) stay in `results/comparison/`, because scripts read them. The figures are:
  - the 01/11 round-4 and fluent-meshing figures;
  - the 14/11 CoW maps (replaced by the 16/11 ones);
  - the pressure, Spearman-correlation, routes and with-pressure ranking figures (supervisor 18/11: flow, not pressure);
  - the matplotlib sac figure (replaced by the ParaView close-ups in `results/comparison/flow/pv/`).
