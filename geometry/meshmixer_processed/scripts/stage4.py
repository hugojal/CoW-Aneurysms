import numpy as np, trimesh, json, pymeshlab as pml, pickle, os
from stage2 import build
from stage3 import finish
from stage1 import LM

def frame_from(c, aux, openings):
    """Ring frame: origin = centroid of the three ring hubs (both ICA termini + basilar tip);
       x = from the ICA terminus with smaller original x to the one with larger x (original +x kept);
       z = normal of the hub plane, sign chosen to agree with the original +z (superior); y = z cross x."""
    pts=aux['pts']; H=np.array([pts[h] for h in aux['info']['hubs']])      # [ICA(x-), ICA(x+), BA tip]
    o=H.mean(0)
    n=np.cross(H[1]-H[0],H[2]-H[0]); n/=np.linalg.norm(n)
    if n[2]<0: n=-n
    x=H[1]-H[0]; x-=n*(x@n); x/=np.linalg.norm(x); y=np.cross(n,x)
    R=np.vstack([x,y,n])
    ica=sorted([op for op in openings if op['kind']=='inlet_ICA'],key=lambda q:q['centre_cut'][0]); ba=[q for q in openings if q['kind']=='inlet_BA'][0]
    return o,R,ica,ba

def remesh(V,F,target=0.4):
    ms=pml.MeshSet(); ms.add_mesh(pml.Mesh(V,F))
    ms.meshing_isotropic_explicit_remeshing(iterations=12,adaptive=False,targetlen=pml.PureValue(target),featuredeg=30.0,
        checksurfdist=True,maxsurfdist=pml.PureValue(0.03),splitflag=True,collapseflag=True,swapflag=True,smoothflag=True,reprojectflag=True)
    m=ms.current_mesh(); return m.vertex_matrix(),m.face_matrix()

def process(c, target=0.4, verbose=False):
    cur,planes,aux=build(c,verbose=verbose)
    M,openings,filled=finish(cur,planes)
    o,R,ica,ba=frame_from(c,aux,openings)
    T=lambda X:(np.asarray(X)-o)@R.T
    V=T(M.vertices); F=M.faces
    for op in openings:
        op['centre_end']=T(op['centre_end']); op['centre_cut']=T(op['centre_cut']); op['axis']=R@op['axis']
    an=json.load(open('aneurysm_newframe.json'))[c]; an_c=T(np.array(an['aneurysm_pts']).mean(0))
    V2,F2=remesh(V,F,target)
    return dict(V=V2,F=F2,V0=V,F0=F,openings=openings,aneurysm_centre=an_c,origin=o,R=R,filled=filled,ica=ica,ba=ba)

if __name__=='__main__':
    res={}
    for c in ['AN208','AN213']:
        r=process(c); res[c]=r
        m=trimesh.Trimesh(r['V'],r['F'],process=False)
        H=np.array([r['R']@(aux_pts-r['origin']) for aux_pts in []]) if False else None
        print(c,'remeshed faces',len(m.faces),'watertight',m.is_watertight,'vol mL %.3f'%(m.volume/1000),'edge mean %.3f'%m.edges_unique_length.mean(),'aneurysm centre (aligned)',np.round(r['aneurysm_centre'],1))
        for k,op in enumerate(r['openings']): print('   ',k,op['kind'],'end centre',np.round(op['centre_end'],1),'axis',np.round(op['axis'],2),'D=%.2f'%op['diameter'])
    pickle.dump(res,open('stage4.pkl','wb'))
