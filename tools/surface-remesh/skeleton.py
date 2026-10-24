"""Step 0 (run once per model): voxelise the Meshmixer STL (pitch 0.4 mm), skeletonise it and save the voxel graph
(skel_<case>.pkl) that stage1.py reads. Largest connected component only.
Run from a folder that is NOT the data folder."""
import trimesh, numpy as np, pickle
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
D="models/"   # provenance script: original paths were models/<ID>_A/0_input/
pitch=0.4
for c in ['AN208','AN213']:
    m=trimesh.load(D+f'IntrA_{c}_maincomponent_20261019.stl')
    m=max(m.split(only_watertight=False),key=lambda p:len(p.faces))
    vox=m.voxelized(pitch).fill(); occ=vox.matrix.copy(); org=vox.transform[:3,3]
    dt=ndi.distance_transform_edt(occ)*pitch; sk=skeletonize(occ)
    idx=np.argwhere(sk); pts=org+idx*pitch; rad=dt[tuple(idx.T)]
    lut={tuple(i):k for k,i in enumerate(idx)}
    nb=[(a,b,c_) for a in(-1,0,1) for b in(-1,0,1) for c_ in(-1,0,1) if (a,b,c_)!=(0,0,0)]
    adj=[[] for _ in idx]
    for k,i in enumerate(idx):
        for d in nb:
            j=lut.get((i[0]+d[0],i[1]+d[1],i[2]+d[2]))
            if j is not None: adj[k].append(j)
    pickle.dump(dict(pts=pts,rad=rad,adj=adj,deg=np.array([len(a) for a in adj])),open(f'skel_{c}.pkl','wb'))
