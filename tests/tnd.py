import sys,os,glob,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from port import sheet,H
def wd(p): w=int(p.split('.')[-3]); return np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]
A,B=sys.argv[1:3]; R=[]; N=[]
for p in sorted(glob.glob(f'{H}/runs/tnw_{A}_g*/dump/*.wide.bgrx'),key=os.path.basename):
    q=glob.glob(f'{H}/runs/tnw_{B}_g*/dump/'+os.path.basename(p))
    if not q: continue
    a,b=wd(p),wd(q[0]); l=(a.shape[1]-256)//2; e=(np.abs((a[:223,l+8:l+248]>>3).astype(int)-(b[:223,l+8:l+248]>>3)).max(2)>0)
    if e.mean()>.002:
        m1,m2=(np.fromfile(x.rsplit('.',3)[0]+'.wram.bin',np.uint8) for x in (p,q[0])); ys,xs=np.nonzero(e); N.append((os.path.basename(p)[:4],round(float(e.mean()),3),'x',int(xs.min()),int(xs.max()),'y',int(ys.min()),int(ys.max()),'mem',[hex(x) for x in np.nonzero(m1!=m2)[0][:4]],int((m1!=m2).sum()))); d=np.zeros_like(a[:,l:l+256]); d[:223,8:248][e]=255; R.append(np.concatenate([a[:,l:l+256],b[:,l:l+256],d],1)[::2,::2])
print(len(N)); [print(n) for n in N]; sheet([R[i:i+2] for i in range(0,len(R),2)],'/tmp/quintet-work/an/tnd.png')
