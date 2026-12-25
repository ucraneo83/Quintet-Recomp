# Terranigma: middle 256 columns and memory of two runs with different picture widths
import sys,os,glob,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from port import sheet,H
def wd(p): w=int(p.split('.')[-3]); a=np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]; l=(w-256)//2; return a,a[:,l:l+256]
A,B=sys.argv[1:3]; n=0; N=[]; R=[]; mem=0; W=set()
for p in sorted(glob.glob(f'{H}/runs/tnw_{A}_g*/dump/*.wide.bgrx'),key=os.path.basename):
    q=glob.glob(f'{H}/runs/tnw_{B}_g*/dump/'+os.path.basename(p).split('.')[0]+'.*.wide.bgrx')
    if not q: continue
    (fa,a),(fb,b)=wd(p),wd(q[0]); n+=1; W.add((fa.shape[1],fb.shape[1])); e=(np.abs((a[:223,8:248]>>3).astype(int)-(b[:223,8:248]>>3)).max(2)>0)
    m1,m2=(np.fromfile(x.rsplit('.',3)[0]+'.wram.bin',np.uint8) for x in (p,q[0])); k=int((m1!=m2).sum()); mem+=k>0
    if e.mean()>.002 or k: N.append((os.path.basename(p)[:4],round(float(e.mean()),3),k)); d=np.zeros_like(a); d[:223,8:248][e]=255; R.append(np.concatenate([a,b,d],1)[::2,::2])
print('pictures',n,'widths',W,'| middle differs',sum(1 for x in N if x[1]>.002),'| memory differs',mem,N[:12])
if R: sheet([R[i:i+2] for i in range(0,min(len(R),16),2)],'/tmp/quintet-work/an/tnd2.png')
