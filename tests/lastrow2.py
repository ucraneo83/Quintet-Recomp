import os,glob,numpy as np,collections
H=os.path.expanduser('~/quintet')
for tag,pat in (('Gaia','gs_*/dump/*c.*.wide.bgrx'),('Terranigma','tnt*/dump/*c.*.wide.bgrx')):
    c=collections.Counter(); ex={}
    for p in sorted(glob.glob(f'{H}/runs/{pat}')):
        w=int(p.split('.')[-3]); a=np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,:3].max(2); l=(w-256)//2; bl=lambda y,x0,x1:float((a[y,x0:x1]<8).mean())
        if bl(100,l,l+256)>.6 or not(bl(223,l,l+256)>.95 and bl(221,l,l+256)<.5): continue
        n=sum(bl(y,l,l+256)>.95 for y in range(215,224)); side=(bl(223,0,l-2)>.95,bl(223,l+258,w)>.95); lit=(bl(221,0,l-2)<.5,bl(221,l+258,w)<.5)
        k=(n,'sides black too' if all(s or not q for s,q in zip(side,lit)) else 'only the middle'); c[k]+=1; ex.setdefault(k,os.path.basename(p)[:4])
    print(tag,dict(c),ex)
