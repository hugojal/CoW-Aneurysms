import pickle, json, numpy as np, networkx as nx
from scipy.spatial import cKDTree
from graphlib import reduced

# landmark coordinates read from the skeleton (Meshmixer frame, mm)
LM = {
 'AN208': dict(stumps=[(-30,-54,6),(18,-54,3)], hubs=[(-14,-58,56),(6,-57,55),(-4,-51,46)],
               ba_cut=(-4,-48,35), va_junction=(0,-45,26)),
 'AN213': dict(stumps=[(-29,-45,8),(27,-50,8)], hubs=[(-10,-64,40),(12,-65,41),(5,-54,42)],
               ba_cut=(-2,-51,32), va_junction=(-6,-47,22)),
}
R_TWIG=0.75; DD=45.0; MARGIN=6.0
AN={'AN208':np.array([4.5,-58.4,53.7]),'AN213':np.array([-35.0,-71.5,45.9])}

def nearest(tree, p): return int(tree.query(np.array(p,float))[1])

def stage1(c, verbose=True):
    pts,rad,G,R=reduced(c)
    tree=cKDTree(pts); L=LM[c]
    # --- iterative thin dead-end pruning on the voxel graph
    removed={}
    while True:
        pts_,rad_,G2,R2=None,None,None,None
        Rk=nx.Graph(); 
        # rebuild reduced graph from current G
        key=[n for n in G if G.degree(n)!=2]; seen=set()
        for n in key:
            for nb in G[n]:
                if (n,nb) in seen: continue
                path=[n,nb]; seen.add((n,nb))
                while G.degree(path[-1])==2:
                    nxt=[x for x in G[path[-1]] if x!=path[-2]][0]; path.append(nxt)
                seen.add((path[-1],path[-2]))
                Rk.add_edge(path[0],path[-1],path=path,r=float(rad[path].mean()))
        def _L(d): return sum(np.linalg.norm(pts[d['path'][k]]-pts[d['path'][k+1]]) for k in range(len(d['path'])-1))
        def _near_an(d): return np.min(np.linalg.norm(AN[c][None,:]-pts[d['path']],axis=1))<14
        prune=[(u,v,d) for u,v,d in Rk.edges(data=True) if (Rk.degree(u)==1 or Rk.degree(v)==1) and (d['r']<R_TWIG or (_L(d)<4.0 and d['r']<1.8 and not _near_an(d)))]
        if not prune: break
        for u,v,d in prune:
            p=d['path']; leaf=u if Rk.degree(u)==1 else v
            inner=p[1:] if p[0]==leaf else p[:-1]   # drop the leaf end? remove path except the junction end
            junc=v if leaf==u else u
            for n in p:
                if n!=junc and n in G: G.remove_node(n); removed[n]='twig'
    # protect: keep largest component
    comp=max(nx.connected_components(G),key=len); G=G.subgraph(comp).copy()
    hubs=[nearest(tree,h) for h in L['hubs']]
    stumps=[nearest(tree,s) for s in L['stumps']]
    bacut=nearest(tree,L['ba_cut']); vaj=nearest(tree,L['va_junction'])
    for h in hubs+stumps+[bacut,vaj]: assert h in G, (c,h)
    # VA side: component of G - bacut containing vaj
    H=G.copy(); H.remove_node(bacut)
    vaside=nx.node_connected_component(H,vaj)
    assert hubs[2] not in vaside
    # margin of 6 mm of VA-side vessel below the BA cut (sliced away later by the plane)
    dva=nx.single_source_dijkstra_path_length(G,bacut,cutoff=MARGIN,weight='w')
    va_margin=set(n for n in dva if n in vaside)
    # multi-source distance from hubs (never through the VA side)
    Gnv=G.copy(); Gnv.remove_nodes_from(vaside)
    dist={}; pred={}
    for h in hubs:
        d,pth=nx.single_source_dijkstra(Gnv,h,weight='w')
        for n,v in d.items():
            if n not in dist or v<dist[n]: dist[n]=v; pred[n]=pth[n]
    keep=set(n for n,v in dist.items() if v<=DD+MARGIN)
    protected=set()
    for s_ in stumps:
        hb=min(hubs[:2],key=lambda h: nx.shortest_path_length(Gnv,h,s_,weight='w'))
        protected.update(nx.shortest_path(Gnv,hb,s_,weight='w'))
    protected.update(nx.shortest_path(Gnv,bacut,hubs[2],weight='w'))
    keep.update(protected); keep.update(va_margin)
    keep=set(n for n in keep if n in G)
    Gk=G.subgraph(keep); comp=[cc for cc in nx.connected_components(Gk) if hubs[0] in cc][0]
    keep=set(comp)
    info=dict(hubs=hubs,stumps=stumps,bacut=bacut,vaj=vaj)
    info['protected']=protected; info['vaside']=vaside
    return pts,rad,G,keep,dist,pred,info,removed

if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for c in ['AN208','AN213']:
        pts,rad,G,keep,dist,pred,info,removed=stage1(c)
        # frontier = keep nodes with a G-neighbour not kept
        front=[n for n in keep if dist.get(n,1e9)<=DD and n not in info['protected'] and any((nb not in info['vaside']) and dist.get(nb,1e9)>DD and nb not in info['protected'] for nb in G[n])]
        print(c,'skeleton nodes kept',len(keep),'of',len(pts),'| frontier nodes',len(front))
        fig,axs=plt.subplots(1,2,figsize=(22,10))
        for a,(i,j) in zip(axs,[(0,2),(0,1)]):
            allp=np.array(list(G.nodes)); a.plot(pts[allp,i],pts[allp,j],'.',ms=1,color='0.8')
            kk=np.array(sorted(keep)); a.scatter(pts[kk,i],pts[kk,j],s=3,c=rad[kk],cmap='viridis')
            ff=np.array(front); a.plot(pts[ff,i],pts[ff,j],'rx',ms=9)
            for h in info['hubs']: a.plot(pts[h,i],pts[h,j],'k*',ms=16)
            a.set_aspect('equal'); a.set_title(f'{c} kept skeleton (red x = cut frontier, star = hubs)')
        plt.tight_layout(); plt.savefig(f'stage1_{c}.png',dpi=55); plt.close()
        for n in sorted(front,key=lambda n:pts[n,0]): print('   frontier',n,np.round(pts[n],0),'r=%.2f dist=%.0f'%(rad[n],dist.get(n,-1)))
