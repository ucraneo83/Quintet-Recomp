# Illusion of Gaia from New Game to the ending, in legs: iogplay.py emu|port [first leg]
# Each leg saves its state (leg_<name>), so a run can go on from any of them.
import sys
from iog import *
LEGS=[]
def door(tries=6,**k):
    """through an exit, waiting when somebody stands in the way"""
    for _ in range(tries):
        if s.leave(**k) is True: return True
        p.run('',240); s.text()
    return False
def leg(f): LEGS.append(f); return f
@leg
def cape():
    p.run('',1500)
    for _ in range(4):
        p.tap('start',6,120)
        if s.scene==0xfa: break
    p.run('',90)
    for _ in range(4): p.tap('a',5,60)
    p.run('',2000,stop=[(0x644,'==',8,2)]); s.settle(); s.story(); p.run('',400); s.story(); need(s.leave(k=1) is True,'school'); s.story(); p.run('',60)
    s.go((40,43)); s.go((40,42)); p.run('up',30); s.settle(); s.story(); need(s.scene==2,'cave')
    s.talk((9,9)); s.talk((6,9)); s.story()
    for t in ((9,9),(6,9),(8,8)): s.talk(t); s.story()
    s.tele((12,11),'right'); s.text(); s.story()
    for t in ((8,8),(6,9),(9,9)): s.talk(t); s.story()
    s.bump((8,12),'up'); s.talk((6,9)); s.story(); s.go((8,12))
    for _ in range(8):
        if s.step('down') is None: break
    s.settle(); s.story(); s.talk((32,14)); s.story(); need(s.leave(to=6) is True,'home'); s.story()
@leg
def home():
    s.go((3,24)); s.story(); s.stairs[6]={(3,8),(3,23)}; s.chat(rounds=8,until=lambda:s.flag(61)); need(s.flag(61),'Kara'); s.climb((3,23)); s.story(); s.chat(until=lambda:s.flag(6)); s.climb((3,8)); s.story(); s.chat(rounds=6,until=lambda:s.flag(62)); need(s.flag(62),'grandparents')
    for _ in range(3):
        if s.flag(29): break
        s.climb((3,23)); s.story()
    need(s.flag(29),'morning')
    if s.pos[1]<14: s.climb((3,8))
    s.chat(rounds=2); need(9 in s.items(),'melody')
    if s.pos[1]<14: s.climb((3,8))
    s.leave(to=1); s.story(); s.go((23,8)); s.talk(next(a['a'] for a in s.actors() if abs(a['t'][0]-24)<3 and 3<a['t'][1]<9 and a['pc']>>16==0x84)); s.story(); s.go((23,2)); s.outside('up'); need(s.travel('Edward'),'castle')
@leg
def castle():
    s.climb((54,36)); s.climb((57,20)); s.go((17,11)); s.talk((16,11)); s.story(); s.chat(rounds=3,until=lambda:s.flag(25)); s.story(); need(s.flag(25),"Kara's room"); s.climb((57,5)); s.climb((54,20)); s.talk((22,38)); s.story(); s.climb((22,36)); s.story()
    s.bump((30,22),'up'); p.run('',2000,stop=[(0x644,'==',0xb,2)]); s.settle(); s.story(); need(s.scene==0xb,'prison')
@leg
def prison():
    for _ in range(4):
        s.chat(); s.go((14,15)); p.run('',300); s.story()
        if s.flag(1): break
    p.run('',900); s.story(); s.go((14,9)); s.pull('left',300); s.text(); p.run('left',40); p.tap('a',4,30); s.text(); s.story(); p.run('',600); s.story(); s.chat(); need(2 in s.items(),'prison key')
    s.go((14,16)); s.use(2); need(s.flag(36),'cell door'); need(s.leave(to=0xc) is True,'aqueduct')
@leg
def aqueduct1():
    s.leave(to=0xd); s.story(); s.clear(); need(s.leave(to=0xe) is True,'lockway'); s.story(); s.clear(until=lambda:s.pos[1]<9 and not s.path((61,20)) and s.pos[0]>54); s.tele((61,9),'down',500); s.clear(); need(s.leave(to=0xf) is True,'hall'); s.story(); s.clear(); need(s.leave(to=0x11) is True,'doorway')
@leg
def aqueduct2():
    for _ in range(4):
        s.go((4,5)); s.equip(9); p.run('up',2); p.run('',5); p.tap('b',5,40); s.text(); s.story(); s.go((28,7)); p.run('up',2)
        for _ in range(900):          # strike when the three appears
            if s.boxed() or any(a['pc']==0x89be4b for a in s.actors()): break
            p.run('',1)
        p.run('',8); s.swing('up'); p.run('',90); ok='Wait' not in s.words(); s.text(); s.story()
        if ok: break
    need(s.leave(to=0x12) is True,'back part'); s.clear(); s.darkspace((10,75),1,record=True); need(s.form==1,'Freedan')
    s.go((40,85)); s.swing('right'); p.run('',40); s.swing('right'); p.run('',60); s.clear(); need(s.leave(to=0x13) is True,'way out')
