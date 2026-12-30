"""Single stages of a playthrough on our version with God mode on, each from the state kept before it, with pictures (class Eyes).
usage: run.sh godlegs.py sb|iog <stage> [<stage> ...]      GOD=0: without God mode, health refilled from outside
The states come from the finished runs (run/full_port, run/g_full_port) and stay as they are; everything new goes to run/god_<game>_<first stage>."""
import sys,os,shutil,time
g=sys.argv[1]; want=sys.argv[2:]; H=os.path.expanduser('~/quintet'); src={'sb':'full_port','iog':'g_full_port'}[g]; run=f'god_{g}_{want[0]}'+('' if os.environ.get('GOD','1')!='0' else '_off')
os.environ['RUN']=run; sys.argv=[g+'play.py','port','castle1']          # (sbplay.py starts its game while it is read)
t=open({'sb':'sbplay.py','iog':'iogplay.py'}[g]).read().split("if __name__=='__main__':")[0]
if g=='sb': t=t[:t.index("# a picture every ten seconds of play")]
os.makedirs(f'{H}/play/run/{run}/app/saves',exist_ok=True); exec(compile(t,g+'play','exec'))
if g=='iog': p=Play('iog',run,god=True); s=IOG(p); s.echo=True
eyes=Eyes(p,(lambda:s.mid) if g=='sb' else (lambda:s.scene)); names=[f.__name__ for f in LEGS]; os.makedirs(p.d+'/st',exist_ok=True); bad=[]
hp=(lambda:(p.b(0x1b88),p.b(0x1b8a))) if g=='sb' else (lambda:(s.hp,s.mhp))
for n in want:
    i=names.index(n); prev='leg_'+names[i-1]; e=None
    for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{src}/st/{prev}{x}',p.d+'/st/')
    for k in range(3):
        p.load(prev); p.run('',1+37*k); t0=time.time(); f0=p.f; eyes.at=None
        if g=='iog': s.bad={}; s.used={}; s.struck=set(); s.looted=set()
        try: LEGS[i](); e=None; break
        except Dead: raise
        except Exception as x: e=x; print('attempt',k+1,'of',n,repr(x)[:200],hp(),flush=True)
    p.save(('bad_' if e else 'leg_')+n); bad+=[n] if e else []
    print('STAGE',n,'FAILED '+repr(e)[:160] if e else 'ok',p.f-f0,'pictures played,',round(time.time()-t0),'s, health',hp(),'photos',eyes.n,flush=True)
p.quit(); print('failed:',bad or 'none')
