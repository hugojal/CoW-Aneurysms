import numpy as np, trimesh, json, pickle, os
res=pickle.load(open('stage4.pkl','rb'))
OUT="C:/Users/hugoj/Desktop/UNI/3er/MOs/Project/geometry/meshmixer_processed/"
os.makedirs(OUT,exist_ok=True)
DATE="20261020"

def name_openings(ops):
    names=[]; cnt={}
    for o in ops:
        x,y,z=o['centre_end']
        if o['kind']=='inlet_ICA': n='inlet_ICA_L' if x>0 else 'inlet_ICA_R'
        elif o['kind']=='inlet_BA': n='inlet_BA'
        else:
            side='L' if x>0 else 'R'
            if y>5: base=f'outlet_PCA_{side}'
            elif abs(x)<8 and y<-10: base='outlet_ACA'
            else: base=f'outlet_MCA_{side}'
            cnt[base]=cnt.get(base,0)+1; n=f'{base}_{cnt[base]}'
        names.append(n)
    return names

for c,r in res.items():
    V,F=r['V'],r['F']; m=trimesh.Trimesh(V,F,process=False)
    names=name_openings(r['openings'])
    nrm=m.face_normals; cen=V[F].mean(1)
    zone=np.full(len(F),-1)
    for k,o in enumerate(r['openings']):
        ax=o['axis']; org=o['centre_end']
        dist=np.abs((V[F]-org)@ax).max(1)        # all 3 vertices on the cap plane
        sel=(dist<0.03)&(nrm@ax>0.95)&(np.linalg.norm(cen-org,axis=1)<o['diameter']*1.2)
        zone[sel&(zone<0)]=k
    print(c)
    for k,(n,o) in enumerate(zip(names,r['openings'])):
        print('  %-14s D=%.2f mm  area=%.2f mm2  cap faces=%d  (expected ~%d)  end=%s'%(n,o['diameter'],o['area'],(zone==k).sum(),o['area']/(0.433*0.4**2),np.round(o['centre_end'],1)))
    # quality
    e=m.edges_unique_length; a=m.area_faces
    tri=V[F]; L=np.stack([np.linalg.norm(tri[:,1]-tri[:,2],axis=1),np.linalg.norm(tri[:,0]-tri[:,2],axis=1),np.linalg.norm(tri[:,0]-tri[:,1],axis=1)],1)
    ang=np.degrees(np.arccos(np.clip((L[:,[1,2,0]]**2+L[:,[2,0,1]]**2-L**2)/(2*L[:,[1,2,0]]*L[:,[2,0,1]]+1e-12),-1,1))); minang=ang.min(1)
    print('  faces',len(F),'watertight',m.is_watertight,'vol %.3f mL'%(m.volume/1000),'area %.0f mm2'%m.area,'edge mean %.3f p1 %.3f p99 %.3f min %.4f'%(e.mean(),np.percentile(e,1),np.percentile(e,99),e.min()))
    print('  min-angle: <10deg %d, <20deg %d, median %.1f'%((minang<10).sum(),(minang<20).sum(),np.median(minang)),'| degenerate (area<1e-4):',(a<1e-4).sum())
    r['names']=names; r['zone']=zone
pickle.dump(res,open('stage5.pkl','wb'))
