# Terranigma build 9 against build 7: the whole wide picture, and the differing memory of map 19c
import glob,os,json,numpy as np
H=os.path.expanduser('~/quintet/runs/'); n=0; D=[]
for p in sorted(glob.glob(H+'tnw_r9_g*/dump/*.wide.bgrx')):
    q=glob.glob(H+'tnw_r7_g*/dump/'+os.path.basename(p))
    if not q: continue
    n+=1; w=int(p.split('.')[-3]); a,b=(np.fromfile(x,np.uint8).reshape(-1,w,4)[:224,:,:3] for x in (p,q[0])); d=(a!=b).any(2)
    if d.any(): y,x=np.nonzero(d); D.append((os.path.basename(p)[:4],int(d.sum()),'x',int(x.min()),int(x.max()),'y',int(y.min()),int(y.max())))
print('whole pictures compared',n,'differ',len(D),D[:12])
for t in ('19cb','19cc'):
    f=[glob.glob(H+f'tnw_{v}_g*/dump/{t}.wram.bin')[0] for v in ('r9','r7')]; a,b=(np.fromfile(x,np.uint8) for x in f); d=np.nonzero(a!=b)[0]; W=lambda m,x:int(m[x])|int(m[x+1])<<8
    print(t,[(hex(x),int(a[x]),int(b[x])) for x in d],'hero',W(a,0x1000),W(a,0x1002),'/',W(b,0x1000),W(b,0x1002))
    g=glob.glob(H+f'tnw_r8_g*/dump/{t}.wram.bin'); print('   build 8 has this moment:',bool(g), int((np.fromfile(g[0],np.uint8)!=b).sum()) if g else '')
