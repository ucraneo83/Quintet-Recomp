# straight cut at the edge of the original picture: how much sharper is that line than the lines around it?
import sys,os,glob,numpy as np
H=os.path.expanduser('~/quintet')
def load(p): w=int(p.split('.')[-3]); return np.fromfile(p,np.uint8).reshape(-1,w,4)[40:216,:,:3].astype(int)
def seam(a):
    l=(a.shape[1]-256)//2; g=(np.abs(np.diff(a,axis=1)).max(2)>24).mean(0); o=[]
    for x in (l-1,l+255):
        blk=a[:,:l] if x<128 else a[:,l+256:]
        if blk.max()<30 or blk.reshape(-1,3).std(0).max()<4: o.append(0); continue   # plain side
        # tiles change every 8 px anyway: compare with the other tile borders of the same phase
        ph=[g[k] for k in range(x%8,a.shape[1]-1,8) if k!=x]; o.append(g[x]-np.percentile(ph,97))
    return max(o)
for tag,pat in (('Gaia before','gw1_*'),('Gaia now','gw0_*'),('Terranigma','tnt*')):
    F=sorted(glob.glob(f'{H}/runs/{pat}/dump/*.wide.bgrx')); R=[(seam(load(p)),p) for p in F]; n=sum(s>.08 for s,_ in R)
    print(tag,'pictures',len(F),'with a cut',n,'scenes',len({os.path.basename(p)[:3] for s,p in R if s>.08}),[(os.path.basename(p)[:4],round(s,2)) for s,p in sorted(R,reverse=True)[:8]])
    if tag=='Terranigma': top=[p for s,p in sorted(R,reverse=True)[:15]]
sys.path.insert(0,'/tmp/quintet-work/an')
from port import sheet
def full(p): w=int(p.split('.')[-3]); return np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]
sheet([[full(p) for p in top[i:i+5]] for i in range(0,15,5)],'/tmp/quintet-work/an/seam.png')
