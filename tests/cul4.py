# same moments, old and fixed program: game memory equal? (the sprite list itself, 0486-06A6, may differ)
import glob,os,sys,numpy as np
H=os.path.expanduser('~/quintet/runs/'); n=0; bad=[]; full=0; sprites=0
for p in sorted(glob.glob(H+'cul2new*/dump/*.wram.bin')):
    q=p.replace('cul2new','cul2old')
    if not os.path.exists(q): continue
    a,b=np.fromfile(p,np.uint8),np.fromfile(q,np.uint8); d=np.nonzero(a!=b)[0]; o=[x for x in d if not 0x486<=x<0x6a8]; n+=1; sprites+=len(d)!=len(o)
    if o: bad.append((os.path.basename(p)[:14],len(o),[hex(x) for x in o[:5]]))
    O=np.fromfile(p.replace('.wram.bin','.oam.bin'),np.uint8); full+=int((O[1:512:4]<224).sum())>=126
print('moments',n,'with more sprites drawn',sprites,'other memory differs',len(bad),bad[:8],'sprite table full',full)
