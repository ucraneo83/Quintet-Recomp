"""Illusion of Gaia, the original (snes9x): does Y do anything in the field? Standing, walking, running, attacking, with and without Y, all over the game: memory compared (the pad's own words left out).
T=110 ./run.sh yfield.py [every n-th place]"""
import sys,glob,shutil,os,time
from play import *
import numpy as np
F=sorted(glob.glob(H+'/play/run/g_full_emu/st/leg_*.json'),key=os.path.getmtime)[::int(sys.argv[1]) if len(sys.argv)>1 else 2]; e=Emu('iog','yfield'); os.makedirs(e.d+'/st',exist_ok=True); bad=n=0; T0=time.time(); forms={}
WAYS=[[('',40)],[('right',40)],[('up',40)],[('left',2),('',2),('left',36)],[('down a',4),('down',30)],[('l',40)]]
def ram(way,y): e.load('x'); e.run('',3); [e.run((b+' y').strip() if y else b,k) for b,k in way]; r=np.array(e.ram[:0x2000]).copy(); r[0x650:0x668]=0; return r
for f in F:
    if time.time()-T0>95: print('stopped for time'); break
    for x in ('.json','.sav'): shutil.copy(f[:-5]+x,e.d+'/st/x'+x)
    for w in WAYS:
        a=ram(w,0); noise=a!=ram(w,0); d=np.flatnonzero((ram(w,1)!=a)&~noise); d=[v for v in d if v>0x1ff]; n+=1; fm=int(e.ram[0xad4]); forms[fm]=forms.get(fm,0)+1
        if len(d)>4: bad+=1; print('LOOK',os.path.basename(f)[4:-5],w,len(d),[hex(v) for v in d[:8]],flush=True)
print(n,'tries, by hero (0 Will, 1 Freedan, 2 Shadow)',forms,'| Y does something in',bad); sys.exit(bad>0)
