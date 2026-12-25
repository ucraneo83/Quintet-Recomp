from tour2 import *
from multiprocessing.pool import ThreadPool
import start
g=sys.argv[1]
if g=='tn': ev0,b=intro('tn'); P={p[0]:p for p in places('tn')}; A,B=0x14,0x4e; W=lambda t,s:warp('tn',t,P[s]); C=lambda m:cur('tn',m)
else:
    ev0=[(f,'press',x,n) for f,x,n in start.new_game_inputs() if f<3000]; b=3100; A,B=0x15,0x07; S={0x15:(4,1),0x07:(3,1)}; C=lambda m:int(m[0x1c6a])
    W=lambda t,s:[(t+3,'poke',0x37c,'8000800000'),(t+6,'poke',0x318,'%02x%02x'%(S[s][1],S[s][0]))]
def go(dl):
    ev=list(ev0)+[(b,'savestate','1')]+W(b+8,A); t=b+20+dl; ev+=[(t,'loadstate','1'),(t+60,'dump','p'),(t+123,'dump','q')]+W(t+130,B)+[(t+500,'dump','r')]
    rc,o,tt,d=run(g,f'fz_{g}_{dl}','turbo on\n'+script(ev).replace('savestate 1','savestate 1\nwait 1')+'quit\n',nomods=g=='tn',timeout=100); r=C(wr(d,'r')); return f'load {dl:3d} frames into the change -> later warp reaches {r:x} '+('OK' if r==B else '** FROZEN or blocked **')
for x in ThreadPool(3).map(go,[3,20,40,60,75,90,105,120,140,170,220]): print(g,x,flush=True)
