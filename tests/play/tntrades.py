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
    return [m for _,m in sorted(c)[:int(os.environ.get('NEAR','3'))]]          # NEAR=20: also the same people in the other versions of a town
# A town grows while one is AWAY from it: conditions met, not in its inn (the map in STEP), not beside it on the world map. So: out of two towns in turn.
MAIN={'Freedom':(0x350,0x34b),'Nirlake':(0x3b6,0x3ae)}
def away():
    for t,(inn,town) in MAIN.items():
        if not enter(inn): continue
        s.leave(to=town); s.story()
        if s.map==town: s.bad.clear(); s.leave(to=2); p.run('',30)
        if s.map==town:          # the last steps over the edge
            X,Y=s.pos; e=min((x for x in exits(town) if x[4]==2),key=lambda q:max(q[0]-X,X-q[0]-q[2],0)+max(q[1]-Y,Y-q[1]-q[3],0))
            p.run('left' if X>=e[0]+e[2] else 'right' if X<e[0] else 'down' if Y<e[1] else 'up',60); p.run('',20)
        s.loaded(); [(p.run('',60),s.story()) for _ in range(3)]
PAGES=[]; BOOK={}; _pg=TN.page
def _page(s,*a,**k):
    r=_pg(s,*a,**k)
    if isinstance(r,str) and r.strip() and r not in PAGES: PAGES.append(r)
    return r
TN.page=_page
def machine():          # Eddy's machine: up without a break
    if on(0x9b) or not enter(0x34c): return
    s.chat(); s.story()
    for _ in range(6):
        m=[o for o in s.objects() if 0x0ba8ca<=(o['pc']&0x3fffff)<0x0ba9a0]
        for _ in range(12):
            if not m or abs(m[0]['x']-s.px[0])<2: break
            p.run('right' if m[0]['x']>s.px[0] else 'left',1); p.run('',1)
        for _ in range(10):
            p.run('up',30)
            if s.boxed(): break
        if s.boxed(): s.story()
        if on(0x9b): break
    s.story()
def switch():          # Eddy's experiment: stand at the switch, press when he calls
    if on(0x20f) or not enter(0x357): return
    s.chat(); s.story()
    for _ in range(20):
        L=s.path((17,22))
        if s.pos==(17,22) or not L: break
        s.step(L[0])
    for _ in range(12):
        p.run('up',3); p.run('',20)
        if s.boxed(): s.story()
        p.run('a',4); p.run('',16)
        if on(0x20f): break
    s.story()
# The errands: who hands out what, then who wants it (read from the scripts, release/continuity/TN-TOWNS.md). A talk that only brings a thing sets no mark, so each place gets three.
ERRANDS=[('wine',0xe2,''),('barman',0x366,'ine'),('tin sheet, a chest',0x3b9,''),('sardines',0x397,'Tin'),('dish',0x3f6,''),('gourmet',0x354,'Meat'),('letters',0x3ba,'')]
ERRANDS+=[('letter',m,'etter') for m in (0xf3,0xec,0x343,0x357,0x371,0x34d,0x359,0x372,0xd6,0xf5,0xe2,0x397,0x3b9)]+[('meeting',0x3f8,''),('fashion',0x355,''),('potter',0x398,''),('tourists',0x344,''),('painter',0xcc,'')]
GOAL={0x366:(0xd9,),0x397:(0xb7,),0x354:(0x20b,),0x3ba:(0xdd,),0xe2:(0x259,),0x3f6:(0x20a,)}          # nothing left to do there
def hold(x):          # what is to be given has to be in the hand (item menu) when one speaks
    try: return s.box('Item',x)
    except Exception as e: return repr(e)[:60]
def sip():          # the wine seller pours a glass: drink it standing before it; only the second one counts
    for _ in range(4):
        if on(0x259): break
        enter(0xcf)          # out of the shop: the next mix waits for that
        if not enter(0xe2): break
        s.chat(); s.story(); p.run('',60)
        g=next((o for o in s.objects() if 0x0ae529<=(o['pc']&0x3fffff)<0x0ae5f0),None)
        if g is None: continue
        if s.path((g['t'][0],g['t'][1]+1)) is not None: s.go((g['t'][0],g['t'][1]+1))
        for _ in range(30):
            d=g['x']-s.px[0]-8
            if abs(d)<2: break
            p.run('right' if d>0 else 'left',1); p.run('',1)
        p.run('up',2); p.run('',1); p.run('a',4); p.run('',200); s.story(); p.run('',200); s.story()