@leg
def lilly():
    s.story(); s.chat(); s.story(); need(s.flag(58),'Lilly'); need(door(to=0xa),'cellar'); s.story(); s.climb((57,52)); s.climb((54,36)); s.climb((57,20)); s.go((18,11)); s.talk((16,10)); s.story(); s.chat(until=lambda:s.flag(1)); need(s.flag(1),'Kara comes along')
    s.climb((57,5)); s.climb((54,20)); s.go((32,44)); s.outside('down'); p.run('',100); s.text(); s.story()
    s.climb((57,36)); s.go((36,59)); s.story()
    for q in ((35,59),(37,59),(41,59),(40,59)):
        s.bump(q,'up')
        if 10 in s.items(): break
    need(10 in s.items(),'roast')
    for _ in range(4):
        p.run('',200); s.text(); s.story(); s.bad.clear()
        if s.go((50,59))=='ok': break
    s.climb((57,52)); s.go((32,44)); s.outside('down'); p.run('',100); s.text(); s.story(until=lambda:s.scene==6); s.story(); need(s.scene==6,'home again')
    s.stairs[6]={(3,8),(3,23)}; s.climb((3,23)); s.story(); s.chat(rounds=2); s.climb((3,8)); s.story(); door(to=1); s.story()
    for t in (5,4,3): need(door(to=t),'house'); s.story(); s.chat(); door(to=1); s.story()
    need(door(to=6),'to Lilly'); s.story(); s.chat(until=lambda:s.scene==0x15); s.text(); need(s.scene==0x15,'Itory valley'); s.use(9); s.story(); p.run('',300); s.story(); need(s.flag(43),'the village appears')
@leg
def itory():
    for q in ((58,42),(64,42)): s.go(q); s.text(); s.story()
    enter((67,7))
    s.go((4,10)); p.run('up',12); p.run('',30); s.story(); need(p.b(0xaa2)&1,'Psycho Dash'); s.darkspace(record=True)
    need(s.dash((73,18),'left',230,to=lambda:s.pos[0]<20),'leap to the garden'); s.story(); s.go((5,28)); s.text(); s.story(); need(s.flag(65),'the voice'); elder(71); need(s.flag(71),'elder')
    s.go((10,43)); need(door(to=0x19),'cave'); s.psycho((9,9),'up'); need(door(k=1),'hole in the wall'); s.chat(); need(3 in s.items(),'statue A'); door(k=2); door(k=0); s.story(); elder(68); need(s.flag(68),'elder again')
    need(s.dash([(4,29),(5,29),(4,30),(4,31)],'right',260,to=lambda:s.pos[0]>30),'leap back'); need(door(to=0x17),"Lilly's house"); s.story(); s.talk((8,10)); s.story(until=lambda:s.scene==0x1a); s.story(); need(s.scene==0x1a,'Moon Tribe')
@leg
def moon():
    s.chat()
    for _ in range(5):
        need(door(to=0x1b),'moon cave'); s.story(until=lambda:s.foes_left and not s.boxed()); s.text(); s.clear(lim=1500); s.story()
        if s.flag(0x11c): break
        door(to=0x1a); s.story()
    need(s.flag(0x11c),'trial'); s.talk((16,15)); s.story(); need(4 in s.items(),'statue B'); door(to=0x1a); s.story(); s.chat(until=lambda:s.scene==0x1c); s.story(); need(s.scene==0x1c,'ruins')
def elder(n):
    for _ in range(5):          # he hovers there and cannot be bumped into: come from the left
        s.go((9,25)); s.story(); s.talk((10,23)); s.story()
        if s.flag(n): return
def enter(t):
    s.go(t,near=True)
    for _ in range(8):
        if s.scene==0xe6 or s.go(t) in('map','warp'): break
        s.face(t); p.run('up',12)
    p.run('',60); s.settle(); s.story(); need(s.scene==0xe6,'dark space')
def patient(what,f,n=6):
    """do it again until it works"""
    for _ in range(n):
        if f(): return True
        p.run('',120); s.text(); s.story()
    need(False,what)
@leg
def ruins1():
    s.chat(); s.story(); patient('Larai Cliff',lambda:s.leave(to=0x1d) is True); s.story(); need(door(k=6),'25'); s.story(); s.clear(lim=9000); need(door(k=2),'27'); s.story(); s.clear(lim=9000); need(door(k=1),'chest ledge'); s.story(); s.loot(); need(7 in s.items(),'blue block')
    need(door(to=0x27),'27'); need(door(to=0x25),'25'); s.story()
    for q in ((14,27),(14,28),(15,28),(14,27)):
        s.go(q); s.use(7)
        if 7 not in s.items(): break
    need(7 not in s.items(),'bridge'); p.run('',200); s.story(); need(door(k=1),'lower ledge'); s.story(); s.clear(lim=4000)
    s.go((21,30)); p.run('down',90); s.settle(); need(door(to=0x20),'secret hallway'); s.story(); s.clear(lim=6000)
    for _ in range(4):
        if s.smash(): break
    need(door(to=0x23),'guarded gap'); s.story(); s.clear(lim=12000); need(door(to=0x1d),'ledge 16'); s.story(); need(door(to=0x1f),'plates'); s.story()
@leg
def plates():
    L=[0x1060,0x1090,0x10c0,0x10f0]; at=lambda a:(p.w(a+0x14)>>4,p.w(a+0x16)-8>>4)
    def quiet(q): return s.go(q,fight=False,block={(at(a)[0]+i,at(a)[1]+j) for a in L for i in range(-2,3) for j in range(-2,3)})          # they wake at two tiles
    def draw(a,q,d,goal):
        quiet(q); p.run('l '+d,2)
        for _ in range(90):
            if goal(*at(a)): break
            p.run('l',4)
        p.run('',12)
    up=lambda x,y:y<=12
    quiet((17,20)); quiet((22,17)); p.run('',30)
    draw(0x1090,(17,20),'left',lambda x,y:x>=13); draw(0x1090,(13,8),'down',up); draw(0x10f0,(15,20),'right',lambda x,y:x<=19)
    draw(0x10c0,(16,14),'right',lambda x,y:x<=23); draw(0x10c0,(23,8),'down',up); draw(0x10f0,(19,8),'down',up); draw(0x1060,(16,14),'left',lambda x,y:x>=9); draw(0x1060,(9,8),'down',up)
    p.run('',300); s.text(); s.story(); need(s.flag(60),'four lords on their plates'); need(door(k=1),'door behind them'); need(door(k=0),'ceiling room'); s.story(); s.clear(lim=6000)
