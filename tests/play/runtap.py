"""Illusion of Gaia: what the double tap needs. Saved places with room to run; direction on A frames, off B, then held: how far in 40 frames, against walking; what changes in the game's memory while he runs;
a tap after long walking; turning. Basis of the RUN button (shared/run_button.h).   T=170 ./run.sh runtap.py"""
import sys,glob,shutil,os
from play import *
import numpy as np
p=Play('iog','runtap'); os.makedirs(p.d+'/st',exist_ok=True); p.run('',30); w=lambda a:int(p.ram[a])|int(p.ram[a+1])<<8; pos=lambda:(p.sw(0x1014),p.sw(0x1016))
F=sorted(glob.glob(H+'/play/run/g_full_port/st/leg_*.json'),key=os.path.getmtime); F=F[::max(1,len(F)//24)]; L=[]
AX=dict(right=(0,1),left=(0,-1),down=(1,1),up=(1,-1))
def go(seq,n=40):
    p.load('x'); p.run('',6); a=pos()
    for b,k in seq: p.run(b,k)
    s=pos(); p.run(seq[-1][0],n); return a,s,pos()
def far(d,r): i,g=AX[d]; return (r[2][i]-r[1][i])*g
for f in F:
    for e in ('.json','.sav'): shutil.copy(f[:-5]+e,p.d+'/st/x'+e)
    for d in AX:
        try: wk,rn=far(d,go([(d,7)])),far(d,go([(d,3),('',4),(d,1)]))
        except Exception as e: break
        if wk>=36 and rn>wk*1.5: L.append((f,d,wk,rn)); print(os.path.basename(f)[:-5],'map %02x'%w(0x644),d,'walks',wk,'runs',rn,flush=True); break
    if len(L)>=4: break
if not L: print('nowhere to run'); p.quit(); sys.exit(1)
f,d,wk,rn=L[0]; [shutil.copy(f[:-5]+e,p.d+'/st/x'+e) for e in ('.json','.sav')]; half=(wk+rn)/2
print('tap on/off that runs:'); 
for a in (1,2,3,5,8): print('  on',a,'off',[b for b in (1,2,3,4,6,9,12,16,20) if far(d,go([(d,a),('',b),(d,1)]))>half],flush=True)
print('after 30 frames of walking, off',[b for b in (1,2,3,4,6,9,12) if far(d,go([(d,30),('',b),(d,1)]))>half],'then held; off on off on',[(b,c) for b in (1,2,3) for c in (1,2,3) if far(d,go([(d,30),('',b),(d,c),('',b),(d,1)]))>half])
runs=lambda d,i=0:(lambda v:v>0 if AX[d][1]>0 else v<0)(p.sw(0x9b2 if AX[d][0]==0 else 0x9b4))
for name,pre in (('walking 30',[(d,30)]),('walking 9',[(d,9)]),('walking 100',[(d,100)]),('running 40',[(d,1),('',1),(d,40)])):
    ok=[]
    for z in range(0,26):
        for a,b in ((1,1),(2,2),(3,3)):
            go(pre+([('',z)] if z else [])+[(d,a),('',b),(d,1)],14)
            if runs(d): ok.append((z,a,b))
    print(name,'then still z, on, off:',ok[:14],'...',ok[-3:],flush=True)
o=dict(right='down',left='down',up='left',down='left')[d]
for name,pre in (('walking, turn to '+o,[(d,30)]),('running, turn to '+o,[(d,1),('',1),(d,30)])):
    ok=[]
    for z in range(0,26):
        for a,b in ((1,1),(2,2),(3,3)):
            go(pre+([('',z)] if z else [])+[(o,a),('',b),(o,1)],14)
            if runs(o): ok.append((z,a,b))
    print(name,':',ok[:14],'...',ok[-3:],flush=True)
def snap(seq,n): go(seq,n); return np.array(p.ram[:0x2000]).copy()
R=[snap([(d,3),('',4),(d,1)],n) for n in (10,16,23,31)]; W=[snap([(d,8)],n) for n in (10,16,23,31)]; S=[snap([('',8)],n) for n in (0,9)]
c=[a for a in range(0x40,0x2000) if len({int(x[a]) for x in R})==1 and int(R[0][a]) not in {int(x[a]) for x in W+S} and len({int(x[a]) for x in W})==1]; print('only while running:',[('%04x'%a,'%02x'%R[0][a],'walking %02x'%W[0][a],'standing %02x'%S[0][a]) for a in c][:24])
o=dict(right='down',left='down',up='left',down='left')[d]
def turn(seq): go(seq,2); return [('%04x'%a,int(p.ram[a])) for a in c[:4]]
print('turn while running to',o,turn([(d,3),('',4),(d,20),(o,12)]),'| diagonal',turn([(d,3),('',4),(d,20),(d+' '+o,12)]),'| dash attack b/a',turn([(d,3),('',4),(d,20),(d+' b',3),(d,12)]),turn([(d,3),('',4),(d,20),(d+' a',3),(d,12)]))
p.quit()
