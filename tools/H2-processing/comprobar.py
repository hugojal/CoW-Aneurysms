import sys
from pathlib import Path
import nrrd, numpy as np
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_NRRD = REPO_ROOT / "models" / "H2" / "0_input" / "Segmentation.nrrd"

nrrd_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_NRRD
data, h = nrrd.read(str(nrrd_path))
print("Dimensiones:", data.shape, "Tipo:", data.dtype)
print("Valores únicos:", np.unique(data))
print("Voxeles del segmento:", (data > 0).sum())
print("Tamaño de voxel:", h.get("space directions"))
print("Espacio:", h.get("space"))
