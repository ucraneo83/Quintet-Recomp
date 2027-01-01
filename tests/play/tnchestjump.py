"""Terranigma: every chest of the game's own list (132), opened on our version and in the emulator: the player is put beside it by the game's own change of maps,
turns to it, presses A. Compared: mark set, what the text says, gems, bag. usage: T=900 run.sh tnchestjump.py port|emu|compare [number ...]"""
import sys,shutil,json,os
ARG=sys.argv[1:]; sys.argv=['tnplay.py']
import tnplay as G0
from play import *
from tn import *
import tnchests as TC
KIND=ARG[0]; ONLY=set(map(int,ARG[1:])); OUT=f'{H}/play/run/tn_chests'; os.makedirs(OUT,exist_ok=True); F=OUT+'/jump_%s.json'
if KIND=='compare':
    A,B=(json.load(open(F%k)) for k in ('port','emu')); bad=0
    for c in TC.K:
        k='%x %d,%d'%c[:3]; a,b=A.get(k),B.get(k); good=a==b and a and a[0]; bad+=not good; print('ok   ' if good else 'LOOK ',k,'number',c[4],a if a==b else (a,b))
    print('to look at:',bad,'of',len(TC.K)); sys.exit(bad>0)
DOORS=json.load(open(H+'/runs/tn_doors.json')); SRC=f'{H}/play/run/'+('t_full_emu' if KIND=='emu' else 't_full_port')+'/st/'
p=(Emu if KIND=='emu' else Play)('tn','tnchestjump_'+KIND,**({} if KIND=='emu' else {'god':True})); s=G0.s=TN(p); G0.p=p; os.makedirs(p.d+'/st',exist_ok=True); p.run('',60)
START=next(n for n in ('leg_hole','leg_elder','leg_tower5') if os.path.exists(SRC+n+'.json'))
for f in os.listdir(SRC):
    if f.rsplit('.',1)[0]==START: shutil.copy(SRC+f,p.d+'/st/x.'+f.rsplit('.',1)[1])
NUDGE=eval(os.environ.get('NUDGE','None'))
done=json.load(open(F%KIND)) if os.path.exists(F%KIND) else {}
bit=lambda n:bool(p.ram[0x760+(n>>3)]>>(n&7)&1); le=lambda v:bytes((v&255,v>>8&255)); gems=lambda:bytes(p.ram[0x694:0x698]).hex()
def jump(m,X,Y):
    p.load('x'); p.run('',10); ls=DOORS.get(str(m),[[0,0,1,0]])[0][2]
    p.poke(0x65d,b'\x1c\x00'); p.run('',2); p.poke(0x484,b'\0\0'); p.run('',2); p.poke(0x490,bytes(((ls>>4) or (ls&15),0))+le(X)+le(Y)); p.run('',2); p.poke(0x47c,le(m)); p.run('',200+int(os.environ.get('LATE',0)))
for m,x,y,k,n in TC.K:
    key='%x %d,%d'%(m,x,y)
    if ONLY and n not in ONLY or not ONLY and key in done: continue
    r=[False,'','']
    for (a,b),d in (((x,y+1),'up'),((x-1,y),'right'),((x+1,y),'left'),((x,y-1),'down'),((x,y+2),'up')):
        try:
            jump(m,a*16+8,b*16+16); s.bad={}; s.pushed.clear()
            if s.map!=m: r=[False,'map %x'%s.map,'']; continue
            s.story(lim=900) if s.boxed() else 0; p.run(d,8); p.run('',5)
            if s.pos!=(a,b) and s.path((a,b)) is not None: s.go((a,b)); p.run(d,6); p.run('',4)
            if NUDGE: p.poke(0x1000,le(x*16+8+NUDGE[0])+le(y*16+NUDGE[1])); p.run('up',6); p.run('',4)          # exactly below it
            p.run('a',5); w=''
            for _ in range(40):
                p.run('',6)
                if s.boxed(): p.run('',60); w=s.words(); break
            if s.boxed(): s.story(lim=1500)
            p.run('',30); r=[bit(n),w if isinstance(w,str) else str(w),gems()]
        except Exception as e: r=[bit(n),repr(e)[:60],'']
        if r[0]: break
    if not r[0]: p.png(OUT+'/%s_%x_%d.png'%(KIND,m,n),scale=1)
    done[key]=r; json.dump(done,open(F%KIND,'w')); print('ok   ' if r[0] else 'LOOK ',key,'number',n,r,s.pos,flush=True)
print(sum(v[0] for v in done.values()),'of',len(TC.K),'opened'); p.quit()
