import numpy as np, trimesh, networkx as nx
from scipy.spatial import cKDTree
from stage1 import stage1, LM

def boundary_edges(F):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])
    s=np.sort(e,axis=1); u,inv,cnt=np.unique(s,axis=0,return_inverse=True,return_counts=True)
    return e[cnt[inv.ravel()]==1]          # directed edges as in faces

def loops_from_edges(be):
    nxt={}; 
    for a,b in be: nxt.setdefault(a,[]).append(b)
    used=set(); loops=[]
    for a,b in be:
        if (a,b) in used: continue
        loop=[a]; cur=(a,b); used.add(cur)
        while True:
            loop.append(cur[1]); cands=[x for x in nxt.get(cur[1],[]) if (cur[1],x) not in used]
            if not cands: break
            cur=(cur[1],cands[0]); used.add(cur)
            if cur[1]==loop[0]: break
        if loop[-1]==loop[0]: loops.append(loop[:-1])
        else: loops.append(loop)
    return loops

def assign_vertices(V,pts,rad,k=48):
    tree=cKDTree(pts); d,idx=tree.query(V,k=k)
    score=d-rad[idx]; return idx[np.arange(len(V)),score.argmin(1)]

def path_back(pred_path, pts, n, dist_mm):
    """walk back along pred path from node n until dist_mm covered; return that node's coordinate"""
    p=pred_path[n]; acc=0.0; prev=pts[n]
    for q in reversed(p[:-1]):
        acc+=np.linalg.norm(pts[q]-prev); prev=pts[q]
        if acc>=dist_mm: break
    return pts[q]


def section_area(K,o,ax,rloc):
    """area of the cross-section loop closest to o (None if none)"""
    try: sec=K.section(plane_origin=o,plane_normal=ax)
    except Exception: return None
    if sec is None: return None
    best=None
    for pl in sec.discrete:
        if len(pl)<6 or np.linalg.norm(pl[0]-pl[-1])>1e-6: continue
        P=pl[:-1]; c=P.mean(0); a=np.zeros(3)
        for i in range(len(P)): a+=np.cross(P[i]-c,P[(i+1)%len(P)]-c)
        A=abs(a@ax)/2; dd=np.linalg.norm(c-o)
        if dd<2.5*rloc+1.0 and (best is None or dd<best[0]): best=(dd,A)
    return None if best is None else best[1]

def refine_cut(K,pts,rad,path,n,rloc):
    """path: node list ordered inside -> outside ending at n. Try cut positions/orientations; choose most circular section."""
    cum=[0.0]
    for a,b in zip(path[:-1],path[1:]): cum.append(cum[-1]+np.linalg.norm(pts[b]-pts[a]))
    cum=np.array(cum); tot=cum[-1]; best=None
    for tback in [0.0,1.5,3.0,4.5,6.0]:
        s_node=tot-tback
        k=int(np.argmin(np.abs(cum-s_node))); o=pts[path[k]]
        for w in [3.0,5.0,8.0]:
            idx=[i for i in range(len(path)) if abs(cum[i]-s_node)<=w/2+0.5*0 or (cum[i]>=s_node-w and cum[i]<=s_node)]
            P=pts[[path[i] for i in sorted(set(idx))]]
            if len(P)<4: continue
            u,s_,vt=np.linalg.svd(P-P.mean(0)); ax=vt[0]
            if ax@(pts[path[-1]]-pts[path[max(0,k-6)]])<0: ax=-ax
            A=section_area(K,o,ax,rloc)
            if A is None: continue
            ratio=A/(np.pi*rloc**2); score=abs(np.log(ratio))+0.03*tback
            if best is None or score<best[0]: best=(score,o,ax,tback,w,ratio)
    return best

