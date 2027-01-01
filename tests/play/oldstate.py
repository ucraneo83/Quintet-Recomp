"""An older save state must never cost a newer save made in the game (saves/save.srm).
usage: T=200 run.sh oldstate.py sb|iog|tn ... [old]          (old: only what programs before rc36's test hook can do)
 quit    : a state from before is loaded, the program is closed -> the file is as it was
 aside   : the same, but the app goes to the background, as on a phone -> as it was; the system ends it, the next start goes on from there and is closed -> still
 saved   : after the state the game itself saves -> that goes to the file
 pending : the game saves, and a state is loaded less than half a second later -> the save still gets to the file"""
import sys,os,signal,shutil,glob
from play import *
os.environ['QM_SUSPEND']='1'; BG=0x103; bad=0; old='old' in sys.argv; ST={'sb':'full_port/st/leg_lab1','iog':'g_full_port/st/leg_dao','tn':'t_full_port/st/leg_train26'}
def real(g):
    for f in sorted(glob.glob(H+'/play/run/'+dict(sb='ends_sb_2',iog='*iog*',tn='t_sram_tn')[g]+'/app/saves/save.srm*')):
        d=open(f,'rb').read()
        if len(d)==8192 and sum(b not in(0,255) for b in d)>30 and d[:4]!=b'\0\1\2\3': return d
for g in [a for a in sys.argv[1:] if a!='old']:
    N=bytearray(real(g)); N[0x1f0]^=0x5a; N=bytes(N)
    def start(name,**k):
        p=Play(g,'oldstate_'+g,srm=N,**k); os.makedirs(p.d+'/st',exist_ok=True)
        for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{ST[g]}{x}',p.d+'/st/x'+x)
        p.run('',300); return p
    disk=lambda p:open(p.d+'/app/saves/save.srm','rb').read()
    def say(what,ok,x=''):
        global bad
        bad+=not ok; print(g,what,'->','ok' if ok else 'WRONG: the newer save is gone',x,flush=True)
    p=start('quit'); p.load('x'); p.run('right',60); differ=bytes(p.sram[:8192])!=N; p.quit(); say('quit',differ and disk(p)==N,'' if differ else '(the state has the same memory: the test shows nothing)')
    p=start('aside'); p.load('x'); p.run('right',60); p.event(BG); p.run('',1); a=disk(p)==N; p.p.send_signal(signal.SIGKILL); p.p.wait(); q=Play(g,'oldstate_'+g,fresh=False); q.run('',90); went=bytes(q.sram[:8192])!=N; q.quit(); say('aside',a and went and disk(q)==N,f'(in the background {"as it was" if a else "overwritten"}, next start went on from there: {went})')
    if old: continue
    p=start('saved'); p.load('x'); p.run('',20); p.poke(0x700000+0x200,b'SAVED BY GAME'); p.run('',60); d=disk(p); want=bytes(p.sram[:8192]); p.quit(); say('saved',d==want and b'SAVED BY GAME' in d and disk(p)==want)
    p=start('pending'); p.poke(0x700000+0x200,b'SAVED BY GAME'); p.run('',5); p.load('x'); p.run('',60); p.quit(); d=disk(p); say('pending',d==N[:0x200]+b'SAVED BY GAME'+N[0x20d:])
sys.exit(bad)
