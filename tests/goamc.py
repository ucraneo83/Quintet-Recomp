import glob,os,numpy as np
H=os.path.expanduser("~/quintet/runs/"); n=pic=mem=out=0; D=[]
for p in glob.glob(H+"goam_*/dump/*.wide.bgrx"):
    q=glob.glob(H+"goamold/*/dump/"+os.path.basename(p))
    if not q: continue
    w=int(p.split('.')[-3]); n+=1; a,b=(np.fromfile(x,np.uint8).reshape(-1,w,4)[:224,:,:3] for x in (p,q[0])); m,k=(np.fromfile(x.rsplit(".",3)[0]+".wram.bin",np.uint8) for x in (p,q[0])); d=(a!=b).any(2); e=int((m!=k).sum()); pic+=d.any(); d[32:40]=0; o=int(d.sum()); out+=o>0; mem+=e>0
    if o or e: D.append((os.path.basename(p)[:4],o,e))
print("compared with build 6:",n,"pictures; differ",pic,"; differ outside lines 32-39",out,"; memory differs",mem,D[:8],flush=True)
