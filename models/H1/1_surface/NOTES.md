# H1 surface — check of the candidate bundle, 06/11/2026 (Hugo, scripted)

## Current: right MCA split restored, 16/11/2026 (`H1_surface-remesh_tube-rebuild_mca-split_20261116.stl` + `H1_openings_tube-rebuild_mca-split_20261116.json`)
- **Why the split was missing:** the scan has it. The M1 forks about 35 mm from the ICA terminus (source frame (39.5, 42.8, 3.5)) into a posterior trunk (about 2.1 mm) and an anterior branch (about 1 mm), but both are fainter than the global 0.25 threshold: the posterior trunk joins the main piece only at threshold 0.20 or below, the anterior loop at 0.15. `segment_mra.py` keeps only the largest connected piece, so they were dropped, and the 30 mm crop cut the M1 just before the fork.
- **Segmentation:** `segment_mra.py ... --thr 0.25 --low 0.20 --low-box 28 60 18 75 -14 40` (new local low threshold, inside the box only; 151 mm3 added; `H1_segmentation-mra_thr025-low020-mca_20261116.stl`).
- **Surface:** the old straight MCA_R_1 extension (ring frame cap (-45.8, -6.5, -8.2)) was cut out of the thr025 CFD surface; `restore_branch.py` restored the trunk (`--start -31.2 -8.3 -5.2 --cut -41.6 5.1 -1.9`, D 1.93 mm at the cut) and the anterior branch (`--name outlet_MCA_R_2 --start -39.7 -7.1 -6.9 --cut -46.9 -8.5 -3.6`, D 0.95 mm); then `smooth_rebuild.py ... --fill 1 --trim 1 --trim-add 0 --window 4 --r-smooth 2 --sigma 0.2` as for the tube rebuild below.
- **Checks:** 55,592 faces, 3.107 mL, watertight, one piece, no self-intersections; calibre jumps 4 of 1,280 points (worst 1.44x). Openings (mm2): ... MCA_R_1 2.70, MCA_R_2 0.75 (D 0.98 mm). The angle tool finds MCA bifurcation R: 142 deg, parent 2.47 mm, daughters 2.24 and 1.34 mm.
- **Limitation:** the second right M2 is about 1 mm wide (as the scan shows it); with 0 Pa outlets it takes 3.3 % of the total flow.
- The surface below (without the right split) is in `archive/superseded/H1/1_surface/`.

## Superseded: smooth tube rebuild, 15/11/2026 (`H1_surface-remesh_tube-rebuild_20261115.stl` + `H1_openings_tube-rebuild_20261115.json`)
- **Why:** the thr025 surface had sudden calibre changes along the vessels (thin, then thick, then thin again) and ragged extensions. `tools/healthy-surface/calibre_profile.py` found 40 of 1,249 centreline points more than 25 % off their local median (worst 5.5x; H2 has none, worst 1.3x).
- **How:** the whole surface was rebuilt from its centrelines: `smooth_rebuild.py <thr025 surface> <thr025 openings> <out> <out openings> --fill 1 --trim 1 --trim-add 0 --window 4 --r-smooth 2 --sigma 0.2`.
  - With fill = trim = 1 and no added margin the result is the tube field only: round cones along the smoothed centrelines, with the radius taken as a running median (+-4 mm) and then a Gaussian average (2 mm) along each vessel (new `--r-smooth` option).
  - Each inlet and outlet is a straight cylinder of its opening diameter with a flat cap, at the same planes as before.
- **Checks:** 53,954 faces, 3.065 mL (was 3.336: bulges trimmed), watertight, one piece, no self-intersections. Calibre jumps: 4 of 1,238 points (worst 1.42x); variation along a vessel 0.094 (was 0.137; H2 0.088). Figure: `H1_tube-rebuild_check_20261115.png` (top view before/after and diameter along the 8 longest vessels).
- **Left PCom absent in the MRA (checked 16/11/2026):** 3.9 mm of empty background separates the left carotid from the left PCA at the PCom location, at every threshold from 0.25 down to 0.08 (checked 16/11/2026 on the normalised MRA, 0.47 x 0.47 x 0.8 mm voxels; a vessel under about 0.5 mm would not show). The AComm (about 1.2 mm) and the right PCom (about 1.4 mm) are present and are in the CFD surface. The ring is open there on purpose; nothing was reconstructed.
- **Topology unchanged:** 10 vessel ends = the 10 openings (the extra 7 ends before were bumps). Neither surface has a closed ring: the skeleton loops in both are 0.8 mm voxel artefacts, so H1 has no closed AComm/PCom circuit in this segmentation.
- **Openings (mm², before -> after):** BA 8.95 -> 8.90, ICA_L 8.79 -> 8.60, ICA_R 8.52 -> 8.48, ACA_1 3.44 -> 3.27, ACA_2 2.22 -> 2.02, MCA_L_1 2.21 -> 2.47, MCA_L_2 2.41 -> 2.22, MCA_R_1 4.74 -> 4.70, PCA_L 2.11 -> 2.07, PCA_R 2.48 -> 2.32.
- **Still to check:** a small rounded bulge remains near the anterior junction (visible in the top view; it was a bump before too).
- **Consequence:** the 15/11 volume mesh and Fluent case (thr025) are superseded and archived; remeshed on 16/11 (`../2_volume-mesh/NOTES.md`).

