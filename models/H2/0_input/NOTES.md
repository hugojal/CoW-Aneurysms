# H2 surface-clean — 24/10/2026

- Input provided by the model owner: `export_patient57years.stl`.
- User reports completing segmentation and surface meshing today.
- Binary STL header: `MESHMIXER-STL-BINARY-FORMAT`; 49,120 triangles; 2,456,084 bytes.
- Software version, processing settings, units, and watertightness were not recorded in the provided file; verify before remeshing.
- Source geometry: H2, healthy volunteer MRA, 57 y (CASILab/UNC), according to the project geometry plan. No patient identifier included.

## H2 segmentation assets added 25/10/2026

- `H2_segmentation_source_20261025.nrrd.zip` contains the supplied `Segmentation.nrrd` (extract to obtain the original NRRD volume).
- `H2_segmentation_binary_20261025.stl` is the binary surface from `clean_seg/topcow_mr_patient57_binary.stl` (40,565 triangles; 2,028,284 bytes).
- Model owner confirmed this folder is the same H2 CASILab/UNC volunteer.
- The NRRD was 52,429,325 bytes uncompressed; it is stored compressed to meet the repository's file-size guidance.