@leg
def ceiling():
    for _ in range(12):
        if s.path((17,8)) is not None: break
        for q in ((9,36),(17,29),(18,22),(10,14),(27,20)):
            if s.path(q) is not None: s.go(q); p.run('',100)
        s.go((12,22)); s.clear(lim=3000,until=lambda:s.path((17,8)) is not None)
    need(s.path((17,8)) is not None,'way to the dark space'); s.darkspace((17,7),record=True); patient('ledge with the wind',lambda:s.leave(k=1) is True); s.story(); need(8 in s.items(),'wind melody')
    need(door(to=0x28),'back'); s.darkspace((17,7),1); need(s.form==1,'Freedan')
    for _ in range(8):          # a wall opens when the stone guards have fallen
        if s.path((25,3)) is not None: break
        s.immune=set(); s.clear(lim=4000,until=lambda:s.path((25,3)) is not None)
    need(door(k=0),'1f'); need(door(k=2),'1f, front'); need(door(k=3),'ledge 16'); s.story(); need(door(to=0x23),'gap')
    s.story(); s.go((47,28)); p.run('left',6)
    for _ in range(6): s.swing('left'); p.run('',10)
    s.story(); need(s.dash([(57,16),(58,16),(59,16),(57,17)],'left',220,to=lambda:s.pos[0]<32),'leap over the water'); s.clear(lim=9000); need(door(to=0x21),'river')
@leg
def river():
    s.story(); s.clear(lim=9000); need(s.dash([(37,5),(38,5),(37,6)],'down',160,to=lambda:s.pos[1]>23),'leap over the river'); s.clear(lim=9000); need(door(to=0x1d),'lowest ledge'); s.story(); s.clear(lim=6000); need(door(to=0x22),'detour'); s.story()
    s.go((6,8)); need(s.dash([(8,7),(8,6),(7,7),(8,8),(7,6)],'right',420,to=lambda:s.pos[0]>=50),'up the slope'); need(door(k=2),'treasure room'); s.story(); s.darkspace((28,19),0,record=True); need(door(k=0),'detour'); s.story(); need(door(k=1),'plate room'); s.story(); s.clear(lim=3000)
    s.go((15,20)); s.use(8); p.run('',200); s.text(); s.story(); s.go((21,25)); p.run('',700); s.go((15,29)); need(door(k=1),'back of the cliff'); s.story()
@leg
def castoth():
    s.go((56,19)); s.use(3); s.go((39,22)); s.use(4); need(3 not in s.items() and 4 not in s.items(),'both statues'); s.darkspace((44,4),1,record=True); need(s.form==1,'Freedan')
    for _ in range(5):
        s.go((30,17))
        for d in ('left','right','up','down'): p.run(d,1); p.run('',50)
        p.run('',300); s.settle(); s.story()
        if s.pos[0]<27: break
    need(s.pos[0]<27,'the wind'); need(door(k=1),'lair'); s.story(); t=p.f
    while p.f-t<120000 and [o for o in s.actors() if o['a']==0x1090 and o['hp']]: s.clear(lim=1500)
    p.run('',400); s.story(); need(s.form==0,'Castoth')
@leg
def goldship():
    s.go((7,2)); need(door(k=1),'way behind the boss'); s.go((8,22))
    for _ in range(6):
        if s.step('down') is None or s.scene!=0x29: break
    p.run('',300); s.settle(); s.story(); need(s.scene==0x2c,'gold ship'); s.chat(); need(door(to=0x2e),'stateroom'); s.story(); s.chat(until=lambda:s.flag(78)); need(s.flag(78),'the queen'); s.climb((5,7)); s.story(); s.loot(); s.climb((5,23)); need(door(to=0x2c),'deck'); s.story(); s.talk((20,10)); s.story(); p.run('',600); s.story(); need(s.flag(79),"crow's nest")
    need(door(to=0x2e),'to bed'); s.story(); s.talk((8,10)); s.story()
    for q in ((11,5),(12,5),(10,5)):
        s.go(q); p.run('',100)
        if s.scene==0x2e: s.bump(q,'right')
        if s.scene!=0x2e: break
    p.run('',1500,stop=[(0x644,'==',0x2a,2)]); s.settle(); s.story(); need(s.scene==0x2a,'the dream'); s.climb((3,8)); s.story(); s.chat(until=lambda:s.scene==0x2d); s.story(until=lambda:s.scene==0x2d); s.story(); need(s.scene==0x2d,'awake in the wreck')
    s.chat(); need(door(to=0x2b),'deck of the wreck'); s.story(until=lambda:s.scene==0x2f,lim=60000); s.story(lim=4000); need(s.scene==0x2f,'the raft')
@leg
def raft():
    f0=p.f; n=0
    for k in range(3):
        s.talk((11,10)); s.story(lim=1500)
        if k and 10 in s.items(): s.use(10)
        p.run('',300); s.text()
    while s.scene==0x2f and p.f-f0<200000:
        n+=1; near=lambda q:[a for a in s.actors() if q(a) and s.path(a['t'],near=True) is not None]; F=near(lambda a:a['pc']==0x859938)
        if F and n%4:          # a fish beside the raft
            w=s.path(F[0]['t'],near=True)
            if len(w)<=2: s.go(F[0]['t'],near=True,lim=6); s.face(F[0]['t']); p.tap('a',4,12)
            else: s.go((7,9) if n%8<4 else (9,9),lim=8); p.run('',20)
        else:
            K=near(lambda a:a['a']>=0x1060 and 0x859000<=a['pc']<0x85a000 and not a['hp'] and a['pc']!=0x859938)
            if K: s.talk(K[n%len(K)]['a'])
            p.run('',60)
        s.text()
        if n%12==0: s.story(lim=600)
        if n%16==0: s.chat()
    s.settle(); s.story(); need(s.scene==0x31,'saved')
