import glob,os,json,sys,numpy as np,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from port import sheet,H
tag=sys.argv[1] if len(sys.argv)>1 else 'new'
def load(p): w=int(p.split('.')[-3]); return np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]
R=[]
for p in sorted(glob.glob(f'{H}/runs/tnw_{tag}_g*/dump/*.wide.bgrx')):
    a=load(p).astype(int)[40:210]; l=(a.shape[1]-256)//2
    for side,x in ((0,l),(1,l+256)):
        o=a[:,x-10:x-2] if side==0 else a[:,x+2:x+10]; i=a[:,x+2:x+10] if side==0 else a[:,x-10:x-2]
        if o.max()<24 or i.max()<24: continue
        # brightness/tint step over the edge, against the usual step between neighbouring 8-pixel strips
        s=np.abs(o.mean((0,1))-i.mean((0,1))).max(); st=[np.abs(a[:,q:q+8].mean((0,1))-a[:,q+12:q+20].mean((0,1))).max() for q in range(l+10,l+230,20)]; g=(np.abs(a[:,x]-a[:,x-1]).max(1)>10).mean(); gs=[(np.abs(a[:,q]-a[:,q-1]).max(1)>10).mean() for q in range(l+8,l+250,8)]
        R.append((round(float(g-np.percentile(gs,90)),2),round(float(s-np.percentile(st,90)),1),os.path.basename(p)[:4],'left' if side==0 else 'right',p))
R.sort(key=lambda r:-(max(r[0],0)*40+max(r[1],0))); B=[r for r in R if r[0]>.1 and r[1]>4]; print('edges',len(R),'suspicious',len(B),'maps',len({r[2][:3] for r in B})); print([r[:4] for r in B][:40])
seen=[];P=[]
for r in B:
    if r[2][:3] not in seen: seen.append(r[2][:3]); P.append(load(r[4])[::1])
json.dump(seen,open(H+'/runs/seam3.json','w')); P=P[:15]
if P: sheet([P[i:i+3] for i in range(0,len(P),3)],'/tmp/quintet-work/an/seam3.png')
