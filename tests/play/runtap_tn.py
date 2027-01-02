"""Terranigma: what the double tap needs (as runtap.py for Illusion of Gaia). Not used in the end: the game itself runs while Y is held with a direction, 89 dots in 40 steps, twice 83, walking 58.   T=100 ./run.sh runtap_tn.py"""
import sys,glob,shutil,os,time
from play import *
import numpy as np
p=Play('tn','runtap_tn'); os.makedirs(p.d+'/st',exist_ok=True); p.run('',30); w=lambda a:int(p.ram[a])|int(p.ram[a+1])<<8; pos=lambda:(w(0x1000),w(0x1002)); T0=time.time()
F=sorted(glob.glob(H+'/play/run/t_full_port/st/leg_*.json'),key=os.path.getmtime); F=F[::max(1,len(F)//40)]; L=[]; AX=dict(right=(0,1),left=(0,-1),down=(1,1),up=(1,-1))
def go(seq,n=40):
    p.load('x'); p.run('',6)
    for b,k in seq: p.run(b,k)
    a=pos(); p.run(seq[-1][0],n); return a,pos()
def far(d,r): i,g=AX[d]; return (r[1][i]-r[0][i])*g
for f in F:
    if len(L)>=3 or time.time()-T0>35: break
    for e in ('.json','.sav'): shutil.copy(f[:-5]+e,p.d+'/st/x'+e)
    for d in AX:
        wk,rn=far(d,go([(d,7)])),far(d,go([(d,3),('',4),(d,1)]))
        if wk>=30 and rn>wk*1.3: L.append((f,d,wk,rn)); print(os.path.basename(f)[:-5],'map %x'%w(0x47e),d,'walks',wk,'runs',rn,flush=True); break
if not L: print('nowhere to run found'); p.quit(); sys.exit(1)
f,d,wk,rn=L[0]; [shutil.copy(f[:-5]+e,p.d+'/st/x'+e) for e in ('.json','.sav')]; half=(wk+rn)/2
for a in (1,2,3,5,8): print('  on',a,'off',[b for b in (1,2,3,4,6,9,12,16,20) if far(d,go([(d,a),('',b),(d,1)],30))>half*.75],flush=True)
def snap(seq,n): go(seq,n); return np.array(p.ram[:0x2000]).copy()
R=[snap([(d,3),('',4),(d,1)],n) for n in (10,16,23,31)]; W=[snap([(d,8)],n) for n in (10,16,23,31)]; S=[snap([('',8)],n) for n in (0,9)]
c=[a for a in range(0x40,0x2000) if len({int(x[a]) for x in R})==1 and int(R[0][a]) not in {int(x[a]) for x in W+S} and len({int(x[a]) for x in W})==1]; print('only while running:',[('%04x'%a,'%02x'%R[0][a],'walking %02x'%W[0][a],'standing %02x'%S[0][a]) for a in c][:24])
for z in (0,1,2,3,4,6,8,12): print('  walking 20, still',z,'then on off:',[(a,b) for a,b in ((1,1),(2,2),(3,3)) if far(d,go([(d,20)]+([('',z)] if z else [])+[(d,a),('',b),(d,1)],24))>half*.6],flush=True)
p.quit()