@leg
def coast():
    s.chat(rounds=3,until=lambda:s.flag(86)); need(s.flag(86),'Kara agrees'); need(door(to=0x30),'outside'); s.story(); s.chat(until=lambda:s.scene!=0x30); s.story(until=lambda:s.scene==0x32,lim=8000); s.settle(); s.story(); need(s.scene==0x32,'Freejia')
@leg
def freejia():
    s.story()
    for _ in range(5):
        if door(tries=2,to=0x39): break
        s.talk((39,36)); s.story()
    need(s.scene==0x39,'hotel'); s.story(); s.chat(until=lambda:s.flag(2)); s.chat(); need(door(to=0x32),'street'); s.story(); s.go((47,15)); need(door(k=2),'labour camp'); s.story(); need(door(k=1),'roof'); s.story()
    s.go((55,9)); p.run('down',90); s.settle(); s.talk((61,8)); s.story(); need(door(k=12),'slave market'); s.story(); s.chat(until=lambda:s.flag(102)); need(s.flag(102),'Sam'); need(door(k=0),'street'); s.story()
    for _ in range(4):
        if s.path((4,14)) is not None: break
        s.talk((53,16)); p.run('',200); s.story()
    s.go((4,14)); s.bump((4,14),'up'); p.run('up',3); s.swing('up'); p.run('',40); s.text(); s.story(); need(door(k=0),"Erik's prison"); s.story(); s.chat(until=lambda:s.flag(101)); need(s.flag(101),'Erik'); need(door(k=0),'street'); s.story()
@leg
def mine1():
    s.go((19,58)); s.outside('down'); need(s.travel('Mine'),'Diamond Mine'); s.story(); need(door(to=0x3f),'main chamber'); s.story(); s.clear(lim=40000); s.loot()
    for q in ((32,16),(45,28),(32,48),(20,31)): s.go(q); p.run('up',3); s.swing('up'); p.run('',60); s.text()
    p.run('',200); s.text(); s.story(); need(door(to=0x40),'tunnel under the switches'); s.story(); s.clear(lim=15000); s.smash(); s.story(); need(door(to=0x41),'zigzag passage'); s.story()
    for _ in range(5):
        if not(s.pos[0]<=19 or s.pos[1]<20): s.go((32,22)); need(s.dash([(33,23),(32,23),(32,22),(33,22),(32,24)],'left',220,to=lambda:s.pos[0]<=18 and s.pos[1]<27),'ramp to the left')
        s.go((40,16),lim=300); s.clear(lim=9000,only=lambda o:o['t'][1]<20)          # those above; the hunt must not lead him down again
        if door(tries=1,k=2): break
    need(s.scene==0x3d,'promise passage'); s.story(); s.clear(lim=6000); s.go((6,5)); s.smash(); need(door(k=1),'behind the wall'); s.story()
    enter((39,5)); s.go((4,10)); p.run('up',12); p.run('',40); s.story(); need(p.b(0xaa2)&0x10,'Dark Friar'); s.darkspace(form=1); need(s.form==1,'Freedan')
@leg
def mine2():
    need(door(to=0x3d),'back'); s.story(); need(door(to=0x41),'zigzag passage'); s.story();
    for _ in range(6):
        if s.free(36,10): break          # the divider is gone
        s.go((29,3)); p.run('right',3); p.run('',6); p.run('a',215)          # charge out of the thing's reach, then step up to the edge: it must be on the screen
        for _ in range(60):
            if s.px[0]>=34*16: break
            p.run('a right',2)
        p.run('a',2); p.run('',70); s.heal()
    need(s.free(36,10),'the thing on the ledge'); s.story(); s.go((20,5)); need(s.dash([(20,5),(20,6),(19,5),(20,7),(21,5)],'right',330,to=lambda:s.pos[0]>=50),'ramps to the right'); need(door(k=1),'labourer'); s.story(); s.unchain(); need(15 in s.items(),'elevator key')
    need(door(to=0x41),'back'); s.story(); s.go((46,10)); s.go((15,23)); need(s.dash([(14,23),(13,23),(14,22),(15,23),(12,23)],'right',220,to=lambda:s.pos[0]>=31 and s.pos[1]<25),'ramp back'); need(door(to=0x40),'tunnel'); s.story(); need(door(to=0x3f),'main chamber'); s.story(); s.go((24,52)); s.use(15,'down'); need(15 not in s.items(),'elevator'); p.run('',300); s.story()
@leg
def mine3():
    need(door(to=0x42),'lift'); s.story(); need(door(k=1),'cable'); s.story(); s.go((92,51)); p.run('left',20); p.run('up',20); p.run('',900); s.settle(); need(door(k=1),'other side'); s.story(); need(door(k=3),'lower mine'); s.story()
    for t,i in ((0x45,11),(0x46,12)):
        need(door(to=t),'key room'); s.story()
        for _ in range(4):
            s.clear(lim=14000); s.story(); s.loot(); s.unchain(); s.chat(until=lambda:i in s.items())
            if i in s.items(): break
        need(i in s.items(),'mine key'); need(door(to=0x44),'back'); s.story()
    for q in ((15,22),(15,23),(16,23)):
        s.go(q)
        for i in (11,12):
            if i in s.items(): s.use(i)
    p.run('',200); s.story(); need(door(k=2),'the three brothers'); s.story(); s.unchain(); p.run('',300); s.story(); need(13 in s.items(),'memory melody')
