"""Is Y free? (Y alone; with a direction Terranigma itself runs on Y: see runtap_tn.py.) In the original game (snes9x): Y against nothing pressed, in play and in every menu that a few buttons open; memory compared. Basis of the RUN button.   T=100 ./run.sh ybutton.py iog|tn"""
import sys,glob,shutil,os
from play import *
import numpy as np
g=sys.argv[1]; SRC={'iog':'g_full_emu','tn':'t_full_emu'}[g]; F=sorted(glob.glob(f'{H}/play/run/{SRC}/st/leg_*.json'),key=os.path.getmtime); F=F[::max(1,len(F)//5)][:5]; print(len(F),'places'); e=Emu(g,'ybutton_'+g); os.makedirs(e.d+'/st',exist_ok=True); bad=0
WAYS=dict(play=[],select=[('select',4),('',90)],start=[('start',4),('',90)],l=[('l',4),('',60)],x=[('x',4),('',90)],**{'select a':[('select',4),('',120),('a',4),('',90)],'select right a':[('select',4),('',120),('right',4),('',40),('a',4),('',90)],'start a':[('start',4),('',90),('a',4),('',90)]})
def ram(way,b):
    e.load('x'); e.run('',4); [e.run(x,n) for x,n in way]; e.run(b,4); e.run('',40); return np.array(e.ram[:0x20000]).copy()
for f in F:
    for x in ('.json','.sav'): shutil.copy(f[:-5]+x,e.d+'/st/x'+x)
    for n,way in WAYS.items():
        a,a2,y,b=ram(way,''),ram(way,''),ram(way,'y'),ram(way,'b'); noise=a!=a2; pads=np.zeros(len(a),bool); d=np.flatnonzero((y!=a)&~noise); k=np.flatnonzero((b!=a)&~noise)
        print(os.path.basename(f)[4:-5],n,'| Y changes',len(d),[hex(v) for v in d[:8]],'| B changes',len(k),flush=True) if len(d) else None; bad+=len(d)>6
print('places and menus where Y does something:',bad); sys.exit(bad>0)
