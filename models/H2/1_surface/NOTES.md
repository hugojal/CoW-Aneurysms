# H2 surface — current: `H2_surface-remesh_20261112.stl` + `H2_openings_20261112.json`

How it was made and the provenance: `../README.md`. Full notes of every earlier version and of each tool run: `archive/superseded/H2/1_surface/NOTES_history.md`.

**Checks (12/11/2026):**
- 71,946 faces, 4.73 mL, watertight, one piece, no self-intersections, no wall thinner than 0.6 mm.
- Narrowest gap between vessels 0.48 mm.
- Only two loops: the ring (132 mm) and the left PCom loop (51 mm).

| Opening | Area (mm²) | Straight extension (mm) |
|---|---|---|
| BA | 9.62 | 16.7 |
| ICA_L | 17.55 | 22.3 |
| ICA_R | 20.95 | 25.0 |
| ACA_1 | 7.00 | 7.9 |
| ACA_2 | 1.50 | 3.7 |
| MCA_L_1 | 2.99 | 5.5 |
| MCA_R_1 | 3.00 | 5.3 |
| PCA_L_1 | 2.97 | 5.7 |
| PCA_R_1 | 4.43 | 6.9 |

`H2_landmarks_20261106.json`: ring hubs and inlet ends in the source frame (input of `make_cfd_surface.py`).
