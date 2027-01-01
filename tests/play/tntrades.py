"""Terranigma: the talks and trades by which the towns grow. Goes to the people whose scripts set the missing marks (by the game's change of maps), speaks to everybody there and lets the game set them;
again until nothing new comes; then onto the place in each town where it grows.   tntrades.py port|emu [rounds] | compare        (rules: see tnflags.py; who stands where: run/tn_who.json of tnwho.py)"""
import sys,os,json,shutil
ARG=sys.argv[1:]; sys.argv=['tnplay.py']
import tnplay as G0
from play import *
from tn import *
KIND=ARG[0]; F=f'{H}/play/run/tn_trades_%s.json'
if KIND=='compare':
    A,B=(json.load(open(F%k)) for k in ('port','emu'))
    for k in sorted(set(A)|set(B)): print('same' if A.get(k)==B.get(k) else 'DIFFERENT',k,'' if A.get(k)==B.get(k) else (str(A.get(k))[:160],str(B.get(k))[:160]))
    sys.exit()
SET={0x9b:0xcb9ee8,0xb6:0xcbc1e6,0xd9:0xcbbadb,0xdc:0xcaca22,0xe3:0xcaf3f0,0xea:0xccd840,0x207:0xcbbd5d,0x209:0xcbacec,0x20b:0xcb824d,0x20d:0xccf125,0x20e:0xcbe335,0x20f:0xcba1eb,0x210:0xc9e3ca,0x211:0xcaca4c,0x212:0xcafbca,
     0x213:0xcba249,0x214:0xcbaf77,0x215:0xcaf647,0x216:0xcae04f,0x217:0xcbe348,0x218:0xcccbde,0x22a:0xcbaac4,0x250:0xd4f8a0,0x251:0xd4f8bc,0x252:0xd4f8d8,0x2a5:0xcb87c5}
STEP={'Freedom 2':(0x404,0x350,(0x9b,0x209,0x9c)),'Litz 2':(0x415,0x391,(0x20e,0xb6,0x9d)),'Loire 3':(0x79,0xda,(0x20f,0xd9,0xdc,0xe3,0x2a5)),'Freedom 3':(0x405,0x361,(0x20f,0x22a,0xb5)),'Nirlake 2':(0xeb,0x3b6,(0xea,0x207,0xb9)),
      'Nirlake 3':(0xec,0x3b6,(0x20f,*range(0x210,0x219))),'Suncoast 1':(0x40f,0x3f4,(0x20d,)),'Suncoast 2':(0x416,0x3f4,(0x20f,0x20d,0x20b,0x250,0x251,0x252))}
WHO=json.load(open(f'{H}/play/run/tn_who.json')); DOORS=json.load(open(H+'/runs/tn_doors.json')); le=lambda v:bytes((v&255,v>>8&255))
SRC=f'{H}/play/run/'+('t_full_emu' if KIND=='emu' else 't_full_port')+'/st/'; p=(Emu if KIND=='emu' else Play)('tn','tntrades_'+KIND,**({} if KIND=='emu' else {'god':True})); s=G0.s=TN(p); G0.p=p; os.makedirs(p.d+'/st',exist_ok=True); p.run('',60)
START=next(n for n in ('leg_goblet','leg_pond','leg_japan','leg_hole') if os.path.exists(SRC+n+'.json'))
for e in os.listdir(SRC):
    if e.rsplit('.',1)[0]==START: shutil.copy(SRC+e,p.d+'/st/x.'+e.rsplit('.',1)[1])
p.load('x'); p.run('',10); on=lambda n:int(p.ram[0x6c0+(n>>3)])>>(n&7)&1; LOG={}
def enter(m,to=None):
    X,Y,ls=DOORS[str(m)][0][:3] if to is None else (*to,DOORS[str(m)][0][2])
    p.poke(0x65d,b'\x1c\x00'); p.run('',2); p.poke(0x484,b'\0\0'); p.run('',2); p.poke(0x490,bytes(((ls>>4) or (ls&15),0))+le(X)+le(Y)); p.run('',2); p.poke(0x47c,le(m)); p.run('',200); s.bad={}; s.wall={}; s.pushed.clear(); s.story(); return s.map==m
def near(n):          # the maps with a figure whose script lies around the setter, the closest first
    a=SET[n]; c=[]
    for m,v in WHO.items():
        d=[abs(a-q) for q in (int(o[2],16)&0x3fffff|0xc00000 for o in v) if q>>16==a>>16]
        if d and min(d)<0x480: c.append((min(d),int(m,16)))
    return [m for _,m in sorted(c)[:3]]
LATE={m for k,(f,m,q) in STEP.items() for m in ()}
for r in range(int(ARG[1]) if len(ARG)>1 else 3):
    new=0; want=[n for n in SET if not on(n)]; maps=[]
    for n in want: maps+=[m for m in near(n) if m not in maps]
    print('== round',r+1,'missing',' '.join('%x'%n for n in want),'|',len(maps),'places',flush=True)
    for m in maps:
        was={n for n in range(0x800) if on(n)}
        try:
            if not enter(m): print('   %x: led to %x'%(m,s.map)); continue
            k=0
            for _ in range(4):          # many have more to say the second and third time; until a visit brings nothing that lasts (marks below 20 belong to the room)
                b={n for n in range(0x20,0x800) if on(n)}; k+=s.chat(); s.story()
                if {n for n in range(0x20,0x800) if on(n)}==b or s.map!=m: break
        except Exception as e: print('   %x stopped'%m,repr(e)[:90]); k=-1
        got={n for n in range(0x800) if on(n)}-was; hit=sorted(got&set(SET)); new+=len([n for n in got if n>=0x20])
        if got: print('   %x: %d talks, marks %s%s'%(m,k,' '.join('%x'%n for n in sorted(got)),' <- WANTED '+' '.join('%x'%n for n in hit) if hit else ''),flush=True); LOG.setdefault('%x'%m,[]).append(sorted(got))
    for t,(f,m,q) in STEP.items():
        if not on(f) and all(on(n) for n in q): print('   ready to grow:',t,flush=True); LOG.setdefault('ready',[]).append(t)
    p.save('round%d'%(r+1)); json.dump(LOG,open(F%KIND,'w'))
    if not new: break
print('still missing:',' '.join('%x'%n for n in SET if not on(n)) or 'nothing'); p.quit()
