# the five special scenes left out of the map tour (0,9 .. 0,13) and the shrine after the end (0,7): port against original for 70 s
from start import *
import port as pp
from boss_lib import le
from concurrent.futures import ThreadPoolExecutor
pp.EXE=H+'/old/sb_rc7'; CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/norm_new.sav','rb').read(); END=4200; STEP=150
def one(s):
    o=['turbo on','wait 16','loadstate 1','wait 10',f'poke 318 {s:02x}00']; o+=sum([[f'wait {STEP}',f'dump p{t:05d}'] for t in range(STEP,END+1,STEP)],[])+['quit']
    rc,out,t,d=pp.port(f'spec{s}','\n'.join(o)+'\n',files={'saves/save1.sav':SAV,'config.ini':CFG},timeout=110)
    e=Retro(CORE,ROM,H+'/runs/s9x_'+str(s)) if os.makedirs(H+f'/runs/s9x_{s}',exist_ok=True) is None else 0; e.run(3); e.load_state(H+'/runs/play.st'); e.run(10); e.poke(0x318,[s,0]); best={}; F=0; row=[]
    P={t:(np.fromfile(f'{d}/dump/p{t:05d}.wram.bin',np.uint8),pfb(d,f'p{t:05d}')[:224]) for t in range(STEP,END+1,STEP) if os.path.exists(f'{d}/dump/p{t:05d}.wram.bin')}
    for F in range(1,END+14):
        e.held=set(); e.run()
        for t in P:
            if abs(F-t)<=12:
                im=rfb(e)[:224]; v=float((np.abs((P[t][1]&0xf8).astype(int)-(im&0xf8)).max(2)>8).mean()*100); 
                if v<best.get(t,(1e9,))[0]: m=e.wram(); best[t]=(v,F-t,(int(P[t][0][0x314]),int(P[t][0][0x316])),(m[0x314],m[0x316]),im.copy())
    T=sorted(best); print(f'scene 0,{s}: exit {rc} {t:.0f}s, pictures',len(T),'different by more than 1 %:',[(t,round(best[t][0],1),best[t][1]) for t in T if best[t][0]>1][:12],'maps port/original at the end',best[T[-1]][2:4] if T else None,flush=True)
    return [np.concatenate([P[t][1],best[t][4]])[::2,::2] for t in T[::4]]
r=one(int(sys.argv[1])); np.savez(H+f'/runs/spec_{sys.argv[1]}.npz',*r)
