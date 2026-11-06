# H1 surface — check of the candidate bundle, 06/11/2026 (Hugo, scripted)

Bundle: `cow_meshing_candidate_20261106/` (68-year-old case, same centreline / radius-aware remesh / cut pipeline as H2). Not CFD-ready.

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
