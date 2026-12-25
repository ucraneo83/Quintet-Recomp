import sys,os,glob,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from port import sheet,H
def wd(p): w=int(p.split('.')[-3]); return np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]
A=sorted(glob.glob(f'{H}/runs/tnw_{sys.argv[1]}_*/dump/*.wide.bgrx'),key=os.path.basename); n=0; bad=[]; mem=[]; rows=[]
for p in A:
    q=glob.glob(f'{H}/runs/tnw_{sys.argv[2]}_*/dump/'+os.path.basename(p)); 
    if not q: continue
    a,b=wd(p),wd(q[0]); l=(a.shape[1]-256)//2; n+=1; d=(np.abs((a[:223,l+8:l+248]>>3).astype(int)-(b[:223,l+8:l+248]>>3)).max(2)>0).mean()
    if d>.002: bad.append((os.path.basename(p)[:4],round(float(d),3)))
    m1,m2=(np.fromfile(x.rsplit('.',3)[0]+'.wram.bin',np.uint8) for x in (p,q[0])); k=int((m1!=m2).sum()); 
    if k: mem.append((os.path.basename(p)[:4],k))
    if os.path.basename(p)[3]=='c': rows.append(np.concatenate([a[::2,::2],np.full((112,4,3),255,np.uint8),b[::2,::2]],1))
print('pictures',n,'middle differs',len(bad),bad[:14],'| memory differs',len(mem),mem[:8]); k=int(sys.argv[3]) if len(sys.argv)>3 else 3
sheet([rows[i:i+k] for i in range(0,min(len(rows),k*7),k)],'/tmp/quintet-work/an/tnwc.png')