def build(c, Dd=45.0, verbose=True):
    pts,rad,G,keep,dist,pred,info,removed=stage1(c)
    L=LM[c]
    m=trimesh.load(f"models/{ {'AN208':'D1','AN213':'D2'}[c] }_A/0_input/{ {'AN208':'D1','AN213':'D2'}[c] }_A_surface-clean_20261019.stl")
    m=max(m.split(only_watertight=False),key=lambda p:len(p.faces)); V=m.vertices.copy(); F=m.faces.copy()
    asg=assign_vertices(V,pts,rad)
    keepmask=np.zeros(len(pts),bool); keepmask[list(keep)]=True
    fk=keepmask[asg[F]].all(1)
    K=trimesh.Trimesh(V,F[fk],process=False); K.remove_unreferenced_vertices()
    K=max(K.split(only_watertight=False),key=lambda p:len(p.faces))
    # --- cut definitions: (name, origin, outward_axis, region_nodes)
    cuts=[]
    Gk=G.subgraph(keep)
    # outlets: frontier groups
    front=[n for n in keep if dist.get(n,1e9)<=Dd and n not in info['protected'] and any((nb not in info['vaside']) and dist.get(nb,1e9)>Dd and nb not in info['protected'] for nb in G[n])]
    groups=[]
    for n in sorted(front,key=lambda n:-rad[n]):
        for g in groups:
            if np.linalg.norm(pts[g[0]]-pts[n])<4.0: g.append(n); break
        else: groups.append([n])
    for g in groups:
        n=g[0]
        if rad[n]<0.75: continue
        best=refine_cut(K,pts,rad,pred[n],n,rad[n])
        if best is None:
            back=path_back(pred,pts,n,3.0+rad[n]); ax=pts[n]-back; ax/=np.linalg.norm(ax); org=pts[n].copy(); extra='fallback'
        else:
            _,org,ax,tb,w,ratio=best; extra='t=%.1f w=%.0f ratio=%.2f'%(tb,w,ratio)
        if verbose: print('   outlet node',n,np.round(pts[n],0),'r=%.2f'%rad[n],extra)
        cuts.append(('outlet',org,ax,n,rad[n]))
    # inlets: ICA stumps and BA cut
    for k,s in enumerate(info['stumps']):
        hb=min(info['hubs'][:2],key=lambda h: nx.shortest_path_length(Gk,h,s,weight='w'))
        pth=nx.shortest_path(Gk,s,hb,weight='w'); acc=0; q=s
        for q in pth[1:]:
            acc+=np.linalg.norm(pts[q]-pts[s]); 
            if np.linalg.norm(pts[q]-pts[s])>=3.0: break
        ax=pts[s]-pts[q]; ax/=np.linalg.norm(ax)
        cuts.append(('inlet_ICA',pts[q],ax,s,rad[s]))
    bc=info['bacut']; tip=info['hubs'][2]; pth=nx.shortest_path(Gk,tip,bc,weight='w')
    q=pth[max(0,len(pth)-1-8)]; ax=pts[bc]-pts[q]; ax/=np.linalg.norm(ax)
    best=refine_cut(K,pts,rad,pth,bc,rad[bc])
    if best is not None:
        _,org,ax2,tb,w,ratio=best; ax=ax2
        if verbose: print('   BA refine t=%.1f w=%.0f ratio=%.2f'%(tb,w,ratio))
        cuts.append(('inlet_BA',org,ax,bc,rad[bc]))
    else: cuts.append(('inlet_BA',pts[bc].copy(),ax,bc,rad[bc]))
    # --- apply planar slices on branch regions
    Vk=K.vertices; Fk=K.faces; asgk=assign_vertices(Vk,pts,rad)
    cur=K
    planes=[]
    for kind,org,ax,n,r in cuts:
        # region = faces whose three vertices' nodes lie within 9 mm (graph) of node n
        near=nx.single_source_dijkstra_path_length(Gk,n,cutoff=9.0,weight='w')
        nodes=np.zeros(len(pts),bool); nodes[list(near.keys())]=True
        a=assign_vertices(cur.vertices,pts,rad)
        fm=nodes[a[cur.faces]].any(1)
        # extra guard: only faces within 4r+6 mm of the plane origin
        cen=cur.vertices[cur.faces].mean(1); fm&=np.linalg.norm(cen-org,axis=1)<(4*r+8)
        rest=trimesh.Trimesh(cur.vertices,cur.faces[~fm],process=False); br=trimesh.Trimesh(cur.vertices,cur.faces[fm],process=False)
        br.remove_unreferenced_vertices(); rest.remove_unreferenced_vertices()
        sl=trimesh.intersections.slice_mesh_plane(br,plane_normal=-ax,plane_origin=org,cap=False)
        cur=trimesh.util.concatenate([rest,sl]); cur.merge_vertices()
        planes.append(dict(kind=kind,origin=org,axis=ax,node=n,r=float(r)))
    cur=max(cur.split(only_watertight=False),key=lambda p:len(p.faces))
    return cur,planes,dict(pts=pts,rad=rad,info=info,keep=keep)

if __name__=='__main__':
    for c in ['AN208','AN213']:
        cur,planes,aux=build(c)
        be=boundary_edges(cur.faces); lps=loops_from_edges(be)
        print(c,'faces',len(cur.faces),'planes',len(planes),'boundary loops',len(lps))
        for p in planes: print('  ',p['kind'],np.round(p['origin'],1),'axis',np.round(p['axis'],2),'r=%.2f'%p['r'])
        sizes=sorted([len(l) for l in lps]); print('   loop sizes',sizes)