## Active MRA replacement: candidate surface, 15/11/2026 (superseded by the tube rebuild above)

Source is the IXI MRA already documented below. The candidate segmentation was regenerated with the existing MRA pipeline at threshold 0.25 (normalised; raw threshold about 134), retaining the same crop box, smoothing and largest-component selection. It contains 247,816 threshold voxels, 266,002 faces, and 3.860 mL. The older 0.30 segmentation remains unchanged.

`make_cfd_surface.py` used `H1_landmarks_20261107.json`, `--crop-length 30 --r-out 0.6`. This 30 mm crop deliberately differs from the usual 45 mm recipe: at this threshold it exposes seven outlet candidates, including both PCAs, two ACAs and three MCAs; other tested crop lengths did not. The candidate has 3 inlets (BA, left ICA, right ICA) and 7 outlets (ACA_1/2, MCA_L_1/2, MCA_R_1, PCA_L/R). Outlet cut diameters are 1.67–2.48 mm; inlet diameters 3.31–3.40 mm. Cut aspect ratios are 0.78–1.09.

Outputs:
- Superseded 0.30-threshold experiment: `H1_surface-remesh_20261115.stl`, `H1_openings_20261115.json`, `H1_surface-remesh_zones_20261115.stl` (3 inlets, 5 outlets)
- `H1_segmentation-mra_thr025_20261115.stl` and `_info.json`
- `H1_surface-remesh_thr025_20261115.stl`
- `H1_openings_thr025_20261115.json`
- `H1_surface-remesh_zones_thr025_20261115.stl` (10 named boundary solids plus wall)

Independent surface QC: 64,912 faces, 32,458 vertices, one connected component, watertight, consistent winding, zero boundary/non-manifold edges, zero self-intersecting faces; volume 3.336 mL. Zoned cap areas match the cap triangles. This is a candidate, not yet clinically reviewed. Volume meshing and simulation have not been run. The changed threshold and crop must be recorded as a limitation in cross-model comparisons.

Bundle: `cow_meshing_candidate_20261106/` (labelled as a 68-year-old case; same centreline / radius-aware remesh / cut pipeline as H2). Not CFD-ready.

- Input `CoW_patient_68years.stl`: one connected, closed piece, 30,346 faces, 91 x 68 x 63 mm.
- Cut `3_cut_open.stl`: 65,634 faces, **7 openings**: about 2.9 and 2.2 mm at the two carotid ends (smaller than a carotid, so the cuts are probably oblique or partial), 1.1 mm (ACA end), 0.9 mm (right MCA end) and three of 0.3-0.5 mm. **The basilar artery ends closed (no inlet)**; most distal branches end closed (no outflow). 34 non-manifold edges.
- Centrelines `1_centerlines.vtp`: only 2 real paths (each carotid to one distal end, about 140 mm); the other 7 lines are 0.1-0.5 mm stubs. Minimum inscribed radius 0.16 mm.
- Several posterior and lateral branches are flat, ribbon-like sheets, and a thin membrane joins vessels near the middle of the ring: probably segmentation artefacts.
- Not in the ring frame; no caps, zone names or openings JSON.

Why the scripts give this result (read 06/11/2026; the bundle is the scripts received from the team, Catalan comments):
- Step 1 (`1_interactive_centerline_generation.py`) asks for 10 clicks (RICA, LICA, RBA, LBA, RMCA, LMCA, RACA, LACA, RPCA, LPCA) and runs vmtkCenterlines. Only the two carotid paths came out. The other 7 lines are 2-4 points long and sit at 4 click positions: three identical at (-15.8, -4.8, -2.4), two at (4.5, 52.2, 37.8), one at (-37.4, -6.1, 16.7) and one at (14.6, -3.4, 2.1). The surface is one piece, so VMTK did not find a path from those clicks. Probably clicks on thin, ribbon or membrane parts, or the same point picked again.
- Step 3 (`3_cow_cut_generation.py`) cuts 3 mm in from **each centreline end** and does not cap. With stub centrelines it cuts small holes at the click positions; nothing was cut at (14.6, -3.4, 2.1). It cuts near the vessel tips, not at 45 mm from the ring as in our recipe.
- So the fix is upstream: clean the surface (ribbons, membrane, non-manifold edges), redo the clicks so that every one gives a full centreline (check: 9-10 lines, each longer than about 20 mm), then crop with our recipe.

Needed before CFD: open the basilar inlet; crop the branches at 45 mm path length from the ring with flat cuts and outlets (same recipe as the D models, `tools/surface-remesh/`); remove ribbons and membranes; repair non-manifold edges; ring frame, caps, zones and openings JSON.

