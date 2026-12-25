import numpy as np,os
S='/tmp/quintet-work/final3/dump/'; H=os.path.expanduser('~/quintet/final/d_')
for g in ('sb','iog','tn'):
    for t in 'ab':
        for x in ('wram.bin','fb.bgrx'):
            a,b=[np.fromfile(f'{p}{g}/{t}.{x}',np.uint8) for p in (S,H)]
            print(g,t,x,a.size,b.size,int((a!=b).sum()) if a.size==b.size else 'SIZE',[hex(i) for i in np.flatnonzero(a!=b)[:5]] if a.size==b.size else '')