@leg
def lance():
    s.story(); need(door(k=0),'back'); s.story(); need(door(to=0x42),'up'); s.story(); need(door(k=2),'lift'); s.story(); s.go((4,8)); p.run('',1300); s.settle(); need(s.pos[0]>80,'lift back'); need(door(k=0),'passage'); s.story(); need(door(k=0),'main chamber'); s.story(); need(door(to=0x3e),'entrance'); s.story(); s.go((11,59)); s.outside('down'); need(s.travel('Freejia'),'Freejia')
    s.story(); need(door(to=0x39),'hotel'); s.story(); s.chat(until=lambda:s.flag(2)); s.go((23,27)); s.use(13); p.run('',300); s.story(); need(13 not in s.items(),'memory melody'); s.chat(rounds=3,until=lambda:s.scene!=0x39); p.run('',900); s.settle(); s.story(); need(s.scene==0x49,"Neil's cottage")
    for _ in range(4):
        s.bump((4,8),'up'); s.chat(until=lambda:p.w(0xaa6)==15)
        if p.w(0xaa6)==15: break
    s.talk((8,8)); s.story(); s.chat(until=lambda:s.scene!=0x49); p.run('',600); s.settle(); s.story(); need(s.scene==0x4b,'Nazca')
@leg
def nazca():
    fl=lambda:[i for i in range(16) if s.flag(i)]
    for _ in range(6):
        s.chat(until=lambda:s.flag(7)); K=[a for a in s.actors() if 0x85ec90<=a['pc']<0x85ee80]
        if K: s.talk(K[0]['a']); s.story(); p.run('',600); s.text(); s.story()
        if s.flag(6): break
    need(s.flag(6),'Kara at the condor'); s.go((6,57)); s.story()
    for _ in range(40):
        A=[a for a in s.actors() if 0x85f2e0<=a['pc']<0x85f500]
        if not A or A[0]['t'][0]>62: break
        x,y=A[0]['t']; s.go((min(max(x,2),61),min(max(y,2),61)),near=True,lim=30); s.text(); p.run('',30)
    for _ in range(4):
        s.story(); s.talk((18,5)); s.story(); s.chat(until=lambda:s.scene!=0x4b)
        if s.scene!=0x4b: break
    s.settle(); s.story(); need(s.scene==0x4c,'Sky Garden')
BALL=lambda:s.items().count(14)
def gone(k,run,ok,what,n=3):          # a stage with luck in it: again if it did not work
    for i in range(n):
        run()
        if ok(): return
    need(ok(),what)
def slide(q,d,stop,extra='',line=None,fr=0,brake=None,n=260):
    """run from q in direction d until stop(); past the line, for fr frames, with another direction too; past brake the other way"""
    if s.go(q)!='ok': return False
    p.run('',24); p.run(d,3); p.run('',4); u=0; sg=1 if d=='right' else -1
    for i in range(n):
        x=s.px[0]>>4; k=d
        if brake is not None and (x-brake)*sg>=0: k='left' if sg>0 else 'right'
        if fr and u<fr and (x-line)*sg>0: k+=' '+extra; u+=1
        p.run(k,1)
        if brake is None and stop(): break
    p.run('',60); s.settle(); return stop()
def draw(q,d,n=120): s.go(q); p.run(d,2); p.run('',5); p.run('l '+d,2); p.run('l',n); p.run('',20); s.text()
@leg
def garden1():          # the east wing: the first ball
    s.used={(0x4d,0):9,(0x4c,0):99,(0x4c,3):50,(0x4c,4):50,(0x4c,2):50}; s.roam(lambda:BALL()>0,scenes={0x4c,0x4d,0x4e},n=24); need(BALL()==1,'first ball')
    s.used={(0x4d,1):1,(0x4d,2):1,(0x4d,3):1,(0x4e,0):1,(0x4e,1):0,(0x4e,2):0}; s.roam(lambda:s.scene==0x4c,scenes={0x4c,0x4d,0x4e},clear=False,n=20); need(s.scene==0x4c,'back to the pond')
@leg
def garden2():          # the south-west wing: three buttons, the stones in the lane, a knight for the tile, and a long run
    need(door(to=0x51),'south-west wing'); s.story(); s.clear(lim=14000)
    def strike(q,d): s.go(q); p.run(d,3); s.swing(d); p.run('',200)
    need(s.leave(k=1) is True,'underside'); s.story(); strike((26,10),'left'); need(s.flag(293),'first button'); s.loot(); need(s.leave(k=0) is True,'top'); s.story(); s.go((14,12)); need(s.leave(k=2) is True,'underside 2'); s.story(); s.clear(lim=6000)
    strike((60,11),'right'); strike((60,11),'right'); need(s.flag(297),'third button'); need(s.leave(k=1) is True,'top 2'); s.story()
    gone(0,lambda:slide((26,50),'right',lambda:s.pos[0]>=46),lambda:s.pos[0]>=46,'over the step'); gone(0,s.smash,lambda:s.path((51,54)) is not None,'the stones'); need(s.leave(k=3) is True,'lower underside'); s.story(); s.clear(lim=12000); s.go((53,50))
    for q,d in (((56,53),'up'),((53,50),'right'),((59,50),'left'))*2:
        if s.knight((56,50),q,d,lim=12000): break
    for q in ((53,50),(50,50),(47,50),(44,50),(41,50),(38,50)): draw(q,'right',240)
    for _ in range(8):
        if s.flag(301): break
        draw((35,50),'right')
    need(s.flag(301),'the knight on the tile'); s.story(); need(door(to=0x51),'right-hand garden'); s.story(); gone(0,s.smash,lambda:s.path((47,50)) is not None,'the stones again')
    gone(0,lambda:slide((58,47),'left',lambda:s.pos[0]<5),lambda:s.pos[0]<6,'the long run'); s.loot(); need(BALL()==2,'second ball'); need(door(to=0x4c),'pond')
