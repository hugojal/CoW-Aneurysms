import numpy as np, trimesh, pickle
from stage2 import build, boundary_edges, loops_from_edges

def poly_area(P,ax):
    c=P.mean(0); a=np.zeros(3)
    for i in range(len(P)): a+=np.cross(P[i]-c,P[(i+1)%len(P)]-c)
    return abs(a@ax)/2

def finish(cur,planes,h=0.45,ext_in=5.0,ext_out=3.0):
    V=[v for v in cur.vertices]; F=[list(f) for f in cur.faces]
    loops=loops_from_edges(boundary_edges(cur.faces))
    openings=[]; filled=0
    for lp in loops:
        P=cur.vertices[lp]
        match=None
        for k,pl in enumerate(planes):
            if np.abs((P-pl['origin'])@pl['axis']).max()<1e-3: match=k; break
        if match is None:                      # small twig hole: fan fill
            c=P.mean(0); ci=len(V); V.append(c)
            for a,b in zip(lp,lp[1:]+lp[:1]): F.append([b,a,ci])
            filled+=1; continue
        pl=planes[match]; ax=pl['axis']
        A=poly_area(P,ax); D=2*np.sqrt(A/np.pi)
        if D<1.2 and not pl['kind'].startswith('inlet'):   # tiny stub: close flat, no extension
            c=P.mean(0); ci=len(V); V.append(c)
            for a,b in zip(lp,lp[1:]+lp[:1]): F.append([b,a,ci])
            filled+=1; continue
        Lext=(ext_in if pl['kind'].startswith('inlet') else ext_out)*D
        n=max(2,int(np.ceil(Lext/h))); hh=Lext/n
        prev=list(lp)
        for k in range(1,n+1):
            ring=[]
            for q in lp:
                V.append(V[q]+ax*(k*hh)); ring.append(len(V)-1)
            for i in range(len(lp)):
                a0,b0=prev[i],prev[(i+1)%len(lp)]; a1,b1=ring[i],ring[(i+1)%len(lp)]
                F.append([b0,a0,a1]); F.append([b0,a1,b1])
            prev=ring
        ci=len(V); cen=np.mean([V[q] for q in prev],axis=0); V.append(cen)
        for i in range(len(prev)): F.append([prev[(i+1)%len(prev)],prev[i],ci])
        openings.append(dict(kind=pl['kind'],centre_cut=P.mean(0),centre_end=cen,axis=ax,diameter=D,area=A,ext_len=Lext,plane_origin_end=cen))
    M=trimesh.Trimesh(np.array(V),np.array(F),process=False); M.merge_vertices()
    return M,openings,filled

if __name__=='__main__':
    out={}
    for c in ['AN208','AN213']:
        cur,planes,aux=build(c)
        M,op,filled=finish(cur,planes)
        print(c,'faces',len(M.faces),'watertight',M.is_watertight,'winding ok',M.is_winding_consistent,'volume mL %.3f'%(M.volume/1000),'holes filled',filled,'openings',len(op),'comps',len(M.split(only_watertight=False)))
        for o in op: print('   ',o['kind'],'D=%.2f mm'%o['diameter'],'ext=%.1f mm'%o['ext_len'])
        out[c]=(M,op,aux)
        M.export(f'stage3_{c}.stl')
    pickle.dump({c:(out[c][0].vertices,out[c][0].faces,out[c][1]) for c in out},open('stage3.pkl','wb'))
