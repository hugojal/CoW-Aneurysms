import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
def render(ax, V, F, axes=(0,2), depth=1, light=(0.3,0.3,1.0), color=(0.75,0.15,0.15), zmin=None):
    """Orthographic painter's-algorithm render. axes=(horizontal,vertical); depth=axis index used for depth; sign via light."""
    i,j=axes
    tri=V[F]
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/= (np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
    view=np.zeros(3); view[depth]=1.0
    s=np.sign(view[depth]) 
    dep=tri[:,:,depth].mean(1)
    order=np.argsort(-dep) if s>0 else np.argsort(dep)
    L=np.array(light); L/=np.linalg.norm(L)
    sh=np.clip(np.abs(n@view)*0.7+0.3,0.2,1.0)
    cols=np.array(color)[None,:]*sh[:,None]
    pc=PolyCollection(tri[order][:,:,[i,j]],facecolors=cols[order],edgecolors='none',linewidths=0)
    ax.add_collection(pc)
    ax.set_xlim(V[:,i].min()-2,V[:,i].max()+2); ax.set_ylim(V[:,j].min()-2,V[:,j].max()+2); ax.set_aspect('equal')