@leg
def garden3():          # the west wing: leaps between the gardens; Freedan and a knight behind a wall
    need(door(to=0x53),'west wing'); s.story(); s.clear(lim=4000)
    gone(0,lambda:[slide((58,21),'left',lambda:s.pos[0]<30,'up',50,f,n=160) for f in (2,3,1) if s.pos[0]>36],lambda:s.pos[0]<30,'leap west'); s.clear(lim=7000)
    need(s.vault([(4,3),(4,2),(5,3),(4,4)],'right',lambda:28<s.pos[0]<38,13,end=26),'the middle garden'); s.clear(lim=4000); need(s.leave(k=1) is True,'underside'); s.story(); s.clear(lim=9000)
    need(s.leave(k=4) is True,'dark space'); s.story(); need(s.darkspace(None,1)==1,'Freedan')
    for _ in range(3):
        if s.knight((58,46),(58,40),'down',lim=16000): break
    draw((58,40),'down',4); draw((49,45),'right')
    need(s.flag(303),'the second knight on the tile'); need(s.leave(k=1) is True,'lower left garden'); s.story(); s.clear(lim=2500)
    def lane():
        for q in ((5,49),(4,49),(5,48)):
            for f in (14,11,18):
                if slide(q,'right',lambda:s.pos[0]>36 and s.pos[1]>52,'down',11,f,brake=36,n=170) or s.pos[0]>36: return
    lane(); need(s.pos[0]>36 and s.pos[1]>52,'the lower lane')
    for q in ((44,54),(43,56),(46,55)):
        if s.knight((49,55),q,'right',lim=14000): break
    s.loot(); need(BALL()==3,'third ball')
    s.go((50,56)); need(s.leave(k=2) is True or s.scene==0x54,'back to the underside'); s.story(); need(s.leave(k=3) is True,'upper garden'); s.story(); s.clear(lim=2500)
    need(s.vault([(4,3),(4,2),(5,3),(4,4)],'right',lambda:s.pos[0]>40,13),'leap east'); need(door(to=0x4c),'pond')
@leg
def garden4():          # the south-east wing as Freedan
    need(door(to=0x4f),'south-east wing'); s.story(); need(s.dash([(6,48),(6,47),(7,47),(7,48),(6,49)],'right',260,to=lambda:s.pos[0]>=39),'leap east'); s.clear(lim=9000); s.used={(0x4f,4):99,(0x4f,0):90}; s.roam(lambda:BALL()>3,scenes={0x4c,0x4f,0x50},n=16); need(BALL()==4,'fourth ball')
    s.used={}; s.roam(lambda:s.scene==0x4f and s.path((56,46)) is not None,scenes={0x4f,0x50},clear=False,n=16); need(s.dash([(57,48),(57,47),(56,47),(57,46),(57,49)],'left',260,to=lambda:s.pos[0]<=24),'leap west'); need(door(to=0x4c),'pond')
@leg
def viper():
    for A,d in ((((22,13),(22,12),(22,14)),'left'),(((22,17),(22,16),(22,18)),'left'),(((9,11),(9,10),(9,12)),'right'),(((9,15),(9,14),(9,16)),'right')):
        n=BALL()
        for q in A:
            if BALL()==n and s.go(q)=='ok': s.use(14,d)
        need(BALL()==n-1,'a ball in its hole')
    p.run('',200); s.story(); need(door(to=0x55),'Viper'); s.story(); s.go((7,9)); p.run('',300); s.story(); t=p.f
    while p.f-t<120000 and [a for a in s.actors() if a['hp']]: s.clear(lim=1000)
    p.run('',300); s.story(); s.chat(until=lambda:s.scene==0x5a,rounds=6); p.run('',600); s.story(); need(s.scene==0x5a,'the palace under the sea')
def nooks(*L):
    for q in L: need(s.nook(q),'inner door %d,%d'%q)
def through(k): need(s.leave(k=k) is True,'door %d'%k); s.story()
@leg
def seabed():          # the palace under the sea: the friends, the stone in the coffin, the fountain, the key
    through(2); s.chat(); s.loot(); through(0); nooks((55,6),(14,36),(55,55)) if False else nooks((55,6),(9,36)); s.loot(); nooks((9,23),(14,36)); through(4); s.chat(); need(s.scene==0x5b,'Lilly'); through(2); nooks((55,55),(43,72)); through(1); nooks((56,21))
    for t in ((44,9),(48,9)):
        for q,d in (((t[0]-2,10),'right'),((t[0]+1,10),'left'),((t[0],8),'down'),((t[0]-1,8),'down')):
            if s.path(q) is None or t[0]==44 and 17 in s.items(): continue
            s.bump(q,d); p.run('',200); s.settle(); s.story()
    need(17 in s.items(),'the stone'); nooks((56,7),(53,21),(21,39)); s.clear(lim=4000); through(2); s.chat(); through(3); need(s.leave(k=1) is True,'fountain'); s.story(); s.go((15,18)); s.use(17,'down'); p.run('',900); s.story(); need(s.flag(0x70),'the water is clean'); through(0)
    nooks((21,55),(53,39),(56,21)); through(0); nooks((43,88),(55,72),(25,55))
    for _ in range(6):
        if 16 in s.items(): break
        s.chat(rounds=1); p.run('',120)
    need(16 in s.items(),'the key'); nooks((25,72),(14,55),(55,39)); s.go((9,8)); s.use(16,'up'); p.run('',300); s.story(); need(16 not in s.items(),'the key turns'); through(5); through(1); need(s.scene==0x5f,'Mu')
