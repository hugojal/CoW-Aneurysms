import pickle, numpy as np, networkx as nx
def reduced(c):
    s=pickle.load(open(f'skel_{c}.pkl','rb')); pts,rad,adj=s['pts'],s['rad'],s['adj']
    G=nx.Graph()
    for i,a in enumerate(adj):
        for j in a:
            if i<j: G.add_edge(i,j,w=float(np.linalg.norm(pts[i]-pts[j])))
    key=[n for n in G if G.degree(n)!=2]
    R=nx.Graph(); seen=set()
    for n in key:
        for nb in G[n]:
            if (n,nb) in seen: continue
            path=[n,nb]; seen.add((n,nb))
            while G.degree(path[-1])==2:
                nxt=[x for x in G[path[-1]] if x!=path[-2]][0]; path.append(nxt)
            seen.add((path[-1],path[-2]))
            L=sum(G[path[k]][path[k+1]]['w'] for k in range(len(path)-1))
            R.add_edge(path[0],path[-1],path=path,L=L,r=float(rad[path].mean()))
    return pts,rad,G,R