def errands():
    p.poke(0x694,bytes((0x99,0x99,0x01)))          # gems (decimal): wine, inn and shops cost some; the recorded playthrough ends nearly broke
    for what,m,thing in ERRANDS:
        if what!='letter' and m in GOAL and all(on(n) for n in GOAL[m]): continue
        was={n for n in range(0x20,0x800) if on(n)}; PAGES.clear()
        try:
            if what=='wine': sip()
            if not enter(m): print('   %x %s: led to %x'%(m,what,s.map)); continue
            if 'chest' in what and not int(p.ram[0x760+(12>>3)])>>(12&7)&1:
                s.go((22,89)); p.run('up',8); p.run('',5); p.run('a',5); p.run('',60); s.story()
            held=True
            for k in range(3):
                if thing and k<2: held=hold(thing)
                s.chat(); s.story()
        except Exception as e: print('   %x %s stopped'%(m,what),repr(e)[:90])
        p.save('errand')          # a run that has to stop goes on from here
        if thing: what+=' with '+thing+(' (not in the bag: %s)'%held if held is not True else '')
        got=sorted({n for n in range(0x20,0x800) if on(n)}-was); hit=[n for n in got if n in SET]; BOOK['%x'%m]=list(PAGES)
        print('   %x %s: %s%s | %s'%(m,what,' '.join('%x'%n for n in got) or '-',' <- WANTED '+' '.join('%x'%n for n in hit) if hit else '',' '.join(x.replace('\n',' ').replace(' / ',' ') for x in PAGES if 'btained' in x or 'eceived' in x or 'ave ' in x)[:160]),flush=True)
if os.environ.get('FROM'):          # go on from a kept state (path without ending)
    for e in ('json','sav'): shutil.copy(os.environ['FROM']+'.'+e,p.d+'/st/x.'+e)
    p.load('x'); p.run('',10)
for r in range(int(ARG[1]) if len(ARG)>1 else 3):
    new=0; want=[n for n in SET if not on(n)]; maps=[]
    for n in want: maps+=[m for m in near(n) if m not in maps]
    print('== round',r+1,'missing',' '.join('%x'%n for n in want),'|',len(maps),'places',flush=True)
    for m in ([] if os.environ.get('ERRANDS') else maps):          # ERRANDS=1: only the errands
        was={n for n in range(0x800) if on(n)}
        try:
            if not enter(m): print('   %x: led to %x'%(m,s.map)); continue
            k=0; PAGES.clear()
            for _ in range(4):          # many have more to say the second and third time; until a visit brings nothing that lasts (marks below 20 belong to the room)
                b={n for n in range(0x20,0x800) if on(n)}; k+=s.chat(); s.story()
                if {n for n in range(0x20,0x800) if on(n)}==b or s.map!=m: break
        except Exception as e: print('   %x stopped'%m,repr(e)[:90]); k=-1
        if PAGES: BOOK['%x'%m]=list(PAGES)
        got={n for n in range(0x800) if on(n)}-was; hit=sorted(got&set(SET)); new+=len([n for n in got if n>=0x20])
        if got: print('   %x: %d talks, marks %s%s'%(m,k,' '.join('%x'%n for n in sorted(got)),' <- WANTED '+' '.join('%x'%n for n in hit) if hit else ''),flush=True); LOG.setdefault('%x'%m,[]).append(sorted(got))
    was={f for f,*_ in STEP.values() if on(f)}; errands(); machine(); switch(); away(); new+=sum(1 for f,*_ in STEP.values() if on(f) and f not in was)
    print('   grown:',[t for t,(f,*_) in STEP.items() if on(f)],flush=True)
    for t,(f,m,q) in STEP.items():
        if not on(f) and all(on(n) for n in q): print('   ready to grow:',t,flush=True); LOG.setdefault('ready',[]).append(t)
    p.save('round%d'%(r+1)); json.dump(LOG,open(F%KIND,'w')); json.dump(BOOK,open(f'{H}/play/run/tn_trades_pages_{KIND}.json','w'))
    if not new: break
print('still missing:',' '.join('%x'%n for n in SET if not on(n)) or 'nothing'); p.quit()