@leg
def mu1():          # Mu: rings of light in the passages, the first Statue of Hope
    through(1); s.unring(); s.clear(lim=4000); s.loot(); through(1); s.unring(); s.clear(lim=4000); through(3); s.talk((47,57)); s.story(); need(18 in s.items(),'first Statue of Hope')
    through(1); s.unring(); through(6); s.go((8,8)); s.use(18,'up'); p.run('',900); s.story(); need(18 not in s.items(),'the water falls')
@leg
def mu2():          # up the steep slope, against the clock past the posts, the Psycho Slider, the second statue
    through(0); through(0); s.unring(); s.clear(lim=3000); through(4); s.darkspace(None,None,record=True) if s.scene==0xe6 else 0; s.unring(); through(2); s.go((33,33)); need(s.thrown((33,33),lambda:s.pos[1]<23,n=40),'up the slope'); s.clear(lim=3000); through(4); through(5)
    for _ in range(6):
        s.sprint((23,37),'left',[('up',354),('right',416),('down',640)])
        if s.pos[1]>38: break
    need(s.pos[1]>38,'past the posts'); through(3); s.clear(lim=3000); through(2); through(2); through(8); s.story()
    for t in ((4,10),(3,10),(4,11)):
        if p.w(0xaa2)&2: break
        s.go(t); p.run('up',12); p.run('',90); s.text(); s.story()
    need(p.w(0xaa2)&2,'Psycho Slider'); s.darkspace(None,0); through(7); through(5); need(s.slide('up',(20,30)),'slide'); s.go((44,35)); at=lambda:next(a for a in s.actors() if a['pc']==0x869d6f)
    s.ring(at()['t'],'left',lambda t:t[0]<=36); s.ring(at()['t'],'up',lambda t:t[1]<=35)
    for _ in range(12):
        x=at()['x']
        if x>=598: break
        t=at()['t']; s.go((t[0]+5,t[1])); p.run('left',2); p.run('',4); p.run('l left',2); p.run('l',max(4,min(60,602-x))); p.run('',10)
    need(s.thrown((37,32),lambda:s.pos[1]<25),'thrown up'); s.go((30,53)); s.clear(lim=3000); s.talk((42,61)); s.story(); need(18 in s.items(),'second Statue of Hope')
@leg
def mu3():          # back to the Room of Hope; the sea floor and the two Rama statues
    need(s.slide('down',(20,18)),'slide'); through(0)
    for _ in range(6):
        s.sprint((28,44),'left',[('up',42*16)]); s.go((26,41)); s.go((26,36))
        if s.pos[1]<38 and s.scene==0x64: break
        if s.scene!=0x64: through(0)
    need(s.pos[1]<38,'past the posts'); through(0); s.go((51,9)); need(s.slide('up',(51,4)),'slide'); need(door(to=0x63),'Room of Hope'); s.story(); s.go((24,8)); s.use(18,'up'); p.run('',900); s.story(); need(18 not in s.items(),'the sea is gone')
    through(1); need(s.slide('down',(51,61)),'slide'); s.go((44,27)); need(s.slide('left',(40,27)),'slide'); s.clear(lim=2500); through(0); s.clear(lim=4000); s.loot(); need(19 in s.items(),'first Rama statue')
    through(2); s.go((28,27)); need(s.slide('right',(32,27)),'slide'); through(3); through(2); s.clear(lim=4000); s.loot(); need(s.items().count(19)==2,'second Rama statue'); through(3); through(5); s.go((52,27)); s.go((44,27)); need(s.slide('left',(40,27)),'slide'); through(6); through(4); through(3)
@leg
def vampires():
    s.go((36,8)); s.use(19,'up'); p.run('',100); s.story(); s.go((43,8)); s.use(19,'up'); p.run('',900); s.story(); need(19 not in s.items() and s.pos[1]>20,'the way to Rama'); s.talk((16,6)); s.story(); p.run('',300); s.story(); seen=set()
    for _ in range(14):
        G=[a for a in s.actors() if a['pc']>>8==0x86a0 and a['a'] not in seen]
        if not G: break
        a=min(G,key=lambda a:abs(a['t'][0]-s.pos[0])+abs(a['t'][1]-s.pos[1])); seen.add(a['a']); s.talk(a['a']); s.story()
    s.talk((16,6)); s.story(); p.run('',300); s.story(); through(2); need(s.leave(k=1) is True,'the hall'); p.run('',300); s.story(); s.go((8,24)); p.run('',400); s.story(); t=p.f
    while p.f-t<120000 and [a for a in s.actors() if a['hp']]: s.clear(lim=1000)
    p.run('',200); s.story()
    for a in [a['a'] for y in (17,16) for a in s.actors() if a['t']==(8,y) and a['pc']>>16==0x86]: s.talk(a); s.story()
    need(s.flag(1),'the wire'); p.run('',900); s.story(); s.chat(until=lambda:s.scene==0x68,rounds=6); p.run('',300); s.story(until=lambda:s.scene==0x68); s.story(); need(s.scene==0x68,'the tunnel')
@leg
def tunnel():          # weeks under the sea, then Angel Village
    for _ in range(8):
        if s.scene!=0x68: break
        s.chat(rounds=2,until=lambda:s.scene!=0x68); p.run('',300); s.story()
        for q in ((30,9),(1,9),(30,12),(1,12)):
            if s.scene==0x68: s.go(q); s.story()
    need(s.scene==0x69,'Angel Village'); through(0); s.chat(rounds=1); s.climb((26,1)); s.story(); need(door(to=0x6b),'the angels'); s.story(); nooks((39,7)); s.used={(0x6b,0):50,(0x6b,1):50}
    s.roam(lambda:s.scene==0x6b and s.path((59,40)) is not None,scenes={0x6b,0x6c},n=24,clear=False); need(s.path((59,40)) is not None,'the lower hall'); s.bump((59,40),'up'); need(s.scene==0x6d or door(k=5),'the cave'); s.story(); need(s.scene==0x6d,'the cave')
