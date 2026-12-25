import sys,os
sys.path.insert(0,'/tmp/quintet-work/an/rc')
from tour2 import *
from retro import Retro
from port import CORE,ROM
import start,time
from multiprocessing.pool import ThreadPool
def job(a):
    name,inp,lo,hi,st=a; ev=[(f,'press',b,n) for f,b,n in inp if f+n<hi]; T=list(range(lo,hi,st)); ev=sorted(ev+[(t,'dump',f'k{t}') for t in T],key=lambda x:x[0]); o=[];c=0; keep={}
    # dumps that fall inside a press are moved to its end
    for e in ev:
        t=max(e[0],c); o.append(f'wait {t-c}'); c=t
        if e[1]=='press': o.append(f'press {e[2]} {e[3]}'); c+=e[3]+1
        else: o.append(f'dump {e[2]}'); keep[e[2]]=t
    rc,out,tt,d=run('sb','intro_'+name,'turbo on\n'+'\n'.join(o)+'\nquit\n',timeout=170); return name,inp,lo,hi,keep,rc,d
J=[('logo',[],300,1250,10),('story',start.new_game_inputs(),2300,5300,30)]
for name,inp,lo,hi,keep,rc,d in ThreadPool(2).map(job,J):
    e=Retro(CORE,ROM,H+'/runs/s9x_i'+name); h=start.held_at(inp); W={}; 
    for f in range(hi+45):
        e.held=h.get(f,set()); e.run()
        if f>=lo-45: W[f]=np.frombuffer(e.wram(),np.uint8).copy()
    R=[]
    for t,q in keep.items():
        if not os.path.exists(f'{d}/dump/{t}.wram.bin'): continue
        w=wr(d,t); b=min((int((W[f]!=w).sum()),abs(f-q),f-q) for f in range(q-40,q+41) if f in W); R.append((q,b[2],b[0]))
    print(name,'exit',rc,'samples',len(R)); print(' '.join(f'{q}:{o}({m})' for q,o,m in R))
