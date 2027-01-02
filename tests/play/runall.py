"""Illusion of Gaia: the RUN button in saved places all over the game, every direction: as far as after the double tap by hand? Places where nobody can run (text, a mine cart, the title) have to give the same as
the direction alone.   T=170 ./run.sh runall.py [every n-th place]"""
import sys,glob,shutil,os,time
from play import *
p=Play('iog','runall',god=False); os.makedirs(p.d+'/st',exist_ok=True); p.run('',30); w=lambda a:int(p.ram[a])|int(p.ram[a+1])<<8; pos=lambda:(w(0x9a2),w(0x9a4)); T0=time.time()
F=sorted(glob.glob(H+'/play/run/g_full_port/st/leg_*.json'),key=os.path.getmtime)[::int(sys.argv[1]) if len(sys.argv)>1 else 2]; AX=dict(right=(0,1),left=(0,-1),down=(1,1),up=(1,-1)); n=ran=odd=0; kinds={}
def go(*seq):
    p.load('x'); p.run('',4); a=pos(); m=w(0x644); r=0
    for b,k in seq:
        for _ in range(k): p.run(b,1); r|=p.sw(0x9b2)!=0 or p.sw(0x9b4)!=0
    return a,pos(),r,w(0x644)==m
for f in F:
    if time.time()-T0>145: print('stopped for time at',os.path.basename(f)); break
    for e in ('.json','.sav'): shutil.copy(f[:-5]+e,p.d+'/st/x'+e)
    try: p.load('x')
    except Exception: continue
    for d,(i,g) in AX.items():
        dist=lambda r:(r[1][i]-r[0][i])*g
        W=go((d,30)); B=go((d,2),('',2),(d,26)); Y=go(('y '+d,30)); n+=1; ran+=Y[2]; form=w(0xad4); kinds.setdefault(form,[0,0]); kinds[form][0]+=1; kinds[form][1]+=Y[2]
        bad=(B[2] and not Y[2]) or (Y[3] and B[3] and dist(Y)<min(dist(W),dist(B))-10) or (Y[2] and not B[2] and dist(Y)<dist(W))
        if bad: odd+=1; print('LOOK',os.path.basename(f)[4:-5],'map %02x'%w(0x644),d,'walk',dist(W),'by hand',dist(B),B[2],'Y',dist(Y),Y[2],flush=True)
print(n,'tries in',len(F),'places, ran',ran,'| by form (0 Will, 1 Freedan, 2 Shadow):',kinds,'| to look at',odd); p.quit(); sys.exit(odd>0)