def reading():          # riddle rooms: a press too many counts as an answer
    q=0
    while q<40:
        if s.boxed():
            q=0; w=None
            for _ in range(40):
                b=s.words(); p.run('',10)
                if b==w: break
                w=b
            p.tap(s.ok,4,0)
            for _ in range(60):
                p.run('',2)
                if not s.boxed() or s.words()!=w: break
        else: p.run('',3); q+=1
@leg
def ishtar():          # caves, the wind tunnel, four riddles, Kara in the picture
    s.inner=s.inner|{0x6d,0x6e,0x6f}; s.used={(0x6d,1):50}; s.roam(lambda:s.scene==0x70,scenes={0x6d,0x6e,0x6f,0x70},n=60,lim=2500); need(s.scene==0x70,'the cracked wall')
    s.go((23,8)); s.talk((23,7)); s.story(); through(3); s.clear(lim=4000); need(s.slide('up',(38,23)),'side room'); s.story(); s.loot(); need(s.slide('down',(10,45)),'back'); s.story(); through(5)
    def wind(row=12,xe=724,lim=5000):          # only a runner gets on against it
        p.run('left',60); t=p.f
        while p.f-t<lim:
            for _ in range(60):
                e=s.px[1]-row*16
                if abs(e)<=2: break
                p.run('up' if e>0 else 'down',1)
            p.run('',3); p.run('right',3); p.run('',4); last=s.px[0]
            while p.f-t<lim:
                p.run('right',12); x=s.px[0]
                if x>=xe: break
                if x-last<4: break
                last=x
            if x>=xe: break
            s.heal(); s.swing('right'); p.run('',2)
        p.run('up',3); p.run('',3)
        for _ in range(80):
            p.run('up',1)
            if s.scene!=0x71: return
    gone(0,wind,lambda:s.scene==0x72,'the wind tunnel',n=6); p.run('',120); s.settle(); s.story(); s.clear(lim=5000); need(s.slide('up',(87,7)),'slide'); s.story(); s.go((44,24)); s.talk((44,22)); s.story(); through(1); through(4); s.loot(); s.chat(rounds=1); need(door(to=0x73),'hall'); s.story(); through(5); s.chat(rounds=1); through(3)
    D=[8,18,37,47,66,76,95,105]; BOX=[(0x1b0,0x1c0,0x70,0x90),(0x330,0x350,0xa0,0xc0),(0x570,0x590,0x70,0x90),(0x790,0x7b0,0xa0,0xc0)]
    def enter(i):
        for t in range(8):
            s.go((D[i]+1-(t&1),27)); p.run('up',10); p.run('',4); p.tap(s.ok,4,30); reading(); p.run('',100); reading(); s.go((D[i]+1,25)); p.run('up',20); p.run('',200); reading()
            if s.pos[1]<14: return
        need(False,'riddle door %d'%i)
    def out(i): need(s.leave(k=8+i) is True,'out of room %d'%i); reading()
    hand=lambda:next(((p.sw(a['a']+0x14),p.sw(a['a']+0x16)) for a in s.actors() if 0x86dbf0<=a['pc']<0x86dc91),None)
    for k,(x0,x1,y0,y1) in enumerate(BOX):
        enter(2*k); out(2*k); enter(2*k+1); tx,ty=(x0+x1)//2,(y0+y1)//2
        for _ in range(400):          # the pointer
            c=hand()
            if c is None or abs(tx-c[0])<=3 and abs(ty-c[1])<=6: break
            dx,dy=tx-c[0],ty-c[1]; p.run('right' if dx>3 else 'left' if dx<-3 else 'down' if dy>0 else 'up',1)
        p.run('',10); p.tap(s.ok,4,40); reading(); out(2*k+1)
    through(16); s.loot(); need(20 in s.items(),'Magic Dust'); s.chat(rounds=1); need(door(to=0x73),'hall'); s.story(); through(3); s.go((8,9)); s.use(20,'up'); p.run('',900); s.story(); s.bump((8,8),'up'); s.story(); p.run('',600); s.story(until=lambda:s.scene==0x6a); s.story(); need(s.scene==0x6a,'Kara is back')
    s.chat(rounds=2,until=lambda:s.scene==0xfe); p.run('',600); s.story(until=lambda:s.scene==0xfe); need(s.scene==0xfe,'on the road')
if __name__=='__main__':
    kind=sys.argv[1]; first=sys.argv[2] if len(sys.argv)>2 else None; name='g_full_'+kind; last=sys.argv[3] if len(sys.argv)>3 else None
    p=(Emu if kind=='emu' else Play)('iog',name); s=IOG(p); names=[f.__name__ for f in LEGS]; i0=names.index(first) if first else 0
    if i0: p.load('leg_'+names[i0-1])
    os.makedirs(p.d+'/pics',exist_ok=True); nx=[p.f]
    def watch(q):          # a small picture every 600 frames
        if q.f<nx[0]: return
        nx[0]=q.f+600; q.watch=None; 
        from PIL import Image
        Image.fromarray(np.ascontiguousarray(q.pic())).resize((256,144 if kind=='port' else 224)).save('%s/pics/%07d_%02x.png'%(q.d,q.f,s.scene)); q.watch=watch
    p.watch=watch
    for f in LEGS[i0:]:
        t=p.f
        try: f()
        except (Fail,Dead) as e: print('FAILED',f.__name__,repr(e),s.info() if not isinstance(e,Dead) else ''); p.watch=None; 
        else:
            p.save('leg_'+f.__name__); print('leg',f.__name__,'ok',p.f-t,'frames',s.info(),flush=True)
            if f.__name__==last: break
            continue
        p.save('failed'); s.show('fail'); break
    p.quit()