## Attempt with the D1/D2 recipe, 06/11/2026 (branch `healthy/cfd-ready`)
`tools/healthy-surface/make_cfd_surface.py` was run with `H1_landmarks_20261106.json`, which places the three inferior ends as inlets and the hubs on a 0.3 mm skeleton. The output was written to the scratchpad only and is not kept.
- After pruning, only the three inlet trunks and one anterior vessel (ACA, 2.3 mm) are thicker than 0.6 mm skeleton radius. 15 of the 18 skeleton ends have radius 0.3 mm (one voxel): the ribbons.
- The ring paths (ICA to ICA, ICA to basilar) all pass through 0.3 mm sections, so the ring is connected only through sheets.
- The surface came out closed, but with **4 openings (3 inlets, 1 outlet)**: no MCA or PCA outflow.
- The inlets are small: 2.5-2.7 mm, against 4.6-5.1 mm in H2. In the frame, the "basilar" end sits about 29 mm off the midline, so it may be a vertebral artery.
- Conclusion: **H1 cannot be made CFD-ready by scripts**. It needs a new segmentation from the image, or a different healthy case (the heavy-repair case the team agreed to replace).

## Active replacement segmentation from MRA, 07/11/2026 (Hugo, scripted)
- Source confirmed 15/11/2026: IXI subject file `IXI072-HH-2324-MRA.nii.gz`, supplied by the owner. The IXI project describes its cohort as normal, healthy participants and includes MRA; official source: [IXI dataset](https://brain-development.org/ixi-dataset/). `HH` identifies the Hammersmith site. This is not the UNC/MIDAS dataset; the earlier reference to the Tsinghua Cerebral-MRA page was incorrect for this file (that page documents UNC scans).
- Raw-file SHA-256: `d0edc8373bf4d2755df36e27f1dd207ea30124aaa1ff9c4971f628a868367c3b`.
- Provenance reproduced from the supplied NIfTI with `segment_mra.py` and the recorded settings: generated STL SHA-256 exactly matches `H1_segmentation-mra_20261107.stl` (`fe5c4f107e477a2b1e950710ca6c149884fa0e6a417ebe40901f06821873bcff`). The reproduced metadata also matches: 512×512×100 int16 input, 0.46875×0.46875×0.8 mm voxel spacing, 242,416 faces, 3.436 mL. The temporary reproduction is not kept in the repository.
- The owner confirms that the 06/11 file labelled `CoW_patient_68years.stl` and the shared IXI072 MRA are from the same participant. The active segmentation was regenerated directly from the supplied IXI072 NIfTI (its hash reproduces the existing segmentation exactly). The legacy STL remains a separate, superseded processing candidate; its detailed processing lineage is not present in the received bundle. Earlier notes that treated it as a different participant or attributed it to CASILab/UNC were incorrect and are withdrawn.
- `tools/healthy-surface/segment_mra.py`: crop box (voxels i 140-380, j 170-390, k 0-100), normalisation (median background 48, 99.95th percentile 264), gamma 1.5, cubic resample to 0.25 mm, Gaussian 0.2 mm, threshold 0.3 (raw ~145), largest piece, marching cubes, Taubin 20. Settings in `H1_segmentation-mra_20261107_info.json`.
- Result `H1_segmentation-mra_20261107.stl`: one closed piece, 3.4 mL, round vessels, no ribbons. Frame: NIfTI world, RAS mm.
- Landmarks `H1_landmarks_20261107.json`. The basilar inlet sits above the vertebral junction; `make_cfd_surface.py` now drops what lies beyond a stump placed inside a vessel.
- **Still to do:** run `make_cfd_surface.py` (over 10 min on this mesh), then the round-4 meshing chain. Check the thin PCAs (r 0.7-0.9 mm) and the right ICA, which runs near the midline at the skull base.
- The 20261106 landmarks and the candidate bundle are superseded.

## Attempted CFD surface generation, 14/11/2026
- Ran `make_cfd_surface.py` on the MRA STL with the 07/11 landmarks. The graph stage found the three inlets and only **two outlet candidates** after pruning/cropping; this is not enough evidence for a representative CoW simulation.
- The script proceeded to surface cleanup, but on this machine the ray-cast/final cleanup exceeded 2,200 CPU seconds without writing the final STL or openings JSON. It was stopped. No CFD-ready surface or volume mesh was produced.
- `make_cfd_surface.py` now uses 1,000-face ray batches to limit peak memory. This reduced observed memory use compared with the first attempt, but did not make the full cleanup finish in a practical time here.
- A 15/11 retry with 5,000-face batches was stopped when peak memory reached about 21 GB. Keep the conservative 1,000-face batch setting on this machine.
- Next: inspect the two-outlet result against the MRA and landmarks, then adjust the segmentation/cleanup or use a compute environment that can finish the full validation. Do not start Fluent from the incomplete output.
