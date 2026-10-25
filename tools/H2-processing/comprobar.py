import nrrd, numpy as np

data, h = nrrd.read("Segmentation.nrrd")
print("Dimensiones:", data.shape, "Tipo:", data.dtype)
print("Valores únicos:", np.unique(data))
print("Voxeles del segmento:", (data > 0).sum())
print("Tamaño de voxel:", h.get("space directions"))
print("Espacio:", h.get("space"))