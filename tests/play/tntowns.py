"""Terranigma: the towns as they look once they have grown, walked through on our version and in the emulator: every house, a word with everybody, texts compared,
pictures of every map. The marks of the growth are set by hand (they come from the town's events); which version of a town one enters is decided by the game.
usage: T=900 run.sh tntowns.py port|emu|compare [town ...]"""
import sys,shutil,json,os,re
ARG=sys.argv[1:]; sys.argv=['tnplay.py']
import tnplay as G0
from play import *
from tn import *
KIND=ARG[0]; OUT=f'{H}/play/run/tn_towns'; os.makedirs(OUT,exist_ok=True); F=OUT+'/%s.json'; clean=lambda t:re.sub(r'[^A-Za-z0-9]','',t)
TOWNS=dict(loire2=(0xd3,[0x78]),loire3=(0xf0,[0x78,0x79,0x407]),freedom2=(0x356,[0x404]),freedom3=(0x36f,[0x404,0x405]),nirlake_burned=(0x3ba,[0xeb]),nirlake3=(0x435,[0xeb,0xec]),litz2=(0x399,[0x415]),suncoast2=(0x3fa,[0x416]))
if KIND=='compare':
    A,B=(json.load(open(F%k)) for k in ('port','emu')); bad=0
    for t in TOWNS:
        a,b=A.get(t,{}),B.get(t,{}); ma,mb=set(a),set(b); print('==',t,len(ma),'maps on ours,',len(mb),'in the emulator, only ours',sorted(ma-mb),'only emulator',sorted(mb-ma))
        for m in sorted(ma&mb):
            x,y=set(map(clean,a[m])),set(map(clean,b[m])); d=x^y; print('   ',m,len(x&y),'texts alike',('| only ours %s | only emulator %s'%(sorted(x-y)[:3],sorted(y-x)[:3]))[:300] if d else ''); bad+=len(d)
    print('texts on one side only:',bad); sys.exit()
SRC=f'{H}/play/run/'+('t_full_emu' if KIND=='emu' else 't_full_port')+'/st/'; DOORS=json.load(open(H+'/runs/tn_doors.json'))
p=(Emu if KIND=='emu' else Play)('tn','tntowns_'+KIND,**({} if KIND=='emu' else {'god':True})); s=G0.s=TN(p); G0.p=p; os.makedirs(p.d+'/st',exist_ok=True); p.run('',60)
START=next(n for n in ('leg_goblet','leg_pond','leg_japan','leg_hole') if os.path.exists(SRC+n+'.json')); print('from',START)
for f in os.listdir(SRC):
    if f.rsplit('.',1)[0]==START: shutil.copy(SRC+f,p.d+'/st/x.'+f.rsplit('.',1)[1])
le=lambda v:bytes((v&255,v>>8&255)); T={}; BOOK=json.load(open(F%KIND)) if os.path.exists(F%KIND) else {}; _page=TN.page
def page(s,*a,**k):
    m='%x'%s.map; r=_page(s,*a,**k)
    if isinstance(r,str) and r.strip(): T.setdefault(m,[]); r in T[m] or T[m].append(r)
    return r
TN.page=page
for t,(m,flags) in TOWNS.items():
    if ARG[1:] and t not in ARG[1:]: continue
    T.clear(); p.load('x'); p.run('',10)
    for n in flags: a=0x6c0+(n>>3); p.poke(a,bytes((int(p.ram[a])|1<<(n&7),)))
    X,Y,ls=DOORS[str(m)][0][:3]
    p.poke(0x65d,b'\x1c\x00'); p.run('',2); p.poke(0x484,b'\0\0'); p.run('',2); p.poke(0x490,bytes(((ls>>4) or (ls&15),0))+le(X)+le(Y)); p.run('',2); p.poke(0x47c,le(m)); p.run('',300); s.bad={}; s.wall={}; s.pushed.clear()
    seen=set(); print('==',t,'%x'%s.map,s.pos,flush=True)
    def look():
        n=s.map
        if n not in seen and KIND=='port': seen.add(n); p.png(f'{OUT}/{t}_{n:03x}.png',scale=1)
        return False
    try: s.story(); look(); s.explore(skip={0,1,2,3,4,5,6,7,8,9},T=float(os.environ.get('EACH','100')),until=look)
    except Exception as e: print('   stopped',repr(e)[:120],'%x'%s.map,s.pos)
    BOOK[t]={k:list(v) for k,v in T.items()}; json.dump(BOOK,open(F%KIND,'w')); print('  ',{k:len(v) for k,v in T.items()},flush=True)
p.quit()
