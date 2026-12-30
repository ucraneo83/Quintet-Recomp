"""The app is put aside and the system ends it: the next start must go on from there (written for Android, tried on Linux with QM_SUSPEND=1).
usage: run.sh aside.py sb|iog|tn ...
 killed : background, then killed without a word -> the next start stands at the same place with the same memory, and plays on
 closed : background, then closed for good (SDL reports "terminating" and once more "foreground") -> goes on from there too
 back   : background, then foreground -> no resume point is left, and the next start begins at the title"""
import sys,os,signal,shutil
from play import *
os.environ['QM_SUSPEND']='1'; TERM,BG,FG=0x101,0x103,0x106
S={'sb':('full_port/st/leg_castle1',0x1c6a,1,0x1b8a),'iog':('g_full_port/st/leg_ruins1',0x644,2,0xaca),'tn':('t_full_port/st/leg_foes1',0x47e,2,0x657)}; bad=0
def kill(p): p.p.send_signal(signal.SIGKILL); p.p.wait()
for g in sys.argv[1:]:
    src,place,w,most=S[g]
    for what in ('killed','closed','back'):
        p=Play(g,'aside_'+g); os.makedirs(p.d+'/st',exist_ok=True); f=p.d+'/app/saves/suspend.sav'
        if os.path.exists(f): os.remove(f)
        for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{src}{x}',p.d+'/st/x'+x)
        p.run('',300); p.load('x'); p.run('left',40); p.run('',5); at=lambda q:(q.w(place) if w==2 else q.b(place),q.w(most)); a=at(p); p.event(BG); p.run('',1); there=os.path.exists(f); ram=bytes(p.ram[:0x2000])
        if what=='back': p.event(FG); p.run('',10); there=not os.path.exists(f)
        if what=='closed': p.event(TERM); p.event(FG); p.run('',1); there=os.path.exists(f)
        kill(p); q=Play(g,'aside_'+g,fresh=False); left=os.path.exists(f); q.run('',70); b=at(q)          # (three pictures; the script player draws every 16th)
        q.run('right',90); q.run('',60); c=at(q); same=b==a; gone=not os.path.exists(f); q.png(q.d+f'/{what}.png'); q.quit()
        ok=there and gone and (same and c[1]==a[1] if what!='back' else not same); bad+=not ok
        print(g,what,'| resume point',('written' if there else 'MISSING') if what!='back' else ('thrown away' if there else 'STILL THERE'),'| before',a,'next start',b,'after playing on',c,'->','ok' if ok else 'WRONG',flush=True)
sys.exit(bad)
