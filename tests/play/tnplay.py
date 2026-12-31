# Terranigma from New Game on, played by script (emulator or port). usage: tnplay.py emu|port [first leg] [last leg]
import os
import sys
from tn import *
LEGS=[]
def patient(t): return t*6 if p.__class__ is Play else t          # limits in seconds: our version runs slower than the emulator
def leg(f): LEGS.append(f); return f
def to(*M,story=True):
    """through rooms one after another"""
    for m in M:
        for i in range(6):
            if s.leave(to=m) is True and s.map==m: break
            s.story(); p.run('',60)
            if s.map==m: break
        need(s.map==m,'to map %x, now in %x at %s'%(m,s.map,s.pos))
        if story: s.story()
def press(q,d,b='a',w=60): s.go(q); p.run(d,10); p.run('',5); p.run(b,6); p.run('',w)
def tower(maps,last,entry):
    """fight upwards until the room last is reached"""
    s.seen=set(entry)
    for _ in range(12):
        if s.dungeon(lambda:s.map==last or s.map not in maps,skip=set(range(0x60)),T=1e9 if p.__class__ is Play else 90): break
    need(s.map==last,'top of the tower, now in %x at %s'%(s.map,s.pos))
@leg
def crysta():          # name, a morning in Crysta, the Elder's scolding, sorry to the weavers
    p.run('',900)
    for _ in range(8): p.run('start',6); p.run('',60)
    for _ in range(3): p.run('down',5); p.run('',12)
    p.run('a',5); p.run('',150)
    for _ in range(3): p.run('start',5); p.run('',30); p.run('a',5); p.run('',120)
    for _ in range(170): p.run('a',4); p.run('',26)
    for b in ('down','right','a','b','x'): p.run(b,20); p.run('',60)
    for _ in range(12): p.run('a',4); p.run('',50)
    s.story(); need(s.map==0xf,"Ark's room"); to(0x10); s.chat(); to(0xc,0xb); s.chat(); to(0xc,0xd,10,0x13); s.chat(); to(0x12,0x15); s.chat(); to(0x12,0x13,10)
@leg
def pandora():          # the blue door, the box, Yomi, the frozen village
    to(0xd,0xc); s.story(); s.chat()
    for x in (5,4,3,5):
        if any(e[4]==14 and s.kind(e[0],e[1])!=2 for e in exits(0xc)): break
        press((x,22),'up'); s.text(); s.go((11,24)); p.run('up',6); p.run('',4); p.run('a',6); p.run('',140); s.story()
    to(0xe,0x20,0x21,story=False); s.go((8,21)); p.run('',300)
    for i in range(12):
        s.go((8,22)); p.run('down',8); p.run('',300); p.run('a',5); p.run('',60); s.story(lim=16000)
        if s.map in(0x41,0x43): break
    need(s.map in(0x41,0x43),'inside the box'); s.story()
    for _ in range(6):
        if s.map==0x41: break
        s.story(); p.run('',60)
    s.go((4,5)); p.run('up',30); p.run('a',5); p.run('',60); p.run('up',40); p.run('',120); need(s.map==0x42,'the weapon room'); s.story()
    press((4,23),'up'); s.story()
    for _ in range(6):
        if s.map!=0x42: break
        p.run('up',5); p.run('',3); p.run('a',5); p.run('',50); s.story()
    need(s.map==0x21,'Elle'); s.story()
def equip(room,moves):          # in the box: SELECT, a door, a place
    p.run('select',5); p.run('',220)
    for b in ([room] if room else []): p.run(b,5); p.run('',50)
    p.run('a',5); p.run('',150)
    for b in moves: p.run(b,5); p.run('',60)
    p.run('b',5); p.run('',60); p.run('select',5); p.run('',220)
@leg
def spear():          # the Elder, his two chests, the spear, out into the Underworld
    to(0x20,0xe,0xc,0xd); s.story(); to(0xc,0xb); s.chat()
    for q in ((11,9),(11,7),(11,7)): press(q,'up'); s.story()
    equip('left',('down','down','left','a','a')); to(0xc,0xd,10,3); need(s.map==3,'the Underworld')
GROUND={}          # what the feeler has learnt of a world map's ground
def world(k):
    """over the world map to entrance k"""
    m=s.map; e=exits(m)[k]
    for _ in range(4):
        if s.trek((e[0]*16+8,e[1]*16+8),wall=GROUND.setdefault(m,{})) is not None:
            for b in ('up','','left','right','down'):
                if s.map!=m: break
                p.run(b,30); p.run('',60)
        if s.map!=m: s.story(); return
        s.story()
    raise Fail('over the world to entrance %d, now %s'%(k,s.px))
def climb(k,maps,last):
    """an Underworld tower: in and up"""
    climb0(k,maps,last); s.fight()
def climb0(k,maps,last): world(k); need(s.map==maps[0],'tower %x'%maps[0]); tower(maps,last,(3,maps[0]))
def guardian(top):
    """his test, the gate behind him, a continent rises"""
    m0=s.map; s.go(top); s.story()
    for _ in range(6):          # he answers only once the hero stands still before him
        p.run('up',12); p.run('',10); p.run('a',5); p.run('',50)
        if s.boxed() or s.map!=m0: break
    for _ in range(3):
        s.story(); p.run('',240); s.story()
        if s.map>=0x100: s.fight()
    if s.map>=0x100: s.go((top[0],top[1]-1)); p.run('up',60); p.run('',150)
    for _ in range(12):
        if s.map==3: break
        s.story(lim=6000); p.run('',100)
    need(s.map==3,'back in the Underworld')
@leg
def tower1(): climb(1,range(0x100,0x107),0x105); guardian((32,21))          # Eurasia
@leg
def tower2():          # South America: statues, switches, blocks; at the top a pot thrown at a switch on an island
    climb(2,range(0x107,0x10e),0x10c)
    for q in ((16,31),(16,35),(16,27)):
        if not any(o['pc']==0x909ad3 for o in s.objects()): break
        s.go(q); p.run('right',8); p.run('',4); p.run('a',6); p.run('',50); s.go((19,31)); p.run('right',8); p.run('',4); p.run('a',6); p.run('',140)
    need(s.path((24,16)) is not None,'the bridge to the Guardian'); guardian((24,16))
def rise():          # through the gate behind the Guardian: a continent rises
    for _ in range(14):
        if s.map==3: break
        s.story(lim=6000); p.run('',100)
    need(s.map==3,'back in the Underworld')
@leg
def tower3():          # Africa: rafts, planks, two Guardners, two switches, three wizards of whom one is real
    climb0(3,range(0x10e,0x115),0x110); s.story()
    for _ in range(3):
        s.calm=True; s.fight(only=lambda o:o['t'][0]<8 or o['t'][1]>31)
        if s.planks(17,(624,640,656,672)) and s.go((28,41))=='ok': break
        s.calm=False
        if s.map!=0x110: s.dungeon(lambda:s.map==0x110,skip={3,0x10e},T=1e9)
    s.calm=False; need(s.map==0x110 and s.path((25,10)) is not None,'over the planks')
    for _ in range(8):
        if s.map==0x113: break
        s.dungeon(lambda:s.map in(0x113,0x10f,0x114),skip={3,0x10e,0x10f,0x110} if s.map>0x110 else {3,0x10e,0x10f},T=1e9)
        if s.map in(0x10f,0x114): s.dungeon(lambda:s.map==0x110,skip={3,0x10e},T=1e9)
    need(s.map==0x113,'the top'); s.go((24,24))
    for i in range(5): s.story(lim=1200); p.run('',60)
    O=lambda:[o for o in s.objects() if 0x999200<=o['pc']<0x999500 or o['pc']>>8==0x85e1]
    for k in range(90):          # the real one is always behind him: look south, then strike north
        if s.map!=0x113 or not O() or s.boxed(): break
        s.heal(); s.go((24,26)); p.run('down',2); p.run('',12)
        for b,n in ([('up',3),('',3),('up',8),('up b',6),('up a',4)] if k%2 else [('up b',6),('up',6),('up a',4)]): p.run(b,n)
        p.run('',36)
    need(s.map==0x113 and not O(),'the wizards'); s.story(); p.run('',120); s.story(); s.go((24,9)); p.run('up',60); p.run('',150); rise()
def huballs(n=700):          # the dancing troupe: knock them out of the line one after another
    for _ in range(n):
        if s.map!=0x11b: return
        s.heal(); s.text() if s.boxed() else 0; hx,hy=s.w(0x1000),s.w(0x1002)
        c=[o for o in s.objects() if (o['f']&0x200 and 0x999800<=o['pc']<0x999a00 or o['pc']>>8==0x85e1) and 0<o['x']<260 and 0<o['y']<260]
        if not c: p.run('',20); s.voice(); continue
        o=min(c,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy)); dx,dy=o['x']-hx,o['y']-hy
        if abs(dx)<44 and abs(dy)<12 or abs(dy)<44 and abs(dx)<12: s.hit(o)
        else: p.run(('right' if dx>0 else 'left') if abs(dx)>=12 and (abs(dx)<abs(dy) or abs(dy)<12) else ('down' if dy>0 else 'up'),5)
def down(want):          # over the edge until the room below is reached
    for _ in range(12):
        if s.map==want: return
        if s.map==0x115: s.leave(to=0x118); s.story(); continue          # a Guardner has thrown him out
        k=next((i for i,e in enumerate(exits(s.map)) if e[2]*e[3]>200),None); need(k is not None,'an abyss in %x'%s.map); s.plunge(k); s.story()
    need(s.map==want,'down to %x'%want)
def shaft(k):          # from the room with four pits into pit k
    for _ in range(8):
        if s.map==0x116: s.story(); return
        if s.map!=0x117: down(0x117)
        s.guardners()          # first of all: in a fight he would stray into its reach
        s.fight(lim=5000)
        if s.map==0x117: s.plunge(k)
    need(s.map==0x116,'pit %d'%k)
@leg
def tower4():          # North America: down into the pits, up on the left for the treasures, up on the right to the Guardian; the Crystal Thread
    world(4); need(s.map==0x115,'tower 4'); to(0x118); s.go((23,45)); p.run('up',8); p.run('a',5); p.run('',60)
    for _ in range(3): s.story(); p.run('',60)
    s.fight(); down(0x117); s.guardners(); s.fight(); s.loot()
    for _ in range(6):
        shaft(4); s.bad.clear(); s.go((14,46))
        if s.leave(k=1) is True: break
    to(0x118 if s.map==0x117 else 0x117); 
    if s.map!=0x118: s.leave(k=3)
    need(s.map==0x118,'the left stair'); to(0x119); s.loot(); down(0x118); down(0x117)
    for _ in range(6):
        shaft(7); s.bad.clear(); s.fight(lim=4000)
        if s.map==0x116 and s.leave(k=0) is True: break
    need(s.leave(k=2) is True and s.map==0x118,'the right stair'); s.story(); to(0x119,0x11a); s.pushed|={(0x11a,(x,32)) for x in range(20,28)}; s.guardners(); s.fight(only=lambda o:o['t'][1]<28)
    for _ in range(6):
        if have('Crystal') or s.map!=0x11a: break
        if s.go((13,9))=='ok': p.run('up',6); p.run('',4); p.run('a',5); p.run('',60); s.story(); p.run('',60); s.story()
        s.bad.clear()
    need(have('Crystal'),'the Crystal Thread'); s.loot()
    s.go((24,34)); p.run('up',10)
    for _ in range(4): s.story(lim=1500); p.run('',60)
    for _ in range(4):
        huballs(); s.story(); 
        if s.map!=0x11b: break
    if s.map==0x11a: s.go((24,33)); p.run('up',60); p.run('',150)
    rise()
def key(b,w=60): p.run(b,5); p.run('',w)
def bed(): s.go((20,6)); p.run('left',20); p.run('',6); p.run('a',5); p.run('',80); [(s.story(lim=2500),p.run('',120)) for _ in range(4)]
@leg
def cape():          # Elle weaves the Crystal Thread into a cape: two nights
    world(0); need(s.map==10,'Crysta'); to(0x13,0x14); s.chat(); s.story(); s.chat(); to(0x13,10,0xd,0xc,0x10,0xf); bed()
    to(0x10,0xc,0xd,10,0x13,0x14); s.chat(); s.story(); to(0x13,10,0xd,0xc,0x10,0xf); bed()
    to(0x10,0xc,0xd,10,0x13,0x14); s.chat(); s.story()
    key('select',220); key('b'); key('right'); key('a',200)
    for b in 'down down right right down down left'.split(): key(b)
    key('a',90); key('a',90); key('b'); key('select',220); need(p.b(0x65b)==6,"Elle's cape on")
@leg
def tower5():          # Australia: the Shadowkeeper
    to(0x13,10); s.go((31,60)); s.leave(to=3); s.story(); world(5); need(s.map==0x11c,'tower 5'); s.go((16,57)); p.run('up',20); p.run('a',5); p.run('',60); s.story(); s.near_door.clear()
    for _ in range(3):
        if s.map!=0x11c: break
        s.doors(); s.leave(to=0x11d); s.story()
    s.seen={3,0x11c}; s.dungeon(lambda:s.map in(0x122,0x121,3),skip={3,0x11c},T=1e9); need(s.map in(0x121,0x122),'the top')
    if s.map==0x121: s.leave(k=2)
    need(s.map==0x122,'the last Guardian'); s.story(); p.run('',60); s.story()
    for _ in range(14):
        if s.map!=0x122: break
        p.run('up',20); s.story() if s.boxed() else 0
    p.run('',150); need(s.map==0x123,'the Shadowkeeper')
    for _ in range(80):
        y=s.px[1]; p.run('up',16)
        if s.boxed() or s.px[1]==y: break
    s.story(lim=2500); p.run('',60); s.story(lim=1500)
    claw=lambda:[o for o in s.objects() if o['pc']>>8 in(0x99a5,0x99a6) and o['f']&0x200]; off=[(20,44),(0,44),(28,60),(10,30),(-20,44),(-10,50)]
    for k in range(3000):          # the claws, from below
        if s.map!=0x123: break
        s.heal(); c=claw()
        if s.boxed(): s.text(); continue
        if not c: break
        ox,oy=off[(k//130)%6]; tx,ty=c[0]['x']+ox,c[0]['y']+oy; hx,hy=s.px[0]+8,s.px[1]+16
        if abs(tx-hx)>6: p.run('right' if tx>hx else 'left',min(6,abs(tx-hx)//2+1))
        if abs(ty-hy)>8: p.run('down' if ty>hy else 'up',min(6,abs(ty-hy)//2+1))
        p.run('up',2); p.run('a',3); p.run('',7)
    for k in range(3000):          # then the head: run up to it
        if s.map!=0x123: break
        s.heal()
        if s.boxed(): s.text(); continue
        hx,hy=s.px[0]+8,s.px[1]+16
        if abs(hx-128)>5: p.run('right' if hx<128 else 'left',4)
        if hy>238: p.run('up',3); p.run('',2); p.run('up',18)
        p.run('up',2)
        for _ in range(3): p.run('a',3); p.run('',6)
    need(s.map!=0x123,'the Shadowkeeper beaten')
    for _ in range(14):
        if s.map in(3,10,0xb): break
        s.story(lim=6000); p.run('',100)
def rises():          # behind the door: a land rises, back in the Underworld
    for _ in range(14):
        if s.map==3: return
        s.story(lim=3000); p.run('',100)
    need(s.map==3,'back in the Underworld')
@leg
def elder():          # the Elder shows the way to the Hole
    if s.map==3: world(0)
    need(s.map==10,'Crysta'); to(0xd,0xc,0xb); s.chat(); s.story(); to(0xc,0xd,10)
def crysta_out(): s.go((31,60)); s.leave(to=3); s.story(); need(s.map==3,'out of Crysta')
@leg
def mu():          # optional: four boulders
    crysta_out(); world(6); need(s.map==0x12a,'Mu')
    need(s.shove((77,26),'up',19) and s.shove((72,18),'up',15) and s.shove((76,14),'up',11) and s.shove((71,11),'left',69),'the boulders'); s.go((70,8)); p.run('up',20); p.run('a',5); p.run('',60); s.story(); p.run('up',40); p.run('',100); rises()
@leg
def polynesia():          # optional: pots at the lights on the island
    world(7); need(s.map==0x12b,'Polynesia')
    for y in (54,50,46,43,40,37,34,32,29,26,23,22):
        for k in range(6):
            if s.pos[1]<=y: break
            s.fight(lim=2500,only=lambda o:o['t'][1]>21); s.bad.clear(); s.go((7,y))
    need(s.pos[1]<23,'through the passage'); W=lambda:[o for o in s.objects() if 0x998400<=o['pc']<0x998500 and 0<o['t'][1]<22]
    for q,f in [((x,y),f) for y in (19,15,11,18,14,10) for x,f in ((13,'right'),(2,'left'))]:
        if not W(): break
        s.go(q); p.run(f,8); p.run('',4); p.run('a',6); p.run('',50); left=q[0]<8; s.heal(); x=3 if left else 12
        for i in range(120):
            w=W()
            if not w: break
            o=min(w,key=lambda o:abs(o['y']-16-s.px[1])); d=o['y']-20-s.px[1]
            if s.pos[0]!=x: s.go((x,s.pos[1]))
            if abs(d)<=7 and abs(o['x']-s.px[0])<100: break
            p.run('down' if d>0 else 'up',3)
        p.run('right' if left else 'left',2); p.run('a',6); p.run('',60)
    need(not W(),'the lights'); p.run('',120); s.story(); s.go((8,7)); p.run('up',60); p.run('',100); rises()
@leg
def hole():          # farewell to Elle, the Elder, down through the Hole: chapter 2
    def ask():
        s.go((20,10)); o=[o['a'] for o in s.objects() if o['pc']>>16==0x90]; need(o,'the Elder at the Hole'); s.talk(o[0])
        for _ in range(4): s.story(lim=3000); p.run('',90)
    world(8); need(s.map==0x127,'the Hole'); ask(); s.go((16,28))
    for _ in range(6):
        if s.map==3: break
        p.run('down',40)
    p.run('',60); s.story(); world(0); to(0x13); s.leave(to=0x14); s.story(); s.chat(); s.story(); to(10); crysta_out(); world(8); ask(); s.go((16,11)); p.run('down',60); p.run('',200)
    for _ in range(16): s.story(lim=3000); p.run('',100)
    need(s.map==0x128,'the surface')
def have(w): return any(w in x for x in s.got)
def explore(stop,skip,what,seen=()):          # through a dungeon by itself until something has happened
    s.near_door.clear(); s.seen=set(seen)|set(skip)
    for _ in range(4):
        if stop(): return
        s.dungeon(stop,skip=set(skip),T=1e9 if p.__class__ is Play else 150); s.bad.clear()
    need(stop(),what+', now in %x at %s'%(s.map,s.pos))
@leg
def ratree1():          # over the barren surface into the tree; the Ra Spear
    s.loot(); s.leave(to=2); s.story(); world(next(i for i,e in enumerate(exits(2)) if e[4]==0x46)); need(s.map==0x46,'Evegreen'); s.story(); to(0x12c); s.loot(); to(0x12f,0x12d); s.loot(); need(s.leave(k=3) is True and s.map==0x132,'the first hall'); s.story(); s.loot()
    for x in (19,18,20,19,21,18):          # up onto the platform
        if s.pos[1]<7 and 16<s.pos[0]<23: break
        s.fight(lim=3000); s.go((x,9)); p.run('up',8); p.run('up b',6); p.run('up',40); p.run('',20)
    s.bad.clear(); s.go((18,4)); p.run('up',8); p.run('',4); p.run('a',5); p.run('',60); s.story(); need(have('Ra Spear'),'the Ra Spear'); s.box('Weapon','Ra Spear'); s.pushed.discard((0x132,(18,3)))
@leg
def ratree2():          # two fish, the second hole, pods; the lily's Giant Leaves
    s.leave(to=0x12d); s.story(); to(0x12e); s.fight(lim=6000); s.loot(); to(0x131,0x137); s.aside(); s.go((56,48))
    for _ in range(4):
        if s.path((55,34)) is not None: break
        s.go((56,43)); s.fish()
    need(s.leave(k=1) is True and s.map==0x130,'north past the fish'); s.story(); s.go((55,28))
    for _ in range(16):
        if s.map!=0x130: break
        p.run('up',10)
    p.run('',150); s.story(); need(s.map==0x132,'down the second hole')
    explore(lambda:s.map==0x135 or have('Giant Leaves'),(2,0x46,0x140,0x12d,0x130,0x138),'the room with two fish')
    freed=0
    for _ in range(12):          # both fish, then north: 139, 13a, the lily in 13b
        if s.map==0x139 or have('Giant Leaves'): break
        s.story(); s.heal()
        if s.map!=0x135: s.leave(to=0x135); continue
        s.fish(9000); s.bad.clear()
        if s.map==0x135 and not freed and s.path((9,20)) is not None: s.go((9,20)); freed=s.flower(30000)          # it holds the lily's soul
        if freed or have('Giant Leaves'): s.leave(to=0x139)
        elif s.map==0x135: s.leave(to=0x134)
    explore(lambda:s.map==0x13b,(2,0x46,0x140,0x12d,0x130,0x138,0x134,0x135),"the lily's room"); s.story(); s.chat(); s.loot()
    explore(lambda:have('Giant Leaves'),(2,0x46,0x140,0x12d,0x130,0x138,0x134,0x135),"the lily's leaves"); s.story()
    TN.swim=True          # with the leaves he may stand in the water already, where the box does not open either
    for m in (0x13a,0x139,0x135): p.run('',120); s.story(); s.leave(to=m)          # (the box stays shut in the lily's rooms)
    for t in range(3):
        s.story(); p.run('',60); ok=s.box('Item','Leaves')
        if ok: break
    need(ok,'the leaves on'); TN.swim=True
@leg
def ratree3():          # swimming: the spring with the Ra Dewdrop, the LeafSuit
    TN.swim=True
    for m in (0x13a,0x139,0x135,0x134): s.story(); s.leave(to=m)          # straight back, past the fish
    explore(lambda:s.map==0x134,(2,0x46,0x140,0x12d,0x130),'back to the fork'); explore(lambda:have('Dewdrop') and have('LeafSuit') and s.map==0x132,(2,0x46,0x140,0x12d,0x130,0x135,0x139),'dewdrop and suit')
    s.box('Armor','LeafSuit')
@leg
def parasite():          # the Dewdrop against the poison; the boss; the plants return
    TN.swim=True; need(s.box('Item','Dewdrop'),'the Dewdrop in hand'); s.fight(lim=3000); s.go((40,7)); p.run('x',6); p.run('',90); s.story(); need(s.leave(to=0x140) is True,'to the Parasite')
    for _ in range(5): s.story(lim=1500); p.run('',60)
    need(s.map==0x140,'he breathes'); need(s.boss(0x8f8000,0x8f9000,60000,prefer=((0x8f8440,0x8f8500),)),'the Parasite')
    for _ in range(40):
        if s.map==0x47 and not s.busy(): break
        s.story(lim=3000); p.run('',100)
    need(s.map==0x47,'the green Evegreen')
@leg
def evegreen():          # the flowers, the Ra Tree's gift
    TN.swim=False; s.chat()
    for q in ((32,11),(32,10),(33,11),(31,11)):
        if have('Grass'): break
        if s.go(q)!='ok': continue
        p.run('up',20); p.run('',4); p.run('a',5); p.run('',60); s.story(); p.run('',60); s.story()
    need(have('Grass'),"the Ra Tree's pin"); s.leave(to=2); s.story(); need(s.map==2,'out into the green')
def worldto(m): world(next(i for i,e in enumerate(exits(2)) if e[4]==m)); need(s.map==m,'place %x'%m); p.run('',90); s.story()
@leg
def guiana():          # through the Guiana pass and north over the isthmus to GreCliff
    worldto(0x208); s.fight(lim=3000); s.loot(); need(s.leave(k=0) is True and s.map==2,'west of the pass'); s.story(); worldto(0x147)
def wear(m,room,what):          # open the box in room m: first away from the door and the enemies beaten, or they push him out
    for _ in range(5):
        if s.map!=m: s.leave(to=m); s.story()
        if s.map!=m: continue
        s.aside(); s.fight(lim=2500); s.story()
        if s.map==m and s.box(room,what): return
    need(False,'%s on'%what)
def via(*K):          # doors by their number and the room behind
    for k,m in K:
        src=s.map
        for t in range(9):
            if s.map==m: break
            if s.map!=src: s.leave(to=src); s.story()          # pushed back through a door
            if s.map!=src: continue
            if t%3==0: s.fight(lim=2500)
            if s.map==src: s.bad.clear(); s.leave(k=k); s.story()
        need(s.map==m,'to %x by door %d, now in %x at %s'%(m,k,s.map,s.pos))
@leg
def grecliff1():          # boulders that are monsters; swimming to the cave of the Rock Spear
    to(0x14e,0x14f); s.fight(lim=4000)
    for _ in range(4):
        s.blocks(); s.rocks()
        if s.path((5,29)) is not None: break
    via((0,0x147),(4,0x14f),(1,0x147),(3,0x14f)); wear(0x14f,'Item','Leaves'); TN.swim=True; via((4,0x151),(2,0x150),(0,0x14b),(3,0x158),(1,0x159)); s.aside(); s.fight(lim=3000); s.rocks(); via((0,0x157)); s.fight(lim=2500); s.rocks(); s.loot(); need(have('RocSpear'),'the Rock Spear')
    s.box('Weapon','Roc'); TN.rocspear=True; s.crush(); via((0,0x159),(1,0x158),(0,0x14b))
@leg
def grecliff2():          # through the dark boulders to the shaft; down its arms
    TN.swim=TN.rocspear=True; via((2,0x150),(2,0x152),(0,0x148),(4,0x149),(6,0x154))
    for i in range(6):
        if s.path((6,29)) is not None and not [b for b in s.boxes() if b[0]>14]: break
        s.go((19,9+i%2)); p.run('left',10); p.run('a',4); p.run('',30); s.bad.clear()
    via((0,0x149),(1,0x148))
    chute(0x15a,1,'left',lambda:s.map==0x148 and 60<s.pos[1]<72,'the left arm'); s.loot(); s.fight(lim=1500)
    chute(0x15a,2,'right',lambda:s.map==0x148 and s.pos[1]>80,'the bottom of the shaft')
@leg
def grecliff3():          # the bridge cave: four Quakers before they can shake; the flashing nest
    TN.swim=TN.rocspear=True; via((0,0x146),(0,0x145),(1,0x155),(1,0x156))
    need(s.storm((24,9),'left',190,(8,9)),'the first Quaker'); need(s.storm((2,17),'right',122,(10,17)),'the second Quaker'); need(s.storm((9,26),'right',222,(16,26)),'the third Quaker'); need(s.storm((14,34),'left',88,(3,34)),'the fourth Quaker')
    s.calm=True; s.go((22,41)); s.calm=False; via((0,0x145))
    for x in (16,15,17,14):
        if s.pos[1]<=30 or s.hop((x,32),'up'): break
    for x in (12,13,11,14):
        if s.pos[1]<=28 or s.hop((x,30),'up'): break
    s.go((8,25)); p.run('up',6); p.run('a',5); p.run('',60); s.story(); s.go((8,24)); p.run('a',5); p.run('',60); s.story(); need(have('Claws'),'the Sharp Claws'); TN.CLAWS=True
def chute(m,k,d,ok,what,tries=6):          # into a shaft by door k of this map; the direction held from the first moment decides which arm he falls into
    r0=p.run; home=s.map
    class In(Exception): pass
    def run(b='',n=1,*a,**q):
        r=r0(b,n,*a,**q)
        if s.map==m: raise In()
        return r
    for _ in range(tries):
        s.fight(lim=1500); s.bad.clear(); p.run=run
        try: s.leave(k=k)
        except In: pass
        finally: p.run=r0
        for _ in range(500):
            if s.map!=m: break
            p.run(d,6)
        p.run('',200); s.loaded(); s.bad.clear()
        if ok(): return
    need(ok(),what+', now %x %s'%(s.map,s.pos))
@leg
def grecliff4():          # with the claws up the walls: the summit, the peak with its shaft, the way to the Dark Twins
    TN.swim=TN.rocspear=TN.CLAWS=True; s.fight(lim=2000); s.loot()
    for q in ((19,8),(19,12),(16,17)): s.go(q); s.bad.clear()
    via((0,0x146),(1,0x148),(6,0x149),(4,0x152),(3,0x153)); need(s.travel(0x14a),'the peak'); s.loot(); chute(0x15b,1,'left',lambda:s.map==0x14b and s.path((46,37)) is not None,'the left arm'); via((4,0x14c),(1,0x14d))
@leg
def twins():          # the Dark Twins; the birds return
    need(s.ledge_boss(0x8f8f00,0x8f9f00),'the Dark Twins')
    for _ in range(40):
        if s.map==0x4c and not s.busy(): break
        s.story(lim=3000); p.run('',100)
    need(s.map==0x4c,'Sanctuar'); s.loaded()
def person(*box,tries=6):          # speak to whoever stands in this part of the room (x0,y0,x1,y1)
    x0,y0,x1,y1=box; n=s.map
    for _ in range(tries):
        c=[o for o in s.objects() if x0<=o['t'][0]<=x1 and y0<=o['t'][1]<=y1 and not o['f']&0x8400]
        for o in c:
            if s.talk(o['a']): s.story(); return True
            if s.map!=n: return True
        s.bad.clear(); p.run('',60)
    return False
def flight(*ms,lim=9000):          # a bird carries him: wait until he stands in one of these rooms
    t=p.f
    while p.f-t<lim and not(s.map in ms and not s.busy()): s.story(lim=1500); p.run('',60)
    need(s.map in ms,'the flight to %s'%[hex(m) for m in ms]); s.loaded(); s.story()
def stone(x,y):          # pick up a stone
    for d,(a,b) in {'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}.items():
        q=(x-a,y-b)
        if s.path(q) is None or s.go(q)!='ok': continue
        p.run(d,12); p.run('',3); p.run('a',6); p.run('',50); s.bad.clear()
        if s.kind(x,y)!=6: return True
    return False
def king():          # the king of the birds, on top of his pillar
    s.leave(to=0x4d) if s.map==0x4c else None; s.story(); need(s.map==0x4d,'the nest')
    if s.kind(35,28)==6 and stone(35,28): p.run('down',6); p.run('a',6); p.run('',50); s.bad.clear()
    need(s.go((35,9))=='ok','up the pillar'); need(person(34,2,38,7),'the king')
@leg
def sanctuar():          # the king sends him to the cave of the winds; a gull flies him there
    TN.CLAWS=TN.swim=TN.rocspear=True; king(); s.go((35,28)); need(person(33,32,37,34),'the gull'); flight(0x50)
@leg
def windvale():          # three stones into the chasm; back to the king: he may fly now
    TN.CLAWS=TN.swim=TN.rocspear=True; s.leave(k=0); s.story(); need(s.map==0x51,'the cave')
    for q in ((6,7),(12,7),(11,8)): need(stone(*q),'the stone at %s'%(q,)); s.go((8,6)); p.run('up',12); p.run('a',6); p.run('',150); s.story()
    s.leave(to=0x50); s.story(); need(person(2,6,6,10),'the gull'); flight(0x4c,0x4d); king()
@leg
def safarium():          # on the wind to the land of the animals: empty
    TN.CLAWS=TN.swim=TN.rocspear=True; s.go((35,28)); need(person(33,32,37,34),'the gull'); flight(0x53)
def storm_master(lim=60000,log=False):          # he opens his arms only for one who stands more than 48 pixels off; then in, one thrust, out again
    HP=lambda o:s.w(0x1102a+o['a']); t0=p.f; last=None; op=None; m=s.map
    while p.f-t0<lim and s.map==m:
        s.heal()
        if s.boxed(): s.text(); continue
        O=[o for o in s.objects() if 0x8f9300<=o['pc']<0x8f9590 or 0x8f9700<=o['pc']<0x8fa000 and o['f']&0x200 and not o['f']&0x8000]
        if not O: p.run('',6); continue
        o=min(O,key=lambda o:(o['pc']>=0x8f9590,abs(o['x']-128))); h=HP(o); opened=not o['f']&0x20
        if log and (h!=last or opened!=op): print(p.f-t0,'hp',h,'OPEN' if opened else 'shut',hex(o['pc'])[4:],(o['x'],o['y']),s.px,s.hp,flush=True)
        last=h; op=opened; hx,hy=s.px[0]+8,s.px[1]+16; dx,dy=o['x']-hx,o['y']-hy
        if opened:
            if abs(dx)>10: p.run(('right' if dx>0 else 'left')+(' up' if dy<-44 else ''),2)
            elif dy<-46: p.run('up',2)
            elif dy>-14: p.run('down',3)
            else: s.hit(o)
        else:          # stand off, to the side
            gx,gy=(196 if hx>=128 else 60),196; b=('right' if gx-hx>6 else 'left' if gx-hx<-6 else '')+' '+('down' if gy-hy>6 else 'up' if gy-hy<-6 else '')
            p.run(b.strip(),2)
    return s.map!=m
def storm_head(lim=60000,log=False):          # the flying head: under it, a thrust when it swoops, a jump and a thrust when it is a little higher
    t0=p.f; last=None; m=s.map; gone=0
    while p.f-t0<lim and s.map==m and gone<60:
        s.heal()
        if s.boxed(): s.text(); continue
        O=[o for o in s.objects() if 0x8f9950<=o['pc']<0x8f9d00 and s.w(0x1102a+o['a'])>0]
        if not O: gone+=1; p.run('',6); continue
        gone=0; o=O[0]; h=s.w(0x1102a+o['a'])
        if log and h!=last: print(p.f-t0,'hp',h,hex(o['pc'])[4:],(o['x'],o['y']),hex(o['f']),s.px,s.hp,flush=True)
        last=h; hx,hy=s.px[0]+8,s.px[1]+16; dx,dy=o['x']-hx,o['y']-hy
        if abs(dx)<26 and -56<dy<30 or abs(dy)<20 and abs(dx)<46: s.hit(o)
        elif abs(dx)<26 and -104<dy<=-56: p.run('up',2); p.run('up b',5); p.run('up',5); p.run('up a',4); p.run('',22)
        else:
            gy=184; b=('right' if dx>8 and hx<200 else 'left' if dx<-8 and hx>56 else '')+' '+('down' if gy-hy>6 else 'up' if gy-hy<-6 else ''); p.run(b.strip(),2)
    return s.map!=m or gone>=60
def near(m,x,y,d=3): return lambda P:s.map==m and any((x+a,y+b) in P for a in range(-d,d+1) for b in range(-d,d+1))
def soul(n,m,x,y,**k):          # the monster that carries soul n: room, place
    if s.flag(n): return
    for _ in range(3):
        s.seek(lambda P:s.flag(n) or near(m,x,y)(P),to=m,frames=90000,**k); s.reap(); s.story()
        if s.flag(n): return
        s.fight(lim=4000)
    need(s.flag(n),'soul %x in %x'%(n,m))
def altar(m,**k):
    need(s.seek(lambda P:s.map==m,to=m,frames=90000,**k),'the altar %x'%m)
    for _ in range(6): p.run('',100); s.story()
    s.leave(k=0); s.story(); s.WEB.clear()
def stumps(d):          # room 167: one stump into the river, over it, the other out of the way
    need(s.seek(near(0x167,37,43,1) if d=='right' else near(0x167,54,45,1),to=0x167,frames=90000),'the stumps'); s.go((37,43) if d=='right' else (47,43)); s.story()
    for _ in range(6): p.run(d,50)
    p.run('',30); s.story(); s.WEB.clear(); need((s.pos[0]>42)==(d=='right'),'over the stumps')
@leg
def zue1():          # the jungle: four souls, then the first altar gives rain
    TN.CLAWS=TN.swim=TN.rocspear=True; s.leave(k=0); s.story(); world(40); need(s.map==0x15e,'Zue'); s.WEB.clear()
    soul(0x707,0x161,6,55); soul(0x708,0x162,22,37); soul(0x709,0x163,52,42); soul(0x70a,0x164,57,21); altar(0x16c)
def gust():          # room 167: a frog that is struck blows back; the gust carries him into the weak wall, and it falls (flag 2BC)
    if s.flag(0x2bc): return
    guarded(); t=p.f
    while p.f-t<20000 and s.map==0x167 and not s.flag(0x2bc):
        if s.boxed(): s.text(); continue
        s.bad.clear(); o=next((o for o in s.objects() if 0x8e8000<=o['pc']<0x8e9000 and o['f']&0x200 and 36<=o['t'][0]<=46 and 9<=o['t'][1]<=18),None)
        if not o:
            if s.go((41,15))!='ok': break
            p.run('',10); continue
        dx,dy=o['x']-s.w(0x1000),o['y']-s.w(0x1002)
        if -52<=dx<=-20 and abs(dy)<12 and 14<=s.pos[1]<=16:          # he stands to its right, in line with the wall
            s.hit(o); p.run('',90); continue
        w=s.path((o['t'][0]+2,min(16,max(14,o['t'][1]))))
        if w: s.step(w[0])
        else: p.run('',6)
    p.run('',60); s.story(); guarded(False); s.WEB.clear(); need(s.flag(0x2bc),'the weak wall')
@leg
def zue2():
    TN.CLAWS=TN.swim=TN.rocspear=True
    soul(0x70b,0x165,6,61); need(way(0x165,0x167),'the frog'); gust(); soul(0x70c,0x166,9,9); soul(0x70e,0x167,19,41); soul(0x70d,0x167,40,12); altar(0x16d)
@leg
def zue3():          # over the stumps to the eastern bank and back
    TN.CLAWS=TN.swim=TN.rocspear=True
    soul(0x70f,0x168,11,3); stumps('right'); s.reap(); s.fight(lim=2500); need(s.leave(k=4) is True,'the eastern bank'); s.story()
    soul(0x710,0x168,51,6,shun=(2,0x167)); soul(0x711,0x16a,52,23,shun=(2,0x167)); soul(0x712,0x16b,46,54,shun=(2,0x167)); stumps('left'); altar(0x16e)
@leg
def zue4():          # down the river to the Storm Master
    TN.CLAWS=TN.swim=TN.rocspear=True; stumps('right'); need(s.leave(k=4) is True,'the eastern bank'); s.story()
    need(s.seek(lambda P:s.map==0x16f,to=0x16f,shun=(2,0x167),frames=90000),'the fourth altar'); p.save('altar4')
    s.go((8,8)); p.run('up',60); s.story(lim=1500); need(storm_master(),'the Storm Master'); p.run('',100); need(storm_head(),'his head')
    for _ in range(50):
        if s.map==0x53 and not s.busy(): break
        s.story(lim=3000); p.run('',100)
    need(s.map==0x53,'Safarium, alive again'); s.loaded()
LIA=[None]
def LI():          # by his script; while he leaps he runs a common one, then by his place in the list
    o=next((o for o in s.objects() if 0x90bd30<=o["pc"]<0x90cf00 and not o["f"]&0x8000),None)
    if o: LIA[0]=o["a"]; return o
    return next((o for o in s.objects() if o["a"]==LIA[0] and o["pc"]>>16 in(0x80,0x85,0x8c,0x90)),None)
def escort(until,lim=20000,log=False):          # beside Liem: monsters first; where he stands still, speak to him; where he has gone, go after him
    t0=p.f; last=None; still=0; m=s.map; spoken=None; lastf=p.f
    while p.f-t0<lim and s.map==m and not until():
        s.heal()
        if s.boxed(): s.story(); still=0; continue
        o=LI()
        if not o:
            miss=miss+1 if "miss" in dir() else 1; p.run("",6)
            if miss>60: return "gone"
            continue
        miss=0
        if log and (o['t'],o['pc'])!=last and p.f-lastf>240: print(p.f-t0,o['t'],hex(o['pc'])[4:],'he',s.pos,flush=True); lastf=p.f
        still=0 if last and o['t']!=last[0] else still+1; last=(o['t'],o['pc'])
        F=[z for z in s.foes() if abs(z['x']-o['x'])<220 and abs(z['y']-o['y'])<180]
        if F: s.fight(lim=900,only=lambda z:abs(z['x']-o['x'])<260 and abs(z['y']-o['y'])<220); still=0; continue
        if still>25:
            if log: print(p.f-t0,'he stands at',o['t'],hex(o['pc'])[4:],'Ark',s.pos,flush=True)
            r=s.talk(o['a']); s.story(); still=0
            if spoken==o['t']: return 'stands'
            spoken=o['t']; continue
        d=abs(o['t'][0]-s.pos[0])+abs(o['t'][1]-s.pos[1])
        if d>7:
            R=s.tree(); q=min(R,key=lambda q:abs(abs(q[0]-o['t'][0])+abs(q[1]-o['t'][1])-3)); w=s.path(q)
            if w: s.step(w[0]) if s.step else 0
            else: p.run('',4)
        else: p.run('',4)
    return 'map %x'%s.map if s.map!=m else 'until' if until() else 'time'
def lurkers(r=3):          # monsters in hiding: walk up to each until it comes out, and beat it
    n=0
    for a,t in [(o['a'],o['t']) for o in s.objects() if o['f']&0x200 and o['f']&0x8000 and o['pc']>>16 in(0x8e,0x98,0x99)]:
        R=s.tree(); 
        if not R: continue
        q=min(R,key=lambda q:abs(q[0]-t[0])+abs(q[1]-t[1])); s.go(q); 
        for _ in range(12):
            s.heal(); p.run('',10); F=[z for z in s.foes() if abs(z['t'][0]-s.pos[0])<9 and abs(z['t'][1]-s.pos[1])<8]
            if F: s.fight(lim=1500); n+=1; break
        o=next((o for o in s.objects() if o['a']==a),None)
    return n
def send(at,place,lim=9000):          # speak to Liem (standing near `at`), then wait at a place out of his way until he has left the room
    for _ in range(4):
        s.go(at); o=LI()
        if o: s.talk(o['a']); s.story()
        s.go(place); f=p.f; m=s.map; gone=0
        while p.f-f<lim and s.map==m:
            s.heal()
            if s.boxed():
                w=s.words(); s.story()
                if 'caught' in w: break
                continue
            p.run('',6); o=LI(); gone=0 if o else gone+1
            if gone>30: return True
    return False
def bridge(lag=24):          # room 216: right behind Liem, the stones fall behind him
    s.go((34,20)); f=p.f
    while p.f-f<3000 and not s.boxed(): p.run('',4)
    s.story(); t=p.f
    while p.f-t<900 and s.map==0x216 and s.px[0]<49*16:
        o=LI(); x=s.px[0]
        if s.boxed() or s.px[1]>21*16+8: return False
        p.run('right'+(' up' if s.px[1]>19*16+2 else '') if not o or o['x']-x>lag else '',1)
    return s.px[0]>=49*16-2
DOLL=lambda:next((o for o in s.objects() if 0x90d130<=o['pc']<0x90d900 and o['y']<112 and o['f']&0x200),None)
def doll(lim=20000,log=False):          # pick up the stone below Liem, stand under the doll, leap and throw
    t0=p.f; m=s.map; h=None
    while p.f-t0<lim and s.map==m:
        s.heal()
        if s.boxed(): s.story(); continue
        o=DOLL()
        if not o: p.run('',10); h=-1; continue
        z=s.w(0x1102a+o['a'])
        if z!=h and log: print(p.f-t0,'doll',hex(o['pc'])[4:],(o['x'],o['y']),hex(o['f']),'health',z,s.px,s.hp,flush=True)
        h=z; st=[(x,y) for y in (8,9,10,11) for x in range(1,13) if s.kind(x,y)==6 and any((x+a,y+b) in s.reach() for a,b in ((1,0),(-1,0),(0,1),(0,-1)))]
        if not st: p.run('',8); continue
        if not stone(*st[0]): s.bad.clear(); p.run('',10); continue
        o=DOLL()
        if not o: continue
        x=max(1,min(10,(o['x'])>>4)); s.go((x,9)); p.run('up',6); p.run('up b',7); p.run('up',7); p.run('up a',5); p.run('',50)
    return s.map!=m
def den():          # through the lions' cave to King Neo
    s.leave(to=0x55); s.story(); p.run('',120); s.story()
    for _ in range(8):
        if s.map!=0x55: break
        s.bad.clear(); s.go((23,5)); p.run('up',150); s.story()
    p.run('',90); s.loaded(); s.story(); need(s.map==0x56,'past the guards'); s.leave(k=1); s.story(); need(s.map==0x54,'King Neo')
def after(k,m):          # where Liem has gone
    for _ in range(4):
        if s.map==m: break
        s.bad.clear(); s.leave(k=k); s.story()
    need(s.map==m,'after Liem to %x, now in %x at %s'%(m,s.map,s.pos))
@leg
def lions():          # the den: Neo's wife is afraid for her son
    TN.CLAWS=TN.swim=TN.rocspear=True; den(); s.chat()
    for m in (0x56,0x55,0x53,2): s.leave(to=m); s.story()
    need(s.map==2,'out of the den'); world(41); need(s.map==0x212,'the canyon')
@leg
def canyon1():          # down, save Liem from two monsters, up over the boulder
    TN.CLAWS=TN.swim=TN.rocspear=True; s.leave(k=1)
    for q in ((2,154),(2,152),(2,155),(2,154)):
        if s.map!=0x212: break
        s.bad.clear(); s.go(q); p.run('left',60)
    p.run('',90); s.loaded(); s.story(); need(s.map==0x213,'the bottom'); s.go((52,40)); s.fight(lim=6000); s.fight(lim=3000); s.story()
    for _ in range(5):
        s.go((48,37)); o=LI()
        if o and s.talk(o['a']): break
    s.story(); escort(lambda:False,24000); s.fight(lim=2500); need(s.go((23,7))=='ok','behind the boulder'); p.run('right',180); p.run('',60); s.story(); escort(lambda:False,6000); after(1,0x214)
@leg
def canyon2():          # out of his way past the burrowers; the maze of rocks: right
    TN.CLAWS=TN.swim=TN.rocspear=True; lurkers(); need(send((34,15),(12,4)),'Liem past the burrowers'); after(1,0x215)
    lurkers(); r=escort(lambda:False,30000); need(r=='gone','Liem through the maze: %s'%r); after(1,0x216)
@leg
def canyon3():          # the falling bridge, the race up the cliff
    TN.CLAWS=TN.swim=TN.rocspear=True; s.fight(lim=6000,only=lambda o:o['t'][0]<36); s.story(); s.fight(lim=3000,only=lambda o:o['t'][0]<36); s.story(); need(bridge(),'over the bridge'); escort(lambda:False,3500); after(1,0x217)
    for _ in range(8):
        o=LI()
        if not o: p.run('',30); continue
        for q in ((o['t'][0]-1,o['t'][1]),(o['t'][0],o['t'][1]-1),(o['t'][0]-2,o['t'][1])):
            if s.go(q)=='ok': break
        dx=o['x']-s.px[0]-8; p.run('right' if abs(dx)>8 else 'down',4); p.run('',3); p.run('a',4); p.run('',60)
        if s.boxed(): s.story(); break
    r=escort(lambda:False,9000); need(r=='gone','the race: %s'%r); after(1,0x218); r=escort(lambda:False,5000); need(r=='gone','Liem ahead: %s'%r); after(1,0x219)
@leg
def muddoll():          # stones from Liem, leap and throw; the trap; the Starstone; Neo's thanks
    TN.CLAWS=TN.swim=TN.rocspear=True; s.go((10,10)); s.story(lim=1500); T=p.f
    while p.f-T<40000 and any(0x90d130<=o['pc']<0x90d2c0 and o['y']<112 for o in s.objects()): doll(4000)
    for _ in range(20):
        if s.boxed(): s.story(); continue
        p.run('up',30)
        if s.map!=0x219: break
    for _ in range(90):
        s.story(lim=2000); p.run('',100)
        if s.map==0x53 and not s.busy(): break
        if s.map==0x21a:
            for o in [o for o in s.objects() if o['pc']>>8==0x90d8 and not o['f']&0x8400][:1]: s.talk(o['a'])
    need(s.map==0x53,'back in Safarium'); s.loaded(); den(); s.chat(); need(have('Fang'),"Neo's Fang")
def fine(k,tries=8):          # over the world map with a grid of 8 pixels: finds gaps between mountains that the coarse one misses
    e=exits(2)[k]; W={}
    for _ in range(tries):
        r=s.trek((e[0]*16+8,e[1]*16+8),wall=W,cell=8)
        if r is not None or s.map!=2: break
    for b in ('up','right','left','down','up'):
        if s.map!=2: break
        p.run(b,30); p.run('',60)
    need(s.map!=2,'over the world map to %s'%(e[:2],)); s.loaded(); s.story()
@leg
def indus():          # the Neo Fang in hand; the rhinos are a bridge over the Indus; on to Eklemata
    TN.CLAWS=TN.swim=TN.rocspear=True
    for m in (0x56,0x55,0x53): s.leave(to=m); s.story()
    s.box('Weapon','Fang'); s.leave(to=2); s.story(); p.run('down',40); p.run('',4); fine(19); need(s.map in(0x38c,0x38d),'the Indus'); s.leave(k=1); s.story(); need(s.map==2,'over the river'); fine(42); need(s.map==0x172,'Eklemata')
def ramp1(px,row):          # Eklemata, room 17f: from below up the ice ramp at a run, through the wall
    c=(px+8)>>4
    for x in (c-1,c):          # blocks of ice in the way
        for y in [*range(18,26),*range(30,row+1)]:
            if s.kind(x,y)==6 and stone(x,y): p.run('down',8); p.run('a',6); p.run('',50); s.bad.clear()
    if s.go((c,row))!='ok': return False
    for _ in range(24):
        e=s.px[0]-px
        if abs(e)<=1: break
        p.run('left' if e>0 else 'right',1)
    s.heal(); p.run('',8); p.run('up',3); p.run('',3); y0=s.px[1]; low=y0
    for _ in range(400):
        p.run('up',1); y=s.px[1]; low=min(low,y)
        if y<18*16: break
    p.run('',120); s.story(); return low
def ramp(px,row=34,tries=6):
    for i in range(tries):
        s.fight(lim=2500,only=lambda o:abs(o['t'][0]-(px>>4))<14 and 24<o['t'][1]<48); s.bad.clear(); r=ramp1(px,row)
        if r and s.pos[1]<20: return True
    return False
@leg
def eklemata1():          # the cave: up two ramps of ice at a run; the suit, the healing leaf
    TN.CLAWS=TN.swim=TN.rocspear=True; s.leave(k=1); s.story(); need(s.map==0x189,'up the vine'); s.WEB.clear()
    need(s.seek(lambda P:s.map==0x17f and (39,48) in P,to=0x17f,shun=(2,0x172),frames=90000),'the cave'); need(s.go((39,48))=='ok','the block'); need(stone(39,49),'the block of ice'); p.run('up',8); p.run('',3); p.run('a',6); p.run('',60); s.bad.clear()
    need(ramp(136,row=33),'the left ramp'); s.bad.clear(); s.loot(); need(have('Ice Suit'),'the Ice Suit'); s.box('Armor','Ice'); need(ramp(376),'the right ramp'); s.bad.clear(); s.leave(k=1); s.story(); need(s.map==0x180,'the next floor')
    s.fight(lim=2500); s.leave(k=0); s.story(); need(s.map==0x18a,'the ledge outside'); s.chat(); need(have('Snowgrass'),'the leaf'); s.box('Item','Snow')
@leg
def eklemata2():          # the yeti in the hot spring; he throws Ark over the river
    TN.CLAWS=TN.swim=TN.rocspear=True; s.WEB.clear(); need(s.seek(lambda P:s.map==0x18a and (7,10) in P,to=0x18a,shun=(2,0x172,0x173),frames=120000),'the spring')
    for _ in range(4):
        s.go((7,10)); p.run('right',16); p.run('',3); p.run('x',6); p.run('',40); w=s.words() if s.boxed() else ''; s.story(); p.run('',150); s.story()
        if 'threw' in w: break
    for _ in range(8): p.run('',60); s.story()
    s.leave(k=3); s.story(); need(s.map==0x173,'the broken bridge')
    for _ in range(4): p.run('',60); s.story()
    for _ in range(4):
        s.chat()
        for _ in range(12): p.run('',60); s.story()
        if s.pos[1]<14: break
    need(s.pos[1]<14,'over the river')
def clearing(tries=6):          # stones in the way: lift one with ground behind it that he cannot reach yet
    for _ in range(tries):
        P=set(s.tree()); c=None
        for x,y in P:
            for a,b in ((0,1),(0,-1),(1,0),(-1,0)):
                t,z=(x+a,y+b),(x+2*a,y+2*b)
                if s.kind(*t)==6 and s.kind(*z) in(0,8) and z not in P:
                    v=abs(x-s.pos[0])+abs(y-s.pos[1])
                    if c is None or v<c[0]: c=(v,(x,y),t,{(0,1):'down',(0,-1):'up',(1,0):'right',(-1,0):'left'}[a,b])
        if not c: return False
        _,q,t,d=c; s.go(q); s.heal(); p.run(d,12); p.run('',3); p.run('a',6); p.run('',50)
        if s.kind(*t)==6: s.bad.clear(); clearing.no=getattr(clearing,'no',set())|{(s.map,t)}; return False
        u={'down':'up','up':'down','left':'right','right':'left'}[d]; p.run(u,8); p.run('a',6); p.run('',50); s.bad.clear()
        if len(s.tree())>len(P)+8: return True
    return False
def sweep(T=1e9):          # walk through the room so that the sleepers wake; beat what comes
    import time; t0=time.time(); m=s.map; P=s.tree(); C={(x//5,y//5):(x,y) for x,y in P if x%5==2 and y%5==2 or 1}; Q=list(C.values()); n=0
    while Q and s.map==m and time.time()-t0<T:
        q=min(Q,key=lambda q:abs(q[0]-s.pos[0])+abs(q[1]-s.pos[1])); Q.remove(q); s.go(q); s.heal()
        if s.boxed(): s.story()
        c=len(s.foes())
        if c: s.fight(lim=2500); n+=max(0,c-len(s.foes()))
    return n
def train(want,k=0,T=300,frames=400000):      # back and forth between two rooms until the level is reached, all by fighting
    import time; t0=time.time(); f=p.f; LV=lambda:int(p.ram[0x656]); XP=lambda:s.w(0x690)|int(p.ram[0x692])<<16; last=LV(); x=XP(); n=0
    while LV()<want and time.time()-t0<patient(T) and p.f-f<frames:
        n+=sweep(); s.story(); s.bad.clear()
        if LV()!=last: last=LV(); print('  LEVEL',last,'exp',XP(),'beaten',n,p.f-f,int(time.time()-t0),'s',flush=True)
        if s.leave(k=k) is not True: print('  door?',hex(s.map),s.pos)
        s.story()
    return LV()>=want
def darkmorph(frames=30000,box=(56,96,184,168)):
    m=s.map; T=p.f; last=None; x0,y0,x1,y1=box; gone=0; seen={}
    while p.f-T<frames and s.map==m:
        s.heal(); x,y=s.px
        if s.boxed(): s.text(); continue
        A=[o for o in s.objects() if 0x8fa000<=o['pc']<0x8fc000 and not o['f']&0x8000]; F=[o for o in A if o['f']&0x200 and not o['f']&0x20 and o['pc']>>4 not in(0x8fb09,0x8fb07)]
        for o in A: k=(hex(o['pc'])[2:],hex(o['f'])); seen[k]=seen.get(k,0)+1
        h=[s.w(0x1102a+o['a']) for o in F]
        if h!=last: print('  hp',h,(x,y),[(hex(o['pc'])[2:],o['x'],o['y']) for o in F],p.f-T,flush=True); last=h
        gone=0 if A else gone+1
        if gone>500: break
        hx,hy=x+8,y+16; c=[o for o in F if abs(o['x']-hx)<46 and abs(o['y']-hy)<18 or abs(o['y']-hy)<46 and abs(o['x']-hx)<18]
        if c: s.hit(min(c,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy))); continue
        if F: o=min(F,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy)); tx,ty=o['x']-8,o['y']-16
        else: tx,ty=x0,y1
        i='right' if x<min(tx,x1)-8 else 'left' if x>max(tx,x0)+8 else ''; j='down' if y<min(ty,y1)-8 else 'up' if y>max(ty,y0)+8 else ''
        p.run((i+' '+j).strip(),3)
    print('SEEN',sorted(seen.items(),key=lambda t:-t[1])[:14]); return s.map!=m or gone>500
def morph2(frames=60000):       # the winged form: only blows at a run count; between them he is a swarm of bats nobody can hurt
    m=s.map; T=p.f; last=None; gone=0; stay=(104,136,112,144)
    while p.f-T<frames and s.map==m:
        s.heal(); x,y=s.px
        if s.boxed(): s.text(); continue
        A=[o for o in s.objects() if 0x8fb400<=o['pc']<0x8fc000]; F=[o for o in A if 0x8fb4e0<=o['pc']<0x8fb5f0 and not o['f']&0x8020 and o['f']&0x200]
        gone=0 if [o for o in A if o['pc']>>8 in(0x8fb4,0x8fb5,0x8fb7)] else gone+1
        if gone>300: return True
        if not F: 
            a,b,c,d=stay; i=('right' if x<a else 'left' if x>b else '')+' '+('down' if y<c else 'up' if y>d else ''); p.run(i.strip(),3); continue
        o=F[0]; h=s.w(0x1102a+o['a']); 
        if h!=last: print('  winged',h,p.f-T,flush=True); last=h
        dx,dy=o['x']-x-8,o['y']-y-16
        if abs(dx)<14 or abs(dy)<14:
            d=('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up'); r=max(abs(dx),abs(dy))
            p.run(d,3); p.run('',3); p.run(d,max(4,min(14,(r-36)//3))); p.run(d+' a',4); p.run(d,10); p.run('',4); continue
        p.run((('right' if dx>0 else 'left') if abs(dx)<abs(dy) else ('down' if dy>0 else 'up')),3)
    return s.map!=m
@leg
def eklemata3():          # over the slope into the avalanche; the night with the mountain goat
    TN.CLAWS=TN.swim=TN.rocspear=True; s.WEB.clear(); s.seek(lambda P:s.map==0x178,to=0x178,shun=(2,0x172,0x18a),frames=70000); need(s.map==0x178,'the slope')
    for _ in range(40):
        if s.map!=0x178: break
        s.story(lim=600); p.run('down',40); s.heal()
    need(s.map==0x187,'the ice cave')
    for i in range(25):
        s.story(lim=3000); p.run('',80)
        if not s.busy() and not s.boxed() and i>4: break
    s.loaded(); t=p.f; i=0
    while p.f-t<40000:          # speak to both until she has broken the ice
        s.bad.clear(); s.leave(k=0)
        if s.map!=0x187: break
        for lo,hi in ((0x90e600,0x90f000),(0x90f000,0x90f100)):
            o=next((o for o in s.objects() if lo<=o['pc']<hi and not o['f']&0x8400),None)
            if o: s.talk(o['a']); s.story()
            for _ in range(6): p.run('',60); s.story()
        s.bad.clear()
    s.story(); need(s.map==0x188,'the foot of the cliff'); s.chat()
    for _ in range(5): p.run('',60); s.story()
@leg
def eklemata4():          # up the cliff, over the filled lake, through the caves, down the holes
    TN.CLAWS=TN.swim=TN.rocspear=True; s.WEB.clear(); s.leave(k=1); s.story(); need(s.map==0x175,'up the cliff')
    for _ in range(4):
        s.go((47,45)); p.run('down',90); p.run('',60)
        if s.map!=0x175: break
    s.loaded(); s.story(); need(s.map==0x174,'the filled lake')
    need(s.seek(lambda P:s.map==0x184,to=0x184,shun=(2,0x172,0x176,0x177,0x178,0x187,0x188,0x175),frames=90000),'the hole'); s.go((4,23)); p.run('down',60)
    p.run('',150); s.loaded(); s.story(); need(s.map==0x185,'down the hole'); s.leave(k=0); s.story(); need(s.map==0x186,'the lower cave')
@leg
def darkmorph_():          # level 15 for the winged form's defence, then the boss
    TN.CLAWS=TN.swim=TN.rocspear=True; need(train(15,T=1e9),'level 15')
    for _ in range(3):
        if s.map==0x185: s.leave(k=0); s.story()
        clearing(); s.bad.clear(); s.leave(k=1); s.story()
        if s.map==0x179: break
    need(s.map==0x179,'outside'); s.fight(lim=1500); s.leave(k=5); s.story(); need(s.map==0x18b,'the peak')
    darkmorph(); need(morph2(),'the winged form')
def tour(rooms=(),shun=(2,),lim=60000,stop=None):          # through all rooms of a town from here, speak to everybody; returns {map:[who]}
    t=p.f; done={}; todo=[s.map]
    def talkall():
        m=s.map; s.story(); n=s.chat(); s.story(); s.loot(); done[m]=done.get(m,0)+1; print('TOUR',hex(m),'spoke',n,'pos',s.pos,[(i,e[:4],hex(e[4])) for i,e in enumerate(exits(m))][:9],sorted(s.got)[-3:],flush=True)
    talkall(); stack=[s.map]; dead=set()
    while p.f-t<lim and not(stop and stop()):
        E_=[(i,e[4]) for i,e in enumerate(exits(s.map)) if e[4] not in done and e[4] not in shun and (s.map,i) not in dead]
        if E_:
            i,m=E_[0]; h=s.map; s.bad.clear(); r=s.leave(k=i); s.story()
            if s.map==h: dead.add((h,i)); continue
            if s.map not in done: stack.append(s.map); talkall()
            continue
        if len(stack)<2: break
        stack.pop(); h=s.map; s.bad.clear(); s.leave(to=stack[-1]); s.story()
        if s.map!=stack[-1]: print('TOUR lost',hex(h),hex(s.map),[hex(q) for q in stack]); stack.append(s.map) if s.map in done else None
        if s.map==h: break
    return done
def girl(lim=4000,log=False):          # the Gobi: Meilin runs away; she must not leave the picture, or the way to Louran stays shut
    t=p.f; m=s.map; gone=0; dash=None; n=0
    while p.f-t<lim and s.map==m and not s.flag(0x55):
        if s.boxed(): s.text(); dash=None; continue
        o=next((o for o in s.objects() if 0x89b580<=o['pc']<0x89b63c),None)
        if not o:
            p.run('',3); gone+=1
            if gone>200: break
            continue
        x,y=s.px; dx,dy=o['x']-x-8,o['y']-y-16; n+=1
        if log and n%8==1: print('  she',(o['x'],o['y']),hex(o['pc']),hex(o['f']),'he',(x,y),p.f-t)
        if s.busy() if False else False: pass
        d=('left' if dx<0 else 'right') if abs(dx)>abs(dy) else ('up' if dy<0 else 'down')
        if max(abs(dx),abs(dy))<28: p.run('',2); dash=None; continue
        if d!=dash: p.run(d,2); p.run('',2); dash=d          # at a run
        p.run(d,3)
    return bool(s.flag(0x55))
def runto(tx,ty,n=2600,near=2):          # at a run: straight stretches, one axis after the other
    t=p.f; m=s.map
    while p.f-t<n and s.map==m:
        x,y=s.pos; dx,dy=tx-x,ty-y
        if abs(dx)<=near and abs(dy)<=near: return True
        if s.boxed(): s.story()
        d=('left' if dx<0 else 'right') if abs(dx)>=abs(dy) else ('up' if dy<0 else 'down'); k=max(abs(dx),abs(dy)); p.run(d,3); p.run('',3); q=s.px; p.run(d,8); go_=0
        while go_<k*8 and s.map==m and not s.boxed():
            z=s.px; p.run(d,6); go_+=6
            if s.px==z: p.run({'left':'up','right':'down','up':'right','down':'left'}[d],14); break
            x,y=s.pos
            if (abs(tx-x) if d in('left','right') else abs(ty-y))<=1: break
    return False
def rt(*ms):          # through these rooms, one after the other
    for m in ms:
        for _ in range(3):
            s.bad.clear(); s.leave(to=m); s.story()
            if s.map==m: break
        need(s.map==m,'the way to room %x'%m)
@leg
def lhasa():          # chapter 3: awake after three years; Kumari, Meihou at the gate, Kumari again
    TN.CLAWS=TN.swim=TN.rocspear=True
    for _ in range(300):
        s.story(lim=2500); p.run('',40)
        if s.map==0x7e and not s.busy() and not s.boxed(): break
    need(s.map==0x7e,'awake in Lhasa'); s.loaded()
    for b in ('down','right'): p.run(b,20); p.run('',20); s.story()
    rt(0x7f,0x82,0x84); s.chat(); s.story(); need(have('Bone'),"Kumari's pin"); rt(0x82,0x83,0x79); s.chat(); s.story(); rt(0x83,0x82,0x84); s.chat(); s.story(); rt(0x82,0x83,0x79,2)
@leg
def gobi():          # over the mountains; the sandstorm; at a run after the girl, she shows the way to Louran
    TN.CLAWS=TN.swim=TN.rocspear=True
    p.run('down',50); p.run('',4); e=exits(2)[23]; W={}; s.story=lambda *a,**k:None
    try:
        for _ in range(6):
            if s.trek((e[0]*16+8,e[1]*16+8),wall=W,cell=8) is not None or s.map!=2: break
        need(s.map==0x207,'the Gobi'); need(girl(),'after the girl')
    finally: del s.story
    t=p.f
    while p.f-t<3000 and s.map==0x207:
        x,y=s.pos; q=s.px; p.run((('left' if x>9 else '')+' '+('up' if y>0 else '')).strip() or 'up',4); s.story() if s.boxed() else 0
        if s.px==q: p.run('left',20)
    p.run('',60); s.loaded(); s.story(); need(s.map==0x61,'Louran')
@leg
def louran1():          # by day: Temjin takes his gold with him; Meilin will not see him; the bed at the inn
    TN.CLAWS=TN.swim=TN.rocspear=True
    s.leave(k=1); s.story(); rt(0x68); s.chat(); s.story(); rt(0x67,0x66); s.chat(); s.leave(k=0); s.story(); rt(0x6b); s.chat(); rt(0x6c); s.loot(); rt(0x6b,0x6a,0x6d)
    for o in s.folk()[:3]: s.talk(o['a']); s.story()
    rt(0x6a,0x6b); s.chat(); rt(0x60,0x66,0x67,0x68,0x60); s.leave(k=1); s.story(); need(s.map==0x61,'the square'); s.leave(k=0); s.story(); rt(0x63); s.chat(); s.story(); rt(0x62); s.chat(); s.story()
    for _ in range(4):
        for q,d in (((10,39),'up'),((11,38),'left')):
            if s.map!=0x62 or s.busy(): break
            s.go(q); p.run(d,50); p.run(d+' b',20); p.run(d,40)
        if s.map!=0x62 or s.busy(): break
    for _ in range(60):
        s.story(lim=2000); p.run('',50)
        if s.map!=0x62 and not s.busy() and not s.boxed(): break
    s.loaded(); s.story(); need(s.map==0x1aa,'the night at the inn')
def way(*ms,lim=60000,log=True):          # through these rooms in order, also after being pushed back: from wherever he is on the list, on to the next
    t=p.f; i=0; miss={}
    while p.f-t<lim:
        if s.map in ms: i=max([j for j,m in enumerate(ms) if m==s.map and j<=i+1] or [i])
        if i==len(ms)-1 and s.map==ms[-1]: return True
        if s.map not in ms: return False
        h=s.map; to=ms[i+1]; s.bad.clear(); s.leave(to=to); p.run('',30); s.loaded(); s.story()
        if s.map==to: i+=1; continue
        if s.map==h:
            miss[h]=miss.get(h,0)+1; s.fight(lim=1500); s.story()
            if miss[h]%2==0 and s.map==h: clearing()
            if miss[h]>7: return False
    return False
def push(q,d,n=14,to=None):          # a table or a crate: from q in direction d, n pushes or until he stands at `to`
    r=s.go(q); i=0
    while i<n and s.pos!=to: p.run(d,8); i+=1
    p.run('',12); s.bad.clear(); return s.pos==to if to else r=='ok'
@leg
def louran2():          # night, a town of the dead: hole behind the inn, Meilin's scarf, Temjin's tables, the Light Rod
    TN.CLAWS=TN.swim=TN.rocspear=True
    s.loot(); rt(0x1ab); s.chat(); rt(0x1ad); s.leave(k=1); s.story()
    for _ in range(6): p.run('',40); s.story()
    need(s.map==0x1b1,'through the floor'); s.fight(lim=3000); clearing(); s.bad.clear(); need(way(0x1b1,0x1ae,0x1a5,0x1b3),"Meilin's house"); s.fight(lim=2500); need(way(0x1b3,0x1b2,0x1b5),"Meilin's room"); s.fight(lim=2500); s.loot(); s.story(); need(have('Scarf'),'the Red Scarf')
    need(way(0x1b5,0x1b2,0x1b3,0x1a5,0x1ae,0x1af),"Temjin's hall"); push((55,9),'down',60); need(way(0x1af,0x1b0),'past the tables'); s.chat(); need(way(0x1b0,0x1a5,0x1a6),'the square'); s.bad.clear(); s.leave(k=3); s.story(); need(way(0x1a7,0x1c7),'the house in the northeast'); s.loot(); need(have('Light'),'the Light Rod'); s.box('Weapon','Light')
    need(way(0x1c7,0x1a7,0x1a6),'back on the square')
def ghosts():          # past the ghosts without the seal: they are slow; down, along the bottom, up at the door
    e=exits(s.map)[1]; m=s.map; tx=e[0]*16; p.run('left down',12); t=p.f
    while s.map==m and s.px[1]<27*16-4 and p.f-t<400:
        q=s.px; p.run('down',4)
        if s.px==q: p.run('left',6)
    p.run('right',3); p.run('',3); t=p.f
    while s.map==m and s.px[0]<tx-6 and p.f-t<600: p.run('right',4)
    while s.map==m and p.f-t<900:
        x,y=s.px; p.run('right' if x<tx-3 else 'left' if x>tx+3 else 'up',3)
    p.run('',60); s.loaded(); s.story(); return s.map!=m
def byghost(lim=3000):          # without the seal a ghost carries him to the gate
    m=s.map; t=p.f
    while s.map==m and p.f-t<lim:
        o=min((o for o in s.objects() if o['pc']>>12==0x8ec),key=lambda o:abs(o['x']-s.px[0])+abs(o['y']-s.px[1]),default=None)
        if not o: return False
        dx,dy=o['x']-s.px[0]-8,o['y']-s.px[1]-16; p.run((('right' if dx>4 else 'left' if dx<-4 else '')+' '+('down' if dy>4 else 'up' if dy<-4 else '')).strip(),4)
    p.run('',100); s.loaded(); s.story(); return s.map!=m
import time
def cursed(): return bool(p.ram[0x66d]&8)
def uncurse():          # a cursed hero cannot strike: a Stardew
    for _ in range(3):
        if not cursed(): return True
        s.box('Item','tardew'); 
        if cursed(): p.run('x',4); p.run('',60); s.story(lim=300)
    return not cursed()
def fight2(lim=3000):          # with an eye on the curse
    t=p.f
    while p.f-t<lim:
        uncurse(); a=p.f; s.fight(lim=300); s.story(lim=300)
        if p.f-a<60: break
XPV=lambda:int('%x%04x'%(p.ram[0x692],s.w(0x690)))
def train2(want,ka,kb,T=60,lim=1500,log=True):          # between two rooms, with an eye on the curse
    t1=time.time(); f=p.f; x=XPV(); lv=int(p.ram[0x656]); n=0; rooms=(s.map,)
    while p.ram[0x656]<want and time.time()-t1<patient(T):
        fight2(lim); s.story(lim=300); s.bad.clear(); m=s.map; k=ka if m==rooms[0] else kb; r=s.leave(k=k); p.run('',10); s.loaded(); s.story(lim=300); n+=1
        if int(p.ram[0x656])!=lv: lv=int(p.ram[0x656]); print('  LEVEL',lv,XPV(),p.f-f,int(time.time()-t1),flush=True)
        if s.map==m: n+=100; s.go(s.pos)
    if log: print('train',hex(rooms[0]),'exp',XPV()-x,'in',p.f-f,'frames',round(time.time()-t1),'s, rooms',n,'gems',hex(s.w(0x694)),flush=True)
    return p.ram[0x656]>=want
def buy(x,y,i,n=1,wait=60):          # at the clerk above (x,y): the i-th of the goods, n pieces; returns the gems spent
    g=lambda:int('%x'%s.w(0x694)); g0=g(); s.go((x,y)); p.run('up',12); p.run('',8); p.run('a',4); p.run('',50); p.run('a',4); p.run('',wait)
    for _ in range(i): p.run('right',4); p.run('',50)
    for _ in range(n-1): p.run('up',4); p.run('',20)
    p.run('a',4); p.run('',50); p.run('a',4); p.run('',70)
    for _ in range(5): p.run('b',4); p.run('',50)
    s.story(); return g0-g()
@leg
def train20():          # the level decides: at 18 nothing hurts the knights of Sylvain Castle, at 20 the silver pike does. Louran's dead are the quickest teachers
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); m=s.map
    for _ in range(8):
        if train2(20,3,0,T=100): break
        if s.map!=m: s.bad.clear(); s.leave(to=m); arrive()
    need(p.ram[0x656]>=20,'level 20'); s.bad.clear(); s.map==m or s.leave(to=m); arrive(); need(s.map==m,'back in the street')
@leg
def louran3():          # the southeast: ghosts, crates, Hedyn and the books, the hole, the Holy Seal
    TN.CLAWS=TN.swim=TN.rocspear=True
    s.bad.clear(); s.leave(k=4); s.story(); need(way(0x1a7,0x1bc),'the lower lane'); s.loot(); s.bad.clear(); s.leave(k=1); s.story(); need(s.map==0x1a7,'the lane'); need(way(0x1a7,0x1bf,0x1c1),'the house of the ghosts'); need(ghosts() and s.map==0x1c0,'past the ghosts')
    push((24,8),'down',to=(24,9)); push((24,9),'left',to=(23,9)); push((23,9),'down',to=(23,10)); s.leave(k=0); s.story(); need(way(0x1a7,0x1c5),'the southeast house'); s.fight(lim=4000); s.bad.clear(); s.leave(k=2); s.story(); need(way(0x1c3,0x1c2),'the books'); s.chat(); need(way(0x1c2,0x1c3,0x1c5),'back from the books')
    for _ in range(5):
        s.fight(lim=3000); s.bad.clear(); s.go((37,40)); p.run('right',20)
        for _ in range(16): p.run('',10)
        if s.map==0x1c4: break
    need(s.map==0x1c4,'down the hole'); s.loaded(); s.story(); s.loot(); need(have('Holy'),'the Holy Seal'); push((34,24),'down',12); s.go((30,25)); need(byghost(),'with a ghost to the gate'); s.box('Item','Holy')
@leg
def louran4():          # the northwest: through the houses to the graves; Temjin's gold; Turbo takes the scent; Meilin
    TN.CLAWS=TN.swim=TN.rocspear=True
    need(way(0x1a4,0x1a6),'the square')
    for k in range(8):          # the dead behind that door throw him back over the doorstep
        if s.map==0x1a6: s.bad.clear(); s.go((8+k%3,12)); p.run('',23*k); s.leave(k=1); p.run('left',24)
        if way(0x1a5,0x1b6,0x1b7,0x1b8): break
    need(s.map==0x1b8,'the new door')
    for _ in range(8):          # two of them wait behind the next door: at once on
        e=exits(0x1b8)[1]; s.bad.clear(); s.go((e[0],e[1]+e[3])); t=p.f
        while s.map==0x1b8 and p.f-t<200: p.run('up',2)
        while s.busy() and p.f-t<400: p.run('down',1)
        p.run('down',50); s.fight(lim=5000) if s.map==0x1b9 else 0
        if s.map==0x1b9 and not s.foes(): break
    need(way(0x1b8,0x1b9,0x1ba,0x1bb,0x1a8,0x1a9),'the graves'); s.fight(lim=4000); s.go((12,12)); p.run('up',12); p.run('a',4); p.run('',40); s.story(); s.box('Item','Scarf')
    for _ in range(4):
        o=next((o for o in s.objects() if o['pc']>>12==0x938),None)
        if not o or 0x9388c0<=o['pc']<0x938900: break
        s.talk(o['a']); s.story()
    s.box('Item','Holy'); s.bad.clear(); s.leave(to=0x1a8); s.story(); p.run('',60); s.loaded(); s.story()
    t=p.f
    while p.f-t<4500 and s.map==0x1a8:          # he runs ahead to the big house
        s.story() if s.boxed() else 0; s.heal(); p.run('',20)
        if p.f-t>400 and not [o for o in s.objects() if o['pc']>>12==0x938]: break
    need(way(0x1a8,0x1cf),'the big house'); s.bad.clear(); s.leave(k=3); s.story(); need(s.map==0x1d0,'the cellar'); s.fight(lim=2500); s.go((5,27)); s.story(); s.go((5,16))
    for i in range(200):
        s.story(lim=2500); p.run('',40); s.heal()
        if s.flag(0x133) and not s.busy() and not s.boxed() and i>20: break
    need(s.flag(0x133),'Meilin'); way(0x1d0,0x1cf,0x1a8)
    for i in range(200):
        s.story(lim=2500); p.run('',40); s.heal()
        if s.flag(0x152) and not s.busy() and not s.boxed(): break
    need(s.flag(0x152),"Meihou's thanks")
@leg
def taklama():          # the nomads know the way: triangle stones, the snake, the dragon skulls, the giant skull; at a run, the desert counts the time
    TN.CLAWS=TN.swim=TN.rocspear=True; need(way(0x1a6,0x1a4),'the gate'); s.bad.clear(); s.leave(to=2); p.run('',30); s.loaded(); s.story(); need(s.map==2,'out of Louran'); p.run('down',30); p.run('',4); W={}
    for _ in range(5):
        if s.trek((95*16+8,79*16+8),wall=W,cell=8) is not None or s.map!=2: break
    s.loaded(); s.story(); need(s.map==0x88,'the nomads'); s.chat(); s.story(); s.bad.clear(); s.leave(to=2); p.run('',30); s.loaded(); s.story(); need(s.map==2,'out of the camp'); p.run('down',30); p.run('',4); e=exits(2)[43]; s.story=lambda *a,**k:None
    try:
        for _ in range(5):
            if s.trek((e[0]*16+8,e[1]*16+8),wall=W,cell=8) is not None or s.map!=2: break
    finally: del s.story
    need(s.map==0x206,'the desert'); s.loaded()
    for q in ((69,69),(68,116),(4,52),(4,4)):
        runto(*q)
        if s.map!=0x206: break
    p.run('',60); s.loaded(); s.story(); need(s.map==2 and s.pos[0]<86,'the way west')
def slide(*Q,n=400):          # over the map through exact places (px), one axis after the other; sideways where a corner blocks
    for x,y in Q:
        t=p.f; still=0
        while p.f-t<n and s.map==2:
            a,b=s.px; dx,dy=x-a,y-b
            if abs(dx)<=3 and abs(dy)<=3: break
            h='right' if dx>0 else 'left'; v='down' if dy>0 else 'up'; d=(h if abs(dx)>3 else v) if still%2 else (v if abs(dy)>3 else h); p.run(d,3)
            if s.px==(a,b):
                still+=1
                if still>5: p.run({'up':'left','down':'right','left':'down','right':'up'}[d],4)
    return s.map!=2
def kway(Q,fight=1200,loot=True):          # rooms by the number of the door: [(room, door), ...]
    for i,(m,k) in enumerate(Q):
        if s.map!=m: print('  not in',hex(m),'but',hex(s.map),s.pos); return False
        s.story(); s.fight(lim=fight); b=s.boxes()
        if loot and b: s.loot()
        for t_ in range(6):
            s.bad.clear() if t_ in(0,3) else 0; r=s.leave(k=k); p.run('',20); s.loaded(); s.story()
            if s.map!=m or (Q[i+1][0] if i+1<len(Q) else None)==m and r is True: break
            s.fight(lim=1500)
        print('  ',hex(m),'door',k,'->',hex(s.map),s.pos,'boxes were',b,sorted(s.got)[-3:],p.f,flush=True)
        if s.map==m: return False
    return True
def soil():          # what earlier runs learned about the ground of the surface, if it is there
    import json
    TN.TREK=patient(20); f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tnsoil.json')
    if os.path.exists(f) and 2 not in s.SOIL: a,b=json.load(open(f)); s.SOIL[2]=(set(a),{int(k):v for k,v in b.items()})
WALL={}
def far(x,y,n=3):          # over the world map to a cell, planned
    soil()
    for _ in range(n):
        r=s.trek((x*16+8,y*16+8),wall=WALL,cell=8)
        if r is not None or s.map!=2: return r is not None
    return False
def hold(d,ok,n=400,k=2):          # a direction held until ok
    t=p.f
    while s.map==2 and not ok() and p.f-t<n: p.run(d,k)
def arrive(): p.run('',60); s.loaded(); s.story()
def surface():          # out of a town or a castle
    s.bad.clear(); s.leave(to=2); p.run('',30); s.loaded(); s.story(); need(s.map==2,'out on the surface')
def gate3(q,d,more=50,then=''):          # out through the edge near q, the direction held on: let go, and the game draws him into the nearest cell, which may be the entrance
    m=s.map; s.go(q); t=p.f
    while s.map==m and p.f-t<300: p.run(d,2)
    t=p.f
    while s.busy() and p.f-t<200: p.run(d,2)
    p.run(d,more)
    for b in then.split(): p.run(b,16)
    return s.map==2
def castle():          # from the gate of Loire's town: to the right first, then up over the castle's bridge
    hold('right',lambda:s.px[0]>=640); p.run('',12); hold('up',lambda:False,600); arrive(); need(s.map==0x9c,"Loire's castle")
def north():          # from the castle over its bridge, through the gap in the hedge, over the bridge in the north
    hold('down',lambda:s.px[1]>=1432,200,1); p.run('',12); p.run('right',90); need(far(53,76),'the northern bridge'); slide((848,1216),(848,1150)); need(s.px[1]<1170,'over the northern bridge')
def toloire(town=False):          # from the north: over the bridge, along the hedge in column 43, over the castle's bridge, or left into the town
    if s.px[1]<1190: far(53,72); slide((848,1160),(848,1232))
    far(43,82); slide((688,s.px[1])); hold('down',lambda:s.px[1]>=1436); p.run('',8); hold('left',lambda:s.px[0]<=650,300); p.run('',10)
    hold('left' if town else 'up',lambda:False,250,1 if town else 2); arrive(); need(s.map==(0xbe if town else 0x9c),'back in Loire')
def quiet(n=12,lim=60):          # let a scene run to its end
    k=0
    for _ in range(lim):
        b=s.boxed() or s.busy(); s.story(lim=2500); s.heal(); p.run('',40); s.heal(); k=0 if b else k+1
        if k>n: break
def guarded(on=True):          # the test aid at every step of the game, for places where he is hurt while a scene or a walk goes on
    p.watch=(lambda q: s.heal() if s.hp>0 else None) if on else None
def calm(n=3000):          # texts among enemies: his health is looked after in between
    t=p.f
    while p.f-t<n:
        s.story(lim=200); s.heal(); p.run('',10); s.heal()
        if not s.boxed() and not s.busy() and p.f-t>120: break
def sleep_inn():          # the pillow in room 2 of Bounty's inn
    need(way(0xc3,0xc4,0xc6),'room 2'); s.go((30,54)); p.run('right',10); p.run('up',6); quiet(); s.loaded(); need(way(0xc6,0xc4,0xc3),'down again')
def chemist():
    for _ in range(4):
        o=next((o for o in s.objects() if o['pc']>>8 in range(0x8ad3,0x8ad9)),None)
        if o and s.talk(o['a']): s.story(); return True
        p.run('left',20); p.run('',20)
    return False
TN.ANSWER=dict(TN.ANSWER,**{'about another':'down','get older':'down','Be more aware':'down'})          # one flower is enough; out of the inn of Nirlake
@leg
def loire1():          # through the Balkans and the gap in the hedge to the town; Bounty's bill, Lady Fyda; a night at the inn
    TN.CLAWS=TN.swim=TN.rocspear=True; soil(); e=exits(2)[67]
    for _ in range(4):
        if s.trek((e[0]*16+8,e[1]*16+8),wall=WALL,cell=8) is not None or s.map!=2: break
    s.loaded(); s.story(); need(s.map==0x2d5,'the Balkans'); surface(); slide((760,1420),(752,1457)); hold('left',lambda:s.px[0]<=650,300); p.run('',8); hold('left',lambda:s.px[0]<=622,300,1); p.run('',80); s.loaded(); s.story(); need(s.map==0xbe,'Loire')
    s.chat(); s.story(); need(way(0xbe,0xc3),"Bounty's inn"); quiet(); s.chat(); s.story(); sleep_inn(); need(s.flag(0x5f),'the night')
@leg
def loire2():          # the suitors: Royd, the king, Elle who does not speak, the butler's rules
    TN.CLAWS=TN.swim=TN.rocspear=True; need(way(0xc3,0xbe),'out of the inn'); surface(); castle(); need(way(0x9c,0x9d,0xac,0xab),'upstairs'); s.chat(); s.story(); need(way(0xab,0xa9),'the waiting room'); s.chat(); s.story(); need(way(0xa9,0xab,0xa8),'the audience'); s.chat(); s.story()
    for _ in range(4):
        o=next(o for o in s.objects() if o['pc']>>8==0x94a6); s.go((13,8)); hold2=0
        while abs(s.px[0]+8-o['x'])>1 and hold2<60: p.run('right' if s.px[0]+8<o['x'] else 'left',1); hold2+=1
        p.run('up',40); p.run('',4); p.run('a',5); p.run('',30); s.story(); quiet(3,12)
        if s.flag(0x61): break
    b=next(o for o in s.objects() if o['pc']>>8==0x94a0); s.talk(b['a']); s.story(); need(s.flag(0x61) and s.flag(0x63),'the rules')
@leg
def loire3():          # Molly; the mushroom under the trees; the chemist's potion
    TN.CLAWS=TN.swim=TN.rocspear=True; need(way(0xa8,0xab,0xac,0x9d,0x9c),'out of the castle'); surface(); north(); e=exits(2)[14]
    for _ in range(3):
        if s.trek((e[0]*16+8,e[1]*16+8),wall=WALL,cell=8) is not None or s.map!=2: break
    s.loaded(); s.story(); need(s.map==0x73,"Molly's hut"); need(gate3((8,44),'down',14),'out of the hut'); slide((900,1004),(900,980)); hold('right',lambda:False,60)
    for y in (976,968,984,960):
        if s.map!=2: break
        slide((900,y),n=80); hold('right',lambda:s.px[0]>=934,60,1); p.run('',20)
    arrive(); need(s.map==0x2ca,'the Mush Woods'); s.loot(); need(have('Mush'),'the mushroom'); need(gate3((2,20),'left',10,'down down down'),'out of the woods'); toloire(True); s.box('Item','Mush'); need(way(0xbe,0xc3),'the inn')
    for _ in range(6):
        chemist()
        if have('otion'): break
        if s.flag(0x5e) or _%2: sleep_inn()
    need(have('otion'),'the sleeping potion')
@leg
def loire4():          # the pot in the castle's kitchen; White Wind; the statue; the Protect Bell
    TN.CLAWS=TN.swim=TN.rocspear=True; need(way(0xc3,0xbe),'out of the inn'); surface(); castle(); s.box('Item','otion'); need(way(0x9c,0x9d,0x9f,0xa4),'the kitchen')
    for i in range(12):
        s.go((51+i%3,23)); p.run('up',14); p.run('',3); p.run('x',5); p.run('',40)
        if s.boxed() or s.busy(): break
    quiet(10,40); need(s.flag(0x65) and s.map==2,'dinner is ready')
    for d in ('down','up','down'):
        if s.map!=2: break
        p.run(d,40); p.run('',30)
    arrive(); need(s.map==0x9c,'the sleeping castle'); need(way(0x9c,0x9d,0x9e,0xa3,0xad),'the dungeon'); s.chat(); s.story(); s.chat(); s.story(); need(have('Jail'),'the key'); s.box('Item','Jail')
    for q in ((22,10),(21,10),(23,10)):
        s.go(q); p.run('up',12); p.run('',3); p.run('x',5); p.run('',50); b=s.boxed() or s.busy(); s.story()
        if b: break
    quiet(8,30); need(s.flag(0x66),'White Wind is free'); need(way(0xad,0xa3,0x9e,0x9d,0xa0,0xa1,0xaf,0xb5,0xb1,0xb4),'the throne room'); [p.run('up',10) for _ in range(6)]; p.run('',10); need(way(0xb4,0xb3),"the king's bedroom"); s.chat(); push((29,21),'left',7); s.bad.clear(); s.go((28,21))
    for _ in range(8):
        if s.map!=0xb3 or s.step('up') is None: break
    arrive(); need(s.map==0xb7,'behind the statue'); need(way(0xb7,0xb8,0xb9),'the treasury'); s.loot(); need(have('Bell'),'the Protect Bell')
    need(way(0xb9,0xb8,0xb7,0xb3,0xb4),'back to the throne room'); s.go((48,11)); p.run('left',60); p.run('',10); s.bad.clear(); need(way(0xb4,0xb1,0xb5,0xaf,0xa1,0xa0,0x9d,0x9c),'out of the castle'); surface()
def bats(lim=16000,log=False):          # after the scream. A blow throws them back: strike from below, or the last one ends up in the exit, where he may not go
    t=p.f; n=0; last=None
    while p.f-t<lim and n<14 and s.map==0x19b:
        s.story(lim=300); A=[o for o in s.objects() if o['pc']>>12==0x918 and o['f']&0x200 and not o['f']&0x8000]
        if log:
            v=[(o['t'],s.w(0x1102a+o['a'])) for o in A]
            if v!=last: print('  ',v,s.pos,p.f-t); last=v
        if not A: n+=1; p.run('',20); continue
        n=0; o=max(A,key=lambda o:o['y']); dx,dy=o['x']-s.px[0]-8,o['y']-s.px[1]-16
        if abs(dx)<18 and -50<dy<-8: [s.hit(o) for _ in range(3)]; continue
        P=s.tree(); x,y=o['t']; Q=[(a,b) for a,b in P if abs(a-x)<=1 and y<b<=y+3]
        if Q: s.go(min(Q,key=lambda q:abs(q[0]-x)*2+abs(q[1]-y-2))); s.bad.clear(); continue
        if abs(dx)<46 and abs(dy)<46: [s.hit(o) for _ in range(3)]
        else: p.run('up' if dy<0 else 'down',8)
    return n>=14
@leg
def norfest1():          # with the bell through the forest; something follows him: Meilin
    guarded()
    TN.CLAWS=TN.swim=TN.rocspear=True; north(); far(43,73)
    for i in range(60):
        if s.map!=2 or s.px[0]<=657: break
        q=s.px; p.run('left',4)
        if s.px==q: p.run('down',4)
    p.run('',10); hold('up',lambda:False,80); arrive(); need(s.map==0x1a2,'Norfest'); s.box('Item','Bell'); s.chat(); s.story(); need(way(0x1a2,0x194),'into the forest'); s.fight(lim=2500); s.loot(); s.box('Armor','Ring')
    need(kway([(0x194,1),(0x190,0),(0x191,3),(0x192,3),(0x193,3),(0x195,1)]),'the bell shows the way'); s.fight(lim=2500); s.go((6,29)); p.run('down',40); arrive(); need(kway([(0x197,1),(0x198,1),(0x199,1),(0x19a,1),(0x19b,1)]),'around the lake'); s.fight(lim=2000); s.loot(); need(have('Whistle'),'the Dog Whistle'); need(kway([(0x19a,2)]),'back into the forest'); s.fight(lim=2000)
    s.bad.clear(); s.fight(lim=2500); s.go((13,38)); s.heal(); s.fight(lim=2500); s.go((13,42)); calm(); calm(); need(s.map==0x19b,'the scream')
    for q in ((13,36),(13,31),(13,28)):
        s.bad.clear(); s.go(q); calm(800)
        if [o for o in s.objects() if o['pc']>>12==0x918 and o['f']&0x200 and not o['f']&0x8000]: break
    need(bats(),'the bats'); follows=lambda:[o for o in s.objects() if 0x918400<=o['pc']<0x918430 and o['f']&0x104==0x104]
    for _ in range(6):          # Meilin
        if follows(): break
        s.go((13,28)); s.go((13,26)); o=next((o for o in s.objects() if o['pc']>>8==0x9183 and not o['f']&0x8000),None)
        if o: s.talk(o['a'])
        quiet(5,20)
    need(follows(),'Meilin comes along'); s.box('Item','Whistle')
@leg
def storkolm():          # the other side of the lake; the wolves; the portrait
    guarded()
    TN.CLAWS=TN.swim=TN.rocspear=True; need(kway([(0x19b,2),(0x196,1),(0x195,3),(0x19c,1),(0x19d,1),(0x19e,1),(0x19f,1)]),'Storkolm'); t=p.f; n=0
    while p.f-t<12000 and s.map==0x1f4 and n<40:          # the whistle at the first free moment
        s.heal()
        if s.boxed(): s.text(); n=0; continue
        if s.busy(): p.run('a',3); p.run('',9); p.run('x',4); p.run('',8); n=0; continue
        p.run('x',4); p.run('',16); n+=1
    quiet(3,20); need(s.map==0x1f4,'the wolves are gone'); s.bad.clear(); s.leave(k=1); arrive(); need(way(0x1f7,0x1f6,0x1f5),"the Elder's house"); s.loot(); s.story(); need(have('ortrait'),'the portrait'); need(way(0x1f5,0x1f6,0x1f7,0x1f4),'out again')
    s.bad.clear(); s.leave(k=0); quiet(3,20); need(s.map==0x1a2,'parted at the edge of the forest')
@leg
def loire5():          # the mirage of her parents; Elle speaks; the king's secret; the dream
    TN.CLAWS=TN.swim=TN.rocspear=True; need(gate3((8,12),'down',14,'right right'),'out of Norfest'); toloire(); need(way(0x9c,0x9d,0xac,0xab),'upstairs'); s.story(); s.chat(); s.story(); need(way(0xab,0xa8),'the audience'); b=next(o for o in s.objects() if o['pc']>>8==0x94a4); s.talk(b['a']); quiet(12,160); need(s.map==0xc6,'morning at the inn')
def knight1(lim=60000,tx=-14,ty=44,face='up',log=False):          # the armoured one: a blow, then wait until the shield comes down
    o=next((o for o in s.objects() if o['pc']>>12==0x8ea and 10<s.w(0x1102a+o['a'])<1000),None)
    if not o: return False
    a=o['a']; f=p.f; n=0; hl=s.w(0x1102a+a); m=s.map
    while p.f-f<lim:
        if s.map!=m: return False          # pushed out of the room
        if cursed(): p.run('down',40); uncurse()
        if cursed() and p.f-f>lim//2: return False
        o=next((q for q in s.objects() if q['a']==a and q['pc']>>12==0x8ea),None); h=s.w(0x1102a+a)
        if not o or not 0<h<1000: return True
        if log and h<=hl-20: print('  ',h,p.f-f,s.px); hl=h
        if o['f']&0x20 or o['pc']&0xffff in range(0xabc0,0xac20): p.run('down' if face=='up' else 'up',4); continue          # he keeps it up while someone stands within 48 px
        dx=o['x']+tx-s.px[0]; dy=o['y']+ty-s.px[1]
        if abs(dx)>6 or abs(dy)>6:
            b=('right ' if dx>4 else 'left ' if dx<-4 else '')+('down' if dy>4 else 'up' if dy<-4 else ''); z=s.px; p.run(b.strip(),2); n=n+1 if s.px==z else 0
            if n>20: s.go((54,16)) if s.map==0x1db else p.run('up',12); n=0
            if not(n>2 and abs(dx)<=14 and abs(dy)<=26): continue          # the wall: near enough
        p.run(face,2); p.run(face+' a',3); p.run('',16)
    return False
def knight(lim=60000,log=False):          # by the rule; where the room is too small for it, any way
    m=s.map; f=p.f; H=lambda:next((s.w(0x1102a+o['a']) for o in s.objects() if o['pc']>>12==0x8ea and 1<=s.w(0x1102a+o['a'])<1000),0)
    while p.f-f<lim and s.map==m:
        h=H()
        if not h: return True
        uncurse(); r=knight1(1500,log=log)
        if r or not H(): return s.map==m
        if H()>h-20 and s.map==m: s.fight(lim=1200)
        if log: print('   knight',H(),p.f-f,s.pos)
    return s.map==m and not H()
def tosyl():          # from Litz to the castle beside it
    need(s.leave(to=2) is True or s.map==2,'out of Litz'); p.run('',30); s.loaded(); far(33,98)
    for i in range(30):
        if s.map!=2: break
        slide((528,1552),(528,1538),n=160)
    arrive(); return s.map==0x1d6
def fountain():          # hear everybody around the fountain of Loire
    for o in [o for o in s.folk() if 26<=o['t'][0]<=40 and 18<=o['t'][1]<=40][:12]: s.talk(o['a']); s.story()
    quiet(3,14)
def into(m,lim=3000):          # into the next room, and beat what is there
    need(way(s.map,m),'into '+hex(m)); s.story(); fight2(lim); s.story()
@leg
def loire6():          # the king is dead; Jean and Louis stand for election; Ark's vote decides
    TN.CLAWS=TN.swim=TN.rocspear=True; need(way(0xc6,0xc4,0xc3),'down in the inn'); s.story(); s.chat(); s.story(); need(way(0xc3,0xbe),'the town'); s.story(); s.chat(); quiet(4,14)
    need(way(0xbe,0xc3,0xbe),'a house and out again'); s.story(); need(s.flag(0x7b),'the election is on'); s.go((32,23)); Q=lambda:[o['t'] for o in s.folk() if 31<=o['t'][0]<=33 and 19<=o['t'][1]<=23]
    for k in range(80):          # stand in line; Jean is the first answer
        if s.flag(0x7e): break
        if s.boxed(): s.story(lim=2500)
        y=s.pos[1]
        if y>21 and not [t for t in Q() if 0<y-t[1]<=2]: p.run('up',10)
        p.run('',30)
        if y<=21 and k%3==0: p.run('up',4); p.run('a',4); p.run('',20)
    need(s.flag(0x7e),'he has voted'); fountain(); need(way(0xbe,0xc3,0xbe),'a house and out again'); fountain(); need(s.flag(0x81),'Jean has won')
@leg
def litz():          # through the empty toll gate to the harbour town; what the castle asks for: the silver pike, Stardews against the curse
    TN.CLAWS=TN.swim=TN.rocspear=True; need(way(0xbe,0xd0),'the magic shop'); need(buy(7,40,1,6)==180,'six ElecRings'); need(way(0xd0,0xbe),'out again'); s.go((31,59)); t=p.f
    while s.map==0xbe and p.f-t<300: p.run('down',2)
    while s.map!=2 and p.f-t<600: p.run('left',2)
    hold('left',lambda:s.px[0]<=562 and 1430<s.px[1]<1450,400); hold('down',lambda:False,120); arrive(); need(s.map==0x71,'the toll gate')
    need(gate3((8,27),'down',16),'through the gate'); far(30,97); slide((472,1576),(472,1590)); arrive(); need(s.map==0x38e,'Litz'); s.chat(); s.story(); s.loot(); need(way(0x38e,0x392),'the inn'); s.chat(); s.story()
    need(way(0x392,0x38e,0x393),'the tavern'); s.chat(); s.story(); need(way(0x393,0x38e,0x395,0x396),'the hospital'); s.chat(); s.story(); need(way(0x396,0x395,0x38e,0x390),'the shop')
    need(buy(8,25,1)==1200,'the silver pike'); need(buy(6,25,4,9)==270,'nine Stardews')
    if int('%x'%s.w(0x694))>=980: buy(8,25,0)
    need(s.box('Weapon','ike'),'the pike'); need(way(0x390,0x38e),'out of the shop')
@leg
def sylvain1():          # the hall, the paintings without eyes, the dark chapel: four skeletons and a soul that looks for its body
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); need(tosyl(),'Sylvain Castle'); fight2(1500); into(0x1d8,2500); into(0x1e5); into(0x1e2,600); into(0x1e4); need(way(0x1e4,0x1ea),'the dark chapel'); uncurse()
    s.go((15,17)); s.go((15,15)); s.story(); O=lambda:[o for o in s.objects() if o['pc']>>12==0x8eb and s.w(0x1102a+o['a'])]
    for _ in range(40):
        A=O(); fight2(600); s.story(lim=200)
        if A and not O(): break
        if A and abs(A[0]['x']-s.px[0])>60: s.bad.clear(); s.go((20,21) if A[0]['x']>s.px[0] else (11,21))
    need(not O(),'the four skeletons'); s.bad.clear(); s.go((15,17)); s.go((15,15)); s.story()
    for _ in range(4):
        if s.flag(0x149): break
        o=next((o for o in s.objects() if o['pc']>>8 in(0x919d,0x919e)),None)
        if o: s.talk(o['a'])
        quiet(3,12)
    need(s.flag(0x149),'the soul comes along')
@leg
def sylvain2():          # the king's rooms; the statue wants its soul back; the bridge
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); into(0x1e4,1500); into(0x1e2,300); into(0x1e3); s.loot(); s.story(); need(way(0x1e3,0x1e2,0x1e5,0x1d8),'back to the hall'); s.bad.clear(); need(s.leave(k=3) is True,'the upper door'); arrive()
    s.go((54,16)); s.story(); s.go((54,15)); quiet(3,12); p.run('up',30); quiet(3,12); need(knight(),'the statue'); quiet(4,20)
    s.bad.clear(); need(s.leave(k=0) is True and s.map==0x1d8,'back to the hall'); arrive(); s.bad.clear(); need(s.leave(k=4) is True,'the lower door'); arrive(); into(0x1df,600)
@leg
def sylvain3():          # past the lizard to the guards' store: a second knight and the Tower Key; then up to Yomi's machine
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded()
    for q in ((30,41),(20,41),(12,41),(8,40)): s.bad.clear(); s.go(q); s.story(lim=200); uncurse()
    s.bad.clear(); s.go((8,37)); p.run('up',90); p.run('',30); s.loaded(); need(s.map==0x1de,"the guards' room")
    for _ in range(24):          # the lizard pushes him out below, the knight pushes him out of the store: in again
        if have('Tower'): break
        if s.map==0x1df: need(door((8,37),'up',0x1de),"the guards' room")
        if s.map==0x1de:
            s.bad.clear(); s.go((8,20)); s.story(lim=200)
            if s.pos[1]<=21: p.run('up',130); p.run('',60); s.loaded()
        if s.map==0x1dd:
            uncurse()
            if any(o['pc']>>12==0x8ea and 10<s.w(0x1102a+o['a'])<1000 for o in s.objects()) and not knight(20000): p.run('',40); s.loaded(); continue
            s.loot(); s.story()
    need(have('Tower'),'the Tower Key')
    for _ in range(30):          # the lizard throws him back to the door: down without a pause
        if s.map==0x1df: break
        if s.map==0x1dd: s.bad.clear(); s.go((8,11)); p.run('down',70); p.run('',16); s.loaded()
        t=p.f
        while s.map==0x1de and p.f-t<240: p.run('down',20 if s.pos[1]>=26 else 2)
        p.run('',30); s.loaded()
    need(s.map==0x1df,'out again'); uncurse(); into(0x1e8,1500); into(0x1e9,1500)
def unlock():          # with the Tower Key before a tower's door; it may be in his hand already, and the box would take it away again
    m=s.map; p.run('up',40)
    for k in range(6):
        if k%2: s.box('Item','Tower'); p.run('up',20)
        for b in ('x','a'):
            p.run(b,4); p.run('',50); s.story(); p.run('up',60); p.run('',30)
            if s.map!=m: s.loaded(); s.story(); return True
    return False
def door(q,d,m,n=8):          # up to a doorway and through it by hand
    h=s.map
    for k in range(n):
        if s.map!=h: break
        uncurse(); s.bad.clear(); s.go(q); s.story(lim=200); p.run(d,60); p.run('',20)
    s.loaded(); s.story(); return s.map==m
def simon(way_=((6,7),(23,7),(27,12),(36,12),(39,10)),lim=30000):          # "Simon says": walk only while she sings, stand still well before she cries Stop
    t=p.f; m=s.map; i=0; last=''; out=[]
    while s.map==m and p.f-t<lim:
        c=s.caption(); go=c.startswith('Si') and not c.endswith('Simon says') or c=='Simon says'
        if 'Stop' in c: go=False
        if s.boxed(): break
        if c!=last:
            if 'moved' in c or 'Yaah' in c: i=0
            if c in ('Si','') or 'Yaah' in c: out.append((p.f-t,c,s.pos)); 
            last=c
        if not go: p.run('',1); continue
        o=next((o for o in s.objects() if o['pc']>>8 in(0x8ef5,0x8ef6,0x8ef7) and o['f']&0x200),None)
        if i<len(way_): x,y=way_[i][0]*16+8,way_[i][1]*16-1
        elif o: x,y=o['x']-14,o['y']+16
        else: p.run('',1); continue
        dx,dy=x-s.px[0],y-s.px[1]
        if o and abs(o['x']-s.px[0])<34 and abs(o['y']+16-s.px[1])<24: p.run('right',1); p.run('a',3); p.run('',8); continue
        if abs(dx)<=6 and abs(dy)<=4: i+=1; continue
        b=('right ' if dx>4 else 'left ' if dx<-4 else '')+('down' if dy>4 else 'up' if dy<-4 else ''); p.run(b.strip(),1)
    simon.out=out; return s.map!=m or bool(s.boxed())
def mary(lim=30000,kind='stand',ty=22,tx=8,log=False):          # the queen: right below her, strike whenever she can be hurt
    f=p.f; m=s.map; o=max((o for o in s.objects() if o['pc']>>16==0x8f and s.w(0x1102a+o['a'])<5000),key=lambda o:s.w(0x1102a+o['a']),default=None)
    if not o: return False
    a=o['a']; h=s.w(0x1102a+a); mary.D=D_=[]; mary.n=0; hl=h
    while p.f-f<lim and s.map==m:
        o=next((q for q in s.objects() if q['a']==a),None); c=s.w(0x1102a+a)
        if c<h or c>5000: D_.append(h-c if c<5000 else h); h=c
        if o is None or h==0 or h>5000: return True
        if log and h<=hl-20: print('  ',h,p.f-f,flush=True); hl=h
        if s.boxed(): s.text(); continue
        dx,dy=o['x']-tx-s.px[0],o['y']+ty-s.px[1]
        if kind=='slider':
            if o['f']&0x20: p.run('',3); continue
            if abs(dy)>14: p.run('down' if dy>0 else 'up',3); continue
            d='right' if dx>0 else 'left'
            if abs(dx)<34: p.run('left' if dx>0 else 'right',4); continue
            if abs(dx)>80: p.run(d,4); continue
            p.run(d,3); p.run('',3); p.run(d,8); p.run(d+' a',4); p.run('',22); mary.n+=1; continue
        if abs(dx)<=10 and abs(dy)<=8:
            if not o['f']&0x20: p.run('up',1); p.run('a',3); p.run('',9); mary.n+=1
            else: p.run('',2)
            continue
        p.run((('right ' if dx>6 else 'left ' if dx<-6 else '')+('down' if dy>5 else 'up' if dy<-5 else '')).strip(),2)
    return False
def rings(n,lim=30000,rest=60,log=False):          # out of the Jewel Box: X opens it, A casts; n times, only while she can be hurt
    s.box('Item','Jewel'); D_=[]; f=p.f; m=s.map
    a=max((o for o in s.objects() if o['pc']>>16==0x8f and s.w(0x1102a+o['a'])<5000),key=lambda o:s.w(0x1102a+o['a']))['a']; hp=lambda:s.w(0x1102a+a)
    while len(D_)<n and p.f-f<lim and s.map==m and 0<hp()<5000:
        o=next((q for q in s.objects() if q['a']==a),None)
        if o is None: break
        if o['f']&0x20 or s.busy(): p.run('',4); continue
        h=hp(); p.run('x',4); p.run('',20)
        if not s.caption().strip(): continue
        p.run('a',4); t=p.f
        while p.f-t<900 and (hp()==h or p.f-t<200): p.run('',10)
        p.run('',rest); s.heal(); D_.append(h-hp()); 
        if log: print('  ring',D_[-1],hp(),p.f-f,flush=True)
    return D_
def turn(x,fl):          # push the can until its wheel shows the right number: the flag tells
    s.bad.clear(); s.go((x,5))
    for _ in range(9):
        if s.flag(fl): break
        p.run('up',60)
    p.run('down',6); return s.flag(fl)
@leg
def sylvain4():          # 2 8 6 on the wheels, the chandeliers come down; the kitchen's chimney: the Black Opal
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.go((6,18)); p.run('up',150); need(turn(3,0x13c) and turn(10,0x13d) and turn(16,0x13e),'the numbers'); quiet(4,14); s.go((13,6)); p.run('down',220); p.run('right',90); s.bad.clear(); s.go((24,10))
    need(way(0x1e9,0x1e8,0x1df),'down again'); uncurse(); need(door((38,36),'up',0x1e0),'the dining room'); fight2(2500); need(door((45,25),'right',0x1e1),'the kitchen'); fight2(2500); uncurse(); s.bad.clear(); s.go((54,22)); p.run('up',20)
    for _ in range(60):          # on hands and knees
        a=s.px; p.run('up l',30)
        if s.boxed(): s.story()
        if s.px==a: break
    need(have('Black Opal'),'the Black Opal'); p.run('down l',10)
    for _ in range(60):
        if s.pos[1]>=23: break
        p.run('down l',30)
    p.run('',30)
@leg
def sylvain5():          # the east tower: a third knight, the snake with the switch in its mouth: the acid turns to water
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.go((55,38)); into(0x1d7,300); s.bad.clear(); s.go((55,21)); need(unlock() and s.map==0x1ee,'the east tower'); fight2(2500); need(way(0x1ee,0x1ef),'down'); need(knight(20000),'the third knight'); quiet(3,14)
    into(0x1ed,2500); s.loot(); s.story(); s.bad.clear(); s.go((10,16)); s.go((16,14)); s.go((16,8)); s.story()
    for _ in range(4):
        if s.flag(0x153): break
        p.run('up',30); p.run('a',4); p.run('',60); s.story(); quiet(2,8)
    need(s.flag(0x153),'the switch'); s.go((16,14))
    for _ in range(5):          # pushed back into the hall at any moment: once more
        for _ in range(12):          # the knight stands in the doorway again
            if s.map==0x1ed: s.bad.clear(); s.leave(k=0); p.run('',6); s.loaded()
            if s.map!=0x1ef: continue
            if not any(o['pc']>>12==0x8ea and 10<s.w(0x1102a+o['a'])<1000 for o in s.objects()): break
            for d,n in (('right',30),('down',40),('right',30),('down',40)): p.run(d,n)
            if s.map==0x1ef and s.pos[1]>=88 and knight(6000): break
        quiet(2,8)
        if way(0x1ef,0x1ee,0x1d7): break
    need(s.map==0x1d7,'out of the tower')
@leg
def sylvain6():          # through the water to the west tower; Yomi's push over the roofs; the Topaz in the dragon's eye
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.go((7,21)); need(unlock() and s.map==0x1f0,'the west tower'); fight2(2500); s.loot()
    for m in (0x1f1,0x1f2,0x1f3): into(m,2500); s.loot(); s.story()
    s.bad.clear(); need(s.leave(k=1) is True and s.map==0x1d7,'the roof'); arrive(); s.bad.clear()
    for q in ((9,9),(11,9),(12,8),(12,6)):
        s.go(q); quiet(2,8)
        if s.pos[0]>40: break
    need(s.pos[0]>40,'over the roofs'); s.bad.clear(); s.go((53,8)); s.go((55,9))
    for _ in range(10):
        if have('opa'): break
        p.run('down',30); s.story()
    need(have('Topa'),'the Topaz'); p.run('down',120); s.story()
@leg
def sylvain7():          # over the lowered wheel to the Ruby; the Sapphire in the fountain; the paintings get their eyes back
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); need(way(0x1d7,0x1e1),'the back door'); need(door((51,25),'left',0x1e0) and door((38,26),'down',0x1df) and door((23,43),'down',0x1db),'through the kitchen'); need(way(0x1db,0x1d8),'the hall'); need(way(0x1d8,0x1e5),'upstairs'); uncurse(); need(way(0x1e5,0x1e2),'the chandeliers')
    s.story(); quiet(3,10); s.go((45,8)); p.run('',100); quiet(2,6); s.bad.clear(); s.go((47,8)); p.run('down b',10); p.run('down',30); p.run('',70); need(s.px[1]>150,'on the wheel')
    for lim in (748,744,752,740,756):          # a run and a jump
        s.bad.clear(); s.go((41,12)); p.run('right',3); p.run('',3); t=p.f
        while s.px[0]<lim and p.f-t<60: p.run('right',1)
        p.run('right down b',12); p.run('right down',36); p.run('',70)
        if s.px[0]>795: break
    need(s.px[0]>795,'over to the platform'); s.bad.clear(); s.loot(); s.story(); need(have('Ruby'),'the Ruby')
    for lim in (806,804,808,802,810):
        s.bad.clear(); s.go((56,14)); p.run('left',3); p.run('',3); t=p.f
        while s.px[0]>lim and p.f-t<90: p.run('left',1)
        p.run('left up b',12); p.run('left up',36); p.run('',70)
        if s.px[0]<765: break
    need(s.px[0]<765,'back on the wheel')
    for x in (43,45,44):
        if s.pos[1]<=8: break
        s.bad.clear(); s.go((x,11)); p.run('up',3); p.run('',3); p.run('up',5); p.run('up b',12); p.run('up',40); p.run('',60)
    need(s.pos[1]<=8,'up on the ledge'); s.bad.clear(); need(way(0x1e2,0x1e5,0x1d8,0x1d6),'the courtyard'); s.fight(lim=400); s.bad.clear(); s.go((32,33))
    for _ in range(5):
        if have('Sapphire'): break
        p.run('up',20); p.run('up b',12); p.run('up',30); p.run('',40); s.story(); p.run('up',40); p.run('a',4); p.run('',20); s.story()
    need(have('Sapphire'),'the Sapphire')
    for _ in range(6):
        if s.pos[1]>32: break
        p.run('down',10); p.run('down b',12); p.run('down',30); p.run('',30)
    s.bad.clear(); need(way(0x1d6,0x1d8),'the hall')
    for q in ((40,8),(32,8),(24,8)):
        if s.flag(0x16e): break
        s.bad.clear(); s.go(q); quiet(4,14)
    need(s.flag(0x16e),'the eyes'); s.bad.clear(); need(s.leave(k=5) is True and s.map==0x1ec,'down the hole'); p.run('',60); s.loaded()
@leg
def sylvain8():          # the dolls' song, Simon says, Bloody Mary; Columbus
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); Dl=lambda:[o for o in s.objects() if 0x8ef100<=o['pc']<0x8ef600 and o['f']&0x200 and s.w(0x1102a+o['a'])>=0x6000]; won=0
    for r in range(10):          # who stands behind him? the one in the north
        for k in range(200):
            a=[(o['x'],o['y']) for o in Dl()]; p.run('',16); b=[(o['x'],o['y']) for o in Dl()]
            if len(b)==4 and a==b or won and not b and k>20: break
        if not b: break
        p.run('up',2)
        for _ in range(6):
            p.run('up a',3); p.run('',14)
            if len(Dl())!=4: won+=1; break
            p.run('up',6)
        p.run('',60)
    need(won>=3,'the dolls'); quiet(3,14); s.bad.clear(); s.go((37,9)); s.story()
    for _ in range(8):
        if s.map!=0x1ec: break
        o=next((o for o in s.objects() if o['pc']>>8==0x91b2),None)
        if o: s.talk(o['a'])
        p.run('',60)
    s.loaded(); need(s.map==0x276 and simon(lim=20000),'Simon says'); quiet(4,16); need(s.map==0x277,'Bloody Mary'); s.log('rings',rings(6)); s.box('Weapon','RocSpear'); need(mary(60000,'stand',14),'Bloody Mary beaten'); quiet(6,30); need(s.map==0x1ec,'back in the dungeon')
    for _ in range(4):
        if s.map==0x396: break
        o=next((o for o in s.objects() if o['pc']>>8 in(0x91b2,0x91b3)),None)
        if o: s.talk(o['a'])
        quiet(6,40)
    need(s.map==0x396,"at Dr Emilio's")
def lie(q,d):          # beside the pillow, then onto it
    s.bad.clear(); s.go(q); p.run(d,14); p.run('up',8); p.run('',40); return s.busy()
@leg
def litz2():          # the nurse's fever medicine; a night at the inn: Lady Fyda asks for an escort for the princess
    TN.CLAWS=TN.swim=TN.rocspear=True; need(way(0x396,0x395),'the waiting room'); s.chat(); s.story(); need(have('Fever'),'the medicine'); need(way(0x395,0x38e,0x392),'the inn'); s.chat(); s.story(); s.bad.clear(); s.leave(k=2); p.run('',10); s.loaded(); s.story(); need(s.map==0x391,'the room')
    for q in ((15,39),(15,40),(15,38)):
        if lie(q,'right') or s.boxed(): break
    quiet(6,40); need(way(0x391,0x392,0x38e),'the morning'); s.bad.clear(); s.go((24,22)); s.leave(to=2); p.run('down',20); s.loaded(); far(29,100); slide((456,1606)) if s.map==2 else 0; hold('left',lambda:False,60); arrive(); need(s.map==0x3a9,'the port')
    for _ in range(3):
        if s.map==0x3ac: break
        s.chat(); s.story(); quiet(3,12)
    need(s.map==0x3ac,'on board')
@leg
def ship():          # Elle is silent; sleep; the ghosts of the ship; land
    TN.CLAWS=TN.swim=TN.rocspear=True; s.chat(); s.story(); quiet(3,12); s.bad.clear(); need(way(0x3ac,0x41c),'the cabin'); need(way(0x41c,0x41d),'the store'); s.loot(); s.story(); need(way(0x41d,0x41c),'back')
    for q,d in (((5,5),'right'),((5,5),'left'),((3,5),'right')):
        if lie(q,d): break
    quiet(5,40); s.bad.clear(); s.leave(k=0); p.run('',20); s.loaded(); s.story(); quiet(3,14); need(s.map==0x3ad,'a scream on deck'); guarded(); s.bad.clear(); s.go((36,21)); s.story(); quiet(2,8); G=lambda:[o for o in s.objects() if o['pc']>>16==0x8e]
    for _ in range(80):
        if s.map!=0x3ad or not G(): break
        s.fight(lim=500); s.story(lim=400)
        if not 27<=s.pos[0]<=37: s.bad.clear(); s.go((33,20))
    need(not G(),'the ghosts are gone'); quiet(3,14); s.bad.clear(); s.go((32,20)); o=next((o for o in s.objects() if o['pc']>>16==0x8b and not o['f']&0x8000),None)
    if o: s.talk(o['a'])
    s.story(); quiet(3,14); s.bad.clear(); s.leave(k=0); s.loaded(); s.story(); need(s.map==0x41c,'to bed again'); quiet(2,8)
    for q,d in (((5,5),'left'),((3,5),'right')):
        if s.busy() or lie(q,d): break
    quiet(8,40); s.bad.clear(); s.leave(k=0); p.run('',20); s.loaded(); s.story(); need(s.map==0x3aa,'the new world'); s.chat(); s.story(); quiet(2,8); need(have('Royal'),"the princess's letter")
LOGID=0x5e
def slime(q,lim=3000):          # the big one splits into four small ones; those carry the logs
    big=lambda:[o for o in s.objects() if 0x98e100<=o['pc']<0x98e220 and 0<s.w(0x1102a+o['a'])<200 and abs(o['t'][0]-q[0])<8 and abs(o['t'][1]-q[1]+2)<8]; small=lambda:[o for o in s.objects() if 0x98e2d0<=o['pc']<0x98e350]
    t=p.f; idle=0
    while p.f-t<lim and idle<12:
        if s.boxed() or s.caption().strip(): s.story(lim=200)
        S_=small()
        if S_:
            idle=0; o=min(S_,key=lambda o:abs(o['x']-s.px[0]-8)+abs(o['y']-s.px[1]-16)); dx,dy=o['x']-s.px[0]-8,o['y']-s.px[1]-4
            if abs(dx)<26 and abs(dy)<26: s.hit(o)
            else: p.run((('right ' if dx>8 else 'left ' if dx<-8 else '')+('down' if dy>8 else 'up' if dy<-8 else '')).strip(),4)
        elif [o for o in s.objects() if 0x85e380<=o['pc']<0x85e500]:          # what fell lies there for a while
            idle=0; o=next(o for o in s.objects() if 0x85e380<=o['pc']<0x85e500); dx,dy=o['x']-s.px[0]-8,o['y']-s.px[1]-4; b=(('right ' if dx>3 else 'left ' if dx<-3 else '')+('down' if dy>3 else 'up' if dy<-3 else '')).strip(); z=s.px; p.run(b,3)
            if s.px==z: p.run({0:'left',1:'up',2:'right',3:'down'}[p.f//3%4],8)
        elif big(): idle=0; s.fight(lim=60)
        else: idle+=1; p.run('',8)
def regumin():          # out of the forest and in again: the creatures are back in their stumps
    s.bad.clear(); s.leave(k=0); p.run('',10); t=p.f
    while s.map==2 and p.f-t<1500:
        slide((3074,1280)); 
        for d in ('down','up','left','right'):
            if s.map!=2: break
            p.run(d,3)
    s.loaded(); s.story(lim=300); return s.map==0x2d2
def lognum():          # how many he carries: the bag is a list of (thing, number)
    return next((int(p.ram[a+1]) for a in range(0x18000,0x18080,2) if p.ram[a]==LOGID),0)
def logs(n,visits=150,save=None):          # Gumin: about one small creature in fifty has a log; the stump near the entrance is the quickest
    for v in range(visits):
        if lognum()>=n: return True
        p.run('',1+v*13%37); s.bad.clear(); s.go((12,20)); slime((12,20))          # not always at the same beat
        if v%5==0: print('  visit',v,'logs',lognum(),p.f,flush=True); save and p.save(save)
        if not regumin(): return False
    return lognum()>=n
@leg
def freedom():          # the pub's Magirock; Perel and his board; the four friends: Anita is looking for Will
    TN.CLAWS=TN.swim=TN.rocspear=True; s.bad.clear(); need(way(0x3aa,0x41b),'the pub'); s.loot(); s.story(); need(way(0x41b,0x3aa),'out'); s.bad.clear(); s.go((40,3)); s.leave(k=0); p.run('up',20); s.loaded(); far(203,102); hold('up',lambda:False,120); arrive(); need(s.map==0x34b,'Freedom')
    for _ in range(12):          # neither the drinks nor the lottery
        if s.flag(0x9a): break
        o=next((o for o in s.folk() if 0x8b9100<=o['pc']<0x8b9400),None)
        if o: s.bad.clear(); s.talk(o['a']); s.story()
        quiet(3,10)
    need(s.flag(0x9a),'Perel'); need(way(0x34b,0x34c),"Eddy's machine"); s.chat(); s.story(); need(way(0x34c,0x34b,0x34d),"Bell's favour"); s.chat(); s.story(); need(way(0x34d,0x34b,0x34e),'the friends'); s.story(); quiet(3,12); s.chat(); s.story(); need(way(0x34e,0x34b),'out')
@leg
def nirlake():          # Amanda has somebody else; Will's shop: his diary, Anita, the Tin Sheet
    TN.CLAWS=TN.swim=TN.rocspear=True; s.bad.clear(); s.leave(k=9); p.run('down',20); s.loaded(); far(202,95); far(198,93); hold('up',lambda:False,120); arrive(); need(s.map==0x3ae,'Nirlake'); s.chat(); s.story()
    need(way(0x3ae,0x3b7),'Amanda'); s.chat(); s.story(); need(way(0x3b7,0x3ae,0x3af,0x3b9),"Will's shop"); s.chat(); s.story(); s.loot(); s.story(); quiet(2,8); need(have('Tin Sheet'),'the Tin Sheet'); need(way(0x3b9,0x3af,0x3ae),'back')
@leg
def gumin():          # nine logs for a bridge
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.leave(to=2); s.loaded(); p.run('down',12); slide((3150,1492),(3130,1482)); far(193,81); t=p.f
    while s.map==2 and p.f-t<3000:
        slide((3074,1280))
        for d in ('down','up','left','right'):
            if s.map!=2: break
            p.run(d,3)
    arrive(); need(s.map==0x2d2,'Gumin'); need(logs(9,250),'nine logs')
turnin=[0]
def fish(lim=30000,log=False):          # the big fish of the Mermaid Tower; his two companions cannot be hurt
    f=p.f; m=s.map; big=lambda:next((o for o in s.objects() if o['pc']>>8 in range(0x8eec,0x8eef) and 0<s.w(0x1102a+o['a'])<1000),None); gone=0; hl=None
    while p.f-f<lim:
        if s.map!=m: return False
        if s.boxed(): s.text(); continue
        o=big()
        if o is None:
            gone+=1; p.run('',10)
            if gone>40: return True
            continue
        gone=0; h=s.w(0x1102a+o['a'])
        if log and h!=hl: print('  hp',h,s.px,(o['x'],o['y']),hex(o['pc']),hex(o['f']),p.f-f,flush=True)
        hl=h
        if s.px[1]<80: p.run('down',6); continue
        dx,dy=o['x']-s.px[0]-8,o['y']-s.px[1]-4
        if abs(dx)<44 and abs(dy)<28 or abs(dx)<24 and abs(dy)<44: s.hit(o); continue
        # he flees from a face and comes to a back: turn away from him and wait; not at the wall
        x,y=s.px
        if not(120<x<400 and 110<y<330) and turnin[0]<=0: turnin[0]=30
        if turnin[0]>0: turnin[0]-=1; p.run((('right ' if x<200 else 'left ' if x>320 else '')+('down' if y<170 else 'up' if y>280 else '')).strip(),3); continue
        d=('left' if dx>0 else 'right') if abs(dx)>abs(dy) else ('up' if dy>0 else 'down'); p.run(d,1); p.run('',5)
    return False
from collections import deque
def pg(x,y,n=200):
    t=p.f; st=0
    while p.f-t<n:
        a,b=s.px; dx,dy=x-a,y-b
        if abs(dx)<=3 and abs(dy)<=3: return True
        d='right' if dx>3 else 'left' if dx<-3 else 'down' if dy>3 else 'up'
        p.run(d,2); st=st+1 if s.px==(a,b) else 0
        if st>12: return False
    return False
def floorway(goal,ok=lambda v:0x20<=(v&0xfff)<=0x2f):          # over the tiles that are floor, for a room whose hole swallows him
    W_,H_=s.size; g=np.frombuffer(s.ground(),dtype=np.uint16).reshape(H_,W_); free=lambda x,y:0<=x<W_ and 0<=y<H_ and ok(int(g[y,x]))
    x0,y0=s.pos; st=min(((x,y) for y in range(H_) for x in range(W_) if free(x,y)),key=lambda q:abs(q[0]-x0)+abs(q[1]-y0)); Q=deque([st]); came={st:None}
    while Q:
        q=Q.popleft()
        if q==goal: break
        for d in ((1,0),(-1,0),(0,1),(0,-1)):
            r=(q[0]+d[0],q[1]+d[1])
            if r not in came and free(*r): came[r]=q; Q.append(r)
    if goal not in came: return None
    w=[]; q=goal
    while q: w.append(q); q=came[q]
    return w[::-1]
def feel(z,step=8,lim=3000,last=False,near=20):          # over the map to the pixel z: short steps from saved points, the nearest place first. For coasts, where the ground sends him sideways
    import heapq
    k=lambda:(s.px[0]//step,s.px[1]//step); d=lambda q:abs(q[0]-z[0])+abs(q[1]-z[1]); base=p.hist; p.hist=[]; p.save('feel0'); Q=[(d(s.px),0,0)]; seen={k()}; n=0          # (the record of all buttons so far is long: set aside meanwhile)
    while Q and n<lim:
        _,g,i=heapq.heappop(Q)
        for b in ('down','right','left','up'):
            p.load('feel%d'%i); p.run(b,step)
            if s.map==2 and k() in seen or s.map!=2 and not last: continue
            seen.add(k()); n+=1; there=s.map!=2 or d(s.px)<=near
            if there: p.hist=base+p.hist; s.log('felt the way to',s.px,'in',n,'steps'); return True
            p.save('feel%d'%n); heapq.heappush(Q,(d(s.px)+(g+1)*2,g+1,n))
    p.load('feel0'); p.hist=base; s.log('no way felt to',z,'nearest',min(((abs(x*step-z[0])+abs(y*step-z[1])),x*step,y*step) for x,y in seen),'places',n); return False
def shore(*Q):          # over the surface by way of these cells
    soil()
    for i,q in enumerate(Q):
        if s.map!=2: return
        z=(q[0]*16+8,q[1]*16+8); p.save('shore'); r=s.trek(z,wall=WALL,cell=8)
        if s.map==2 and r is not None: continue
        if s.map!=2 and i==len(Q)-1: return          # there
        p.load('shore'); need(feel(z,last=i==len(Q)-1),'the shore at %s'%(q,))
def colorado_in():
    slide((3112,1735),(3104,1714))
    for d in ('up','down','left','right','up'):
        if s.map!=2: break
        p.run(d,4)
    arrive(); need(s.map==0x78,'the Colorado')
@leg
def colorado():          # nine logs, a bridge with a Magirock in its middle
    TN.CLAWS=TN.swim=TN.rocspear=True; s.bad.clear(); s.leave(k=0); s.loaded(); p.run('down',20); far(195,109)
    if s.map==2: colorado_in()
    else: arrive()
    need(s.map==0x78,'the Colorado'); s.box('Item','Log')
    for _ in range(4):
        if not lognum(): break
        o=next(iter(s.folk()),None)
        if o: s.bad.clear(); s.talk(o['a']); s.story(); quiet(2,8)
    need(not lognum(),'he has the logs'); s.leave(k=0); s.loaded(); p.run('right',24); colorado_in(); s.bad.clear(); s.loot(); s.story(); s.bad.clear(); s.go((3,8)); need(s.leave(k=1) is True,'over the bridge'); s.loaded(); p.run('left',10)
@leg
def liotto():          # along the shore, through Guiana to the town of carnival; Meilin on the hill; a night; whom he saw there
    TN.CLAWS=TN.swim=TN.rocspear=True; shore((189,114),(188,118),(188,121),(192,122),(192,126),(197,128),(199,131),(202,132)); arrive(); need(s.map==0x208,'Guiana'); s.bad.clear(); s.leave(k=1); s.loaded(); p.run('right',8); shore((218,141),(221,146),(221,153)); hold('down',lambda:False,160); arrive(); need(s.map==0x3bc,'Liotto')
    for _ in range(4):
        o=next((o for o in s.folk() if o['pc']>>8==0x96dd),None)
        if not o: break
        s.bad.clear(); s.talk(o['a']); s.story(); quiet(2,8)
    s.bad.clear(); need(way(0x3bc,0x3bd),'the hill'); s.story(); quiet(3,14); s.bad.clear(); s.leave(k=0); p.run('',10); s.loaded(); need(way(0x3bc,0x3c1),'the inn'); s.chat(); s.story(); s.bad.clear(); s.leave(k=1); p.run('',10); s.loaded(); s.story(); need(s.map==0x3c2,'the bed')
    for q in ((19,6),(18,6),(19,7)):
        if lie(q,'left'): break
    quiet(5,40); s.bad.clear(); s.leave(k=0); p.run('',10); s.loaded(); s.story(); s.bad.clear(); s.leave(k=0); s.loaded(); s.story(); need(way(0x3bc,0x3bd),'the hill at night'); s.story(); quiet(3,20); need(way(0x3bd,0x3bc),'down again')
def climbout():          # from the big fish up to the mermaids; after every door first a step away from it
    for n in range(24):
        m=s.map
        if m==0x21d: return s.map==0x21d
        if m==0x220: s.bad.clear(); s.go((7,5)); p.run('up',60)
        elif m==0x21f:
            p.run('down',26)
            if s.map!=m: s.loaded(); continue
            s.bad.clear(); s.leave(k=0)
        elif m==0x21e:
            p.run(('down','left','right')[n%3],26)
            if s.map!=m: s.loaded(); continue
            p.run('down',20)
            if s.map!=m: s.loaded(); continue
            s.bad.clear(); s.go((3,14)); s.bad.clear(); s.leave(k=0)
        s.loaded()
    return s.map==0x21d
@leg
def mermaid():          # the captain's boat for whoever beats the monsters of the Mermaid Tower
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.leave(k=0); s.loaded(); p.run('down',20)
    if s.map==2: slide((3552,2500),(3552,2514)); hold('down',lambda:False,40)
    arrive(); need(s.map==0x3ab,'the port')
    for k in range(10):
        if s.map!=0x3ab: break
        s.bad.clear(); s.chat() if k<2 else s.go((17,9) if k%2 else (17,11)); s.story(); quiet(4,20)
        o=next((o for o in s.folk() if o['pc']>>8 in(0x96e9,0x96ea)),None)
        if o and s.map==0x3ab: s.talk(o['a']); s.story(); quiet(6,30)
    need(s.map==0x21c,'Mermaid Tower'); s.bad.clear(); s.leave(k=1); p.run('',30); s.loaded(); s.story()
    for m in (0x21d,0x21e): need(s.map==m,hex(m)); s.bad.clear(); s.leave(k=1); p.run('',20); s.loaded(); s.story()
    need(s.map==0x21f,'the fourth floor'); s.fight(lim=2500)
    for _ in range(12):
        if s.map==0x21f: s.bad.clear(); s.leave(k=1); p.run('down',60); s.loaded()
        if s.map==0x220 and fish(12000): break
    need(s.map==0x220,'the big fish'); quiet(4,20)
    need(climbout(),'the mermaids'); s.loaded(); p.run('down',30); s.chat(); s.story(); s.loot(); s.story(); need(have('Engagement') and have('SeaSpear'),'the ring and the spear')
    s.bad.clear(); s.leave(k=0); p.run('',30); s.loaded(); need(s.map==0x21c,'the top'); pg(376,170); w=floorway((22,41)); need(w,'a way over the floor')
    for q in w:
        if s.map!=0x21c: break
        pg(q[0]*16,q[1]*16)
    need(s.map==0x21c,'not into the hole'); p.run('down',90); p.run('',60); s.loaded(); s.story(); quiet(3,16); need(s.map==0x3ab and have('Boat'),'a boat')
def lakes():          # on foot from the port to the Great Lakes: through Guiana, along the shore, over the Colorado. (Not in the list: the boat goes there now. Written in the cloud, walked once on a bench from leg_mermaid; inside the cavern nothing is written yet)
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.go((29,3)); p.run('up',60); arrive(); need(s.map==2,'out of the port')
    shore((222,150),(221,146),(218,141),(207,133),(204,132)); arrive(); need(s.map==0x208,'Guiana'); s.bad.clear(); s.leave(k=0); s.loaded(); p.run('left',8)
    shore((199,131),(197,128),(192,126),(192,122),(188,121),(188,118),(189,114),(190,108),(192,107)); arrive(); need(s.map==0x78,'the Colorado'); s.bad.clear(); s.leave(k=0); s.loaded(); p.run('right',12)
    shore((198,102),(202,95),(202,90),(202,87)); arrive(); need(s.map==0x21b,'the Great Lakes')
# -- the boat
SEA={170,171}|set(range(182,192))          # pictures of the world file the boat sails on; reefs and ice floes are not among them
def boatway(goal,a=None):
    import heapq
    E=s.earth(); a=a or (s.px[0]//16,s.px[1]//16); H=[(0,a)]; W={a:(0,None)}
    ok=lambda q:int(E[q[1]%256,q[0]%256]) in SEA or q==goal or q==a
    while H:
        c,q=heapq.heappop(H)
        if q==goal: break
        if c>W[q][0]: continue
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n=((q[0]+dx)%256,(q[1]+dy)%256)
            if not ok(n): continue
            d=c+1+2*sum(not ok((n[0]+i,n[1]+j)) for i in(-1,0,1) for j in(-1,0,1))
            if n not in W or d<W[n][0]: W[n]=(d,q); heapq.heappush(H,(d,n))
    if goal not in W: return None
    P=[]; q=goal
    while q: P.append(q); q=W[q][1]
    P=P[::-1]; return [P[0]]+[b for a_,b,c_ in zip(P,P[1:],P[2:]) if (b[0]-a_[0],b[1]-a_[1])!=(c_[0]-b[0],c_[1]-b[1])]+[P[-1]]
def boat(goal,lim=9000):          # sails to a cell of the world map
    t=p.f
    for _ in range(6):
        w=boatway(goal); need(w,'a way over the sea to %s'%(goal,)); bad=False
        for x,y in w[1:]:
            gx,gy=x*16+8,y*16+8; still=0; t1=p.f
            while p.f-t<lim and s.map==2:
                a=s.px; dx,dy=(gx-a[0]+2048)%4096-2048,(gy-a[1]+2048)%4096-2048
                if abs(dx)<=12 and abs(dy)<=12: break
                if p.f-t1>700: bad=True; break
                d=('right' if dx>0 else 'left') if (abs(dx)>abs(dy))==(still%2==0) else ('down' if dy>0 else 'up')
                p.run(d,3); still=still+1 if s.px==a else 0
                if still>12: bad=True; break
            if bad or s.map!=2: break
        if not bad: return
    need(False,'the boat at %s'%(goal,))
def outside():          # on the world map, his place already the one there
    for _ in range(20):
        p.run('',20)
        if s.map==2 and s.px[1]>600: break
    p.run('',20)
def nudge(way,n=12):          # the last steps into a place on the surface: in these directions first, then feeling round it
    for d in way.split()+'right down right down left down left up right right down right up up left left left down down down'.split():
        for _ in range(3):
            if s.map!=2: return True
            p.run(d,n)
    return s.map!=2
def land(to):          # from the boat to the shore and in
    p.save('shore')          # the landing place is a few dots wide: try a little beside it as well
    for d,n in (('',0),('left',4),('right',6),('left',8),('right',12),('down',6)):
        if d: p.load('shore'); p.run(d,n)
        for _ in range(6):
            p.run('up',30)
            if s.map!=2: break
        s.loaded()
        if s.map==to: break
    need(s.map==to,'landing at %x'%to); p.run('',180); s.bad.clear()          # the room appears late after the sea
def stones(goal,n=40):          # to a place through rocks (kind 6) that he lifts and throws away
    o=set(s.open_)
    for _ in range(n):
        s.bad.clear()
        if s.path(goal) is not None: return s.go(goal)
        p.run('',1); s.open_=o|{6}
        try: w=s.path(goal)
        finally: s.open_=set(o); p.run('',1)
        if w is None: return 'no way'
        c=s.pos; W=[c]
        for q in w: need(q in D,'a plain step'); c=(c[0]+D[q][0],c[1]+D[q][1]); W.append(c)
        i=next((k for k,q in enumerate(W) if s.kind(*q)==6),None)
        if i is None: return 'no rock'
        a,b=W[i-1],W[i]; s.go(a); d={v:k for k,v in D.items()}[(b[0]-a[0],b[1]-a[1])]
        p.run(d,14); p.run('',4); p.run('a',4); p.run('',34); p.run('a',4); p.run('',40)
    return 'too many'
def dive(at):          # under water at the bubbles (Air Herb): A while he is right on them
    for k in range(6):
        s.bad.clear(); s.go(at); p.run('',12); q=s.px; p.run('a',6); p.run('',60); a=s.px
        if abs(a[0]-q[0])+abs(a[1]-q[1])>24:
            for _ in range(60):
                b=s.px; p.run('',12)
                if s.px==b: break
            s.loaded(); p.run('',30); return
        p.run(('up','left','right','down')[k%4],6)
    need(False,'the dive at %s'%(at,))
def thru(*K):          # through these exits (their numbers) one after another
    for k in K:
        m=s.map; s.bad.clear(); need(s.leave(k=k) is True,'exit %d of %x'%(k,m)); s.loaded(); s.story(lim=600)
def enter(*R):          # through the doors to these rooms
    for r in R: s.bad.clear(); need(s.leave(to=r) is True,'to %x'%r); s.loaded(); p.run('',20)
def outof(m):
    for _ in range(6):
        if s.map==m: return
        s.bad.clear(); s.leave(k=0); s.loaded(); s.story(lim=300)
    need(False,'out to %x'%m)
@leg
def southpole():          # by boat to the south: Life Potion and Sea Mail; then to Freedom
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.go((30,3)); p.run('up',90); s.loaded(); p.run('',60); p.run('left',30); slide((3500,2530),(3524,2530),(3524,2550)); p.run('down',60); need(s.map==2,'on the boat'); p.run('down',60)
    boat((132,233)); land(0x2da); stones((27,20)); s.go((26,14)); need(s.pos==(26,14),'up the rope')
    for _ in range(4):
        p.run('up',2); p.run('',3); p.run('up',12); p.run('up b',30); p.run('',30)
        if s.pos[1]<10: break
        s.bad.clear(); s.go((26,14))
    thru(1); s.loot(); s.story(); need(have('Mail'),'the Sea Mail'); thru(0)
    if s.map==0x2da: thru(0)
    need(s.map==2,'out of the cave'); p.run('down',60); boat((204,107)); land(0x3aa)
@leg
def servas():          # the ring for Servas at the Great Lakes
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.story(); s.bad.clear(); s.leave(to=2); s.loaded(); p.run('',60); p.run('left',50); s.trek((202*16+8,88*16+8)); need(s.map==2,'before the cave')
    for k in range(8):
        for d,n in (('down',12),('right',24),('up',40)):
            if s.map==2: p.run(d,n)
        if s.map!=2: break
    s.loaded(); need(s.map==0x21b,'the Great Lakes'); q=n=0
    while q<6 and n<120: z=(s.px,s.pos); p.run('',20); n+=1; q=q+1 if (s.px,s.pos)==z and s.pos[0]<30 and not s.busy() else 0          # he walks up to Servas by himself; wait until he stands
    s.story(lim=900); s.go((8,23)); need(s.map==0x21b and s.box('Item','Engag') and s.map==0x21b,'the ring in hand')
    for _ in range(3): p.run('up',16); p.run('a',4); p.run('',40); s.story()
    thru(1); need(s.map==0x23a,'the cavern')
@leg
def herb():          # the Air Herb among the frogs
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); p.run('',60); thru(1); s.loot(); s.story(); need(have('Herb'),'the Air Herb')
    if s.map==0x23b: thru(0)
    need(s.map==0x23a,'back at the lake')
@leg
def anchor():          # two waterfalls; the Magic Anchor on a ledge beside the third
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); dive((14,10)); s.bad.clear(); s.go((36,22))
    for _ in range(12):
        p.run('down',30)
        if s.map!=0x23a: break
    s.loaded(); p.run('',60); need(s.map==0x23c,'the pool'); thru(0,4); need(s.map==0x23d,'the big lake'); s.story(); p.run('',60); p.save('fall')
    for k in range(6):
        for _ in range(14): p.run('down',8)
        for _ in range(26+2*k): p.run('left',8)
        for _ in range(90):
            p.run('down left',4)
            if s.pos[1]>=51: break
        p.run('left',30); s.bad.clear(); s.loot(); s.story()
        if have('Anchor'): break
        p.load('fall'); p.run('',1+k*17)
    need(have('Anchor'),'the anchor'); thru(2)
@leg
def geostaff():          # the frogs' cave, the wall that lets the water in, the lake with the DrgnMail
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); dive((24,124)); thru(2,2); s.loot(); s.story(); need(have('GeoStaff'),'the staff'); thru(2); need(s.map==0x243,'the dripping wall')
    p.save('wall')
    for k in range(16):          # a stone from the floor, thrown at the wall; whatever hits him meanwhile makes him drop it, and the stones do not come back: again from the door
        if k: p.load('wall'); p.run('',5+k*13)
        s.fight(lim=3000); s.bad.clear(); s.go((11,56)); p.run('left',14); p.run('',4); p.run('a',4); p.run('',34); s.go((24,56)); p.run('up',6); p.run('',6); p.run('a',4); p.run('',90)
        if s.map==0x243 and not any(o['pc']==0x91be51 for o in s.objects()): break
    need(s.map==0x243 and not any(o['pc']==0x91be51 for o in s.objects()),'the wall is still whole'); p.run('',560); s.story()
    for _ in range(12):
        p.run('up',12)
        if s.map!=0x243: break
    p.run('',120); s.loaded()
    if s.map==0x243: thru(0)          # not through the fall but out by the door
    s.loot(); s.story(); thru(0)
    for k in range(6):          # somebody waits behind the door and pushes him out again
        if s.map==0x245: thru(1); s.loaded()
        s.fight(lim=1500)
        if s.map==0x246 and s.box('Item','Anchor') and s.map==0x246: s.bad.clear(); s.leave(k=1); s.loaded()
        if s.map==0x247: break
    need(s.map==0x247,'the wide lake')
    dive((48,6)); s.loot(); s.story(); need(have('Mail'),'DrgnMail'); dive((61,8)); thru(3,1,1); need(s.map==0x24b,'behind the fall')
@leg
def hitoderon():          # three starfish that torment the dragon of the lake; Will
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); need(s.box('Weapon','Geo') and s.box('Armor','Drgn'),'staff and mail'); s.bad.clear(); s.go((56,58))
    for _ in range(20):
        p.run('down',20)
        if s.map!=0x24b: break
    s.loaded(); p.run('',100); need(s.map==0x24c,'Hitoderon'); t=p.f
    while s.map==0x24c and p.f-t<200000: s.fight(lim=600); s.story(lim=100)
    need(s.map==0x24b,'the starfish'); 
    for _ in range(6): s.loaded(); s.story(lim=1500); p.run('',60)
    p.run('up',8); p.run('',6); p.run('a',4); p.run('',30); s.story()
    for _ in range(10): p.run('',60); s.loaded(); s.story(lim=900)
    need(s.map==0x3b9,"Will's shop"); s.chat(); s.story()
def aboard():          # Freedom: down the gangplank, on the boat
    s.bad.clear(); s.go((18,6)); p.run('down',60); p.run('',60); s.loaded(); s.story(lim=600); need(s.map==2,'on the boat'); p.run('down',30)
@leg
def shoes():          # the Speed Shoes and the Luck Potion on two islands; Yunkou
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); outof(0x3ae); s.bad.clear(); s.leave(to=2); s.loaded(); s.trek((202*16+8,105*16+8)); nudge('down right down'); s.loaded(); s.story(); need(s.map==0x3aa,'the port of Freedom'); aboard()
    boat((101,137)); land(0x2c4); s.loot(); s.story(); need(have('Shoes'),'the Speed Shoes'); thru(0); p.run('',40); slide((1616,2170)); p.run('down',50)
    boat((99,144)); [p.run('up',30) for _ in range(3)]; s.trek((95*16,139*16)); p.run('up',30); s.loaded(); need(s.map==0x2c5,'the second island'); p.run('',60); s.loot(); s.story(); s.bad.clear(); s.leave(k=0); p.run('down',30); outside(); s.trek((99*16,142*16)); slide((1584,2284)); p.run('down',50)
    boat((104,116)); land(0x3c8); s.story()
@leg
def ginseng():          # Yunkou: Lon, the doctor, Fyda's nightmare, Perel
    TN.CLAWS=TN.swim=TN.rocspear=True; TN.ANSWER=dict(TN.ANSWER,**{'vicious':'down a'})
    enter(0x3cb,0x3cc); s.chat(); s.story(); outof(0x3c8); enter(0x3ce,0x3d0); s.chat(); s.story(); outof(0x3c8); enter(0x3c9,0x3ca); s.chat(); s.story(); outof(0x3c8); enter(0x3cb,0x3cc); s.chat(); s.story(); need(have('Ginseng'),'the Ginseng')
    outof(0x3c8); enter(0x3c9,0x3ca); s.chat(); s.story(); outof(0x3c8); enter(0x3ce,0x3d0); s.box('Item','Ginseng'); p.run('',30); s.bad.clear(); s.go((4,54)); p.run('left',8); p.run('',6); p.run('a',4); p.run('',50); need(s.boxed(),'at her bed'); s.story(lim=5000); q=0
    while q<3: p.run('',60); s.story(lim=1500); q=q+1 if s.map==0x3d0 and not s.busy() and not s.boxed() else 0
    need(s.box('Item','Speed'),'the shoes on'); outof(0x3c8); p.run('',60); s.story(lim=900)
    o=next((o for o in s.objects() if o['pc']>>8==0x8c9b),None); need(o,'Perel'); s.talk(o['a']); s.story(lim=1500); s.bad.clear(); s.leave(k=7); s.loaded(); p.run('',60); s.trek((100*16,113*16)); p.run('up',30); s.loaded(); p.run('',60); need(s.map==0x41e,'Dragoon Castle'); s.story(lim=1500)
    for q in ((31,54),(31,44),(31,30)): s.bad.clear(); s.go(q); s.story(lim=1200)
    for _ in range(4): p.run('',60); s.story(lim=900)
    thru(1); need(s.map==0x41f,'inside')
def sneak(k,home=(0x41e,),lim=60,jump=False,fast=False):          # past guards to exit k (or to a cell): short steps from saved moments, waiting or running; a branch in which he is caught is dropped. After Terranigma's Dragoon Castle, whose guards turn at random
    import heapq,time
    m=s.map; e=exits(m)[k] if isinstance(k,int) else None; to=e[4] if e else None; goal=[(x,y) for x in range(e[0],e[0]+e[2]) for y in range(e[1],e[1]+e[3])] if e else [k]; T=time.time(); dist={g:0 for g in goal}; q=deque(goal); W,H_=s.size
    while q:
        c=q.popleft()
        for a,b in D.values():
            n=(c[0]+a,c[1]+b)
            if n not in dist and 0<=n[0]<W and 0<=n[1]<H_ and (s.free(*n) and (s.kind(*n)!=4 or jump) or jump and s.kind(*n) in (10,4)): dist[n]=dist[c]+1; q.append(n)
    dd=lambda:min((dist.get((s.pos[0]+i,s.pos[1]+j),999)+abs(i)+abs(j) for i in(-1,0,1) for j in(-1,0,1)),default=999)
    base=p.hist; p.hist=[]; f0=p.f; p.save('sn0'); Q=[(dd(),0,0)]; seen=set(); n=0
    acts=[(b,'',12) for b in D]+[(b,'run',18) for b in D]+[('','',24),('','',50)]+([(b,'jump',34) for b in D] if jump else [])+([(b,'fast',n_) for b in D for n_ in (15,33)] if fast else [])
    while Q and time.time()-T<lim*(5 if p.__class__ is Play else 1):
        _,g,i=heapq.heappop(Q)
        for b,how,t in acts:
            p.load('sn%d'%i)
            if how: p.run(b,3); p.run('',3)
            if how=='fast': p.run(b,3); p.run(b+' x',t-3)
            elif how=='jump': p.run(b,12); p.run(b+' b',22); p.run(b,12)
            else: p.run(b,t)
            if s.map!=m:
                if s.map==to: p.hist=base+p.hist; s.log('sneaked through, moments',n); s.loaded(); p.run('',30); return
                continue
            if e is None and dd()<=1: p.hist=base+p.hist; return
            key=(s.px[0]//10,s.px[1]//10,(p.f-f0)//(30 if fast else 48))
            if key in seen: continue
            seen.add(key); n+=1; p.save('sn%d'%n); heapq.heappush(Q,(dd()+(p.f-f0)/60,g+1,n))
    p.load('sn0'); p.hist=base; need(False,'past the guards of %x'%m)
def crash(k):          # Speed Shoes (X from a standstill, then hold on) against the hidden door at exit k, and through it
    e=exits(s.map)[k]; m=s.map; door=lambda:any(o['pc']==0x94c829 for o in s.objects())
    for n in range(8):
        if not door(): break
        R=[q for q in s.reach() if e[0]<=q[0]<e[0]+e[2]]; y=min(q[1] for q in R); y1=max(q[1] for q in R if q[1]<=y+7); s.bad.clear(); s.go((e[0]+1,y1)); w=e[0]*16+e[2]*8-8
        for _ in range(40):          # right before the middle of the door
            if abs(s.px[0]-w)<=1: break
            p.run('right' if s.px[0]<w else 'left',1)
        p.run('',10+5*n); p.run('up x',20); p.run('up',60); p.run('',40)
        if s.map!=m: s.loaded(); return
    thru(k); need(s.map!=m,'the hidden door')
def caught():          # lets a guard see him: back at the gate, and in again
    import random
    m=s.map; R=sorted(s.reach()); r=random.Random(1)
    for _ in range(40):
        if s.map!=m: break
        s.bad.clear(); s.go(r.choice(R)); p.run('',20)
    need(s.map==0x41e,'at the gate'); s.loaded(); p.run('',60); s.story(lim=600); thru(1); p.run('',30); need(s.map==0x41f,'inside again')
def gap(d,over,start,runs=(24,28,30,32,36,20)):          # a running jump over a pit
    p.save('gap'); back=(start[0]-D[d][0],start[1]-D[d][1])          # one step further back as well; and every run-up if none of the usual ones will do
    for q in (start,back):
        for run in list(runs)+[r for r in range(20,48) if r not in runs]:
            p.load('gap'); s.bad.clear()
            if s.go(q)!='ok': break
            p.run('',8); p.run(d,3); p.run('',3); p.run(d,run); p.run(d+' b',30); p.run(d,14); p.run('',50)
            if over(): return
    need(False,'over the gap')
def scene(lim=30000):          # listens until nothing more is said
    t=p.f; q=0
    while p.f-t<lim and q<4: a=s.pos; s.story(lim=2500); p.run('',60); q=q+1 if s.pos==a and not s.boxed() and not s.busy() else 0
def liftpot(q):          # takes up the pot on tile q
    for d,(a,b) in D.items():
        n=(q[0]-a,q[1]-b); s.bad.clear()
        if s.path(n) is None: continue
        s.go(n); p.run(d,14); p.run('',4); p.run('a',4); p.run('',34)
        if s.kind(*q)!=6: return True
    return False
def sixlights():          # six pots thrown at six candles open the way behind the altar
    for _ in range(12):
        C=[o['t'] for o in s.objects() if o['pc']==0x94c72a]
        if not C: return
        P=[(x,y) for y in range(26,44) for x in range(20,44) if s.kind(x,y)==6]; need(any(liftpot(q) for q in sorted(P,key=lambda q:abs(q[0]-s.pos[0])+abs(q[1]-s.pos[1]))),'a pot'); c=[]
        for x,y in C:
            for i in (2,3,1,4):
                for sx,d in ((1,'left'),(-1,'right')):
                    q=(x+sx*i,y); w=s.path(q)
                    if w is not None and all(s.free(x+sx*j,y) for j in range(1,i)): c.append((len(w),q,d))
        need(c,'a place to throw from'); _,q,d=min(c); s.bad.clear(); s.go(q); p.run(d,4); p.run('',6); p.run('a',4); p.run('',80)
    need(False,'the six lights')
@leg
def dragoon1():          # Dragoon Castle: down to the dungeon and Meilin's trap; Fyda's chain
    TN.CLAWS=TN.swim=TN.rocspear=True
    for k in range(12):          # the guards turn at random: seen, he is back at the gate
        if k: s.loaded(); s.story(lim=600); p.run('',1+k*23); thru(1); p.run('',4)
        s.bad.clear(); s.go((26,36))
        if s.map==0x41f: break
    need(s.map==0x41f,'past the first guards'); sneak(2); sneak((7,28)); gap('up',lambda:s.map==0x431 and s.pos[1]<23,(7,30)); sneak(1); s.bad.clear(); s.go((5,42)); thru(1); crash(1); sneak(1); thru(1); need(s.map==0x42f,'the dungeon')
    s.bad.clear(); s.go((24,24)); s.bad.clear(); s.go((26,11)); p.run('up',30); p.run('',200); s.bad.clear(); s.go((26,21)); s.story(lim=3000); s.bad.clear(); s.go((26,17)); s.story(lim=1500); scene()
    for q in ((23,10),(23,9),(26,9),(21,9)): s.bad.clear(); s.go(q); s.story(lim=900); p.run('up',20); s.story(lim=1500)
    for _ in range(8):
        s.bad.clear(); s.go((23,10)); p.run('up b',26); p.run('up',30)
        if s.pos[1]<8 or s.map!=0x42f: break
    for _ in range(14):
        if s.map!=0x42f: break
        p.run('up',20)
    s.loaded(); need(s.map==0x423,'up the chain'); scene(); thru(0); caught()
@leg
def dragoon2():          # the east: Elle's shade, the library, Meilin's illusion, Perel
    TN.CLAWS=TN.swim=TN.rocspear=True; sneak((51,25)); sneak(3,fast=True); sneak(1,fast=True); need(s.map==0x421,'the platforms'); gap('up',lambda:s.pos[1]<19,(8,27)); s.bad.clear(); s.go((9,11)); s.story(lim=900); p.run('up',30); p.run('',30); s.story(lim=1500); thru(1,1); need(s.map==0x434,'the library')
    for q,d in (((57,17),'up'),((56,17),'up'),((55,16),'right'),((56,18),'up')):
        s.bad.clear(); s.go(q); p.run(d,10); p.run('',4); p.run('a',4); p.run('',40)
        if s.boxed(): break
    scene(); thru(0); need(s.map==0x428,'the hall of chairs')
    for q in ((50,20),(49,25)): s.bad.clear(); s.go(q); s.story(lim=3000)
    for _ in range(2):
        o=next((o for o in s.objects() if o['pc']>>8==0x94d1),None)
        if o: s.talk(o['a']); scene()
    thru(0); gap('down',lambda:s.map!=0x421 or s.pos[1]>=22,(9,13),(40,39,41,38,42,37,43)); thru(0); caught()
@leg
def dragoon3():          # the west: six lights, the switch, the throne room; the way out
    TN.CLAWS=TN.swim=TN.rocspear=True; sneak((12,25)); sneak(1,fast=True); sixlights(); p.run('',120); s.story(lim=600); thru(1); s.bad.clear(); s.go((35,51)); p.run('left',8); p.run('',4); p.run('a',4); p.run('',60); s.story(lim=900); p.run('',60); thru(2); need(s.map==0x42b,'the switch'); crash(1); need(s.map==0x427,'the throne room')
    s.bad.clear(); s.go((16,16)); s.story(lim=2500); p.run('up',10); p.run('a',4); p.run('',40); scene(); thru(0,0); s.story(lim=2500); s.bad.clear(); s.go((6,8)); s.story(lim=2500); thru(0); scene()
    for _ in range(14):
        p.run('right',20)
        if s.boxed(): s.story(lim=1500); break
    s.bad.clear(); s.go((57,40)); s.story(lim=900); s.leave(k=0); s.loaded(); s.story(lim=1500); scene(); need(s.map==0x424,'the cellar'); p.run('left',90) if s.path((51,54)) is None else 0; thru(1); need(s.map==0x425,'the sewer'); s.bad.clear(); s.go((8,7))
    for _ in range(30):
        p.run('down',4); p.run('right',20); s.story(lim=2000)
        if s.map!=0x425: break
    s.loaded(); scene(); need(s.map==0x41e,'out of the castle')
def fly(gx,gy,lim=3000):          # by airplane to a cell of the world map: one direction at a time, two dots a picture
    t=p.f; X,Y=gx*16,gy*16
    while p.f-t<lim:
        a=s.px; dx,dy=(X-a[0]+2048)%4096-2048,(Y-a[1]+2048)%4096-2048
        if abs(dx)<=3 and abs(dy)<=3: return
        d=('right' if dx>0 else 'left') if abs(dx)>3 else ('down' if dy>0 else 'up'); g=abs(dx) if abs(dx)>3 else abs(dy); p.run(d,2 if g<24 else 8)
    need(False,'the flight to %s'%((gx,gy),))
def takeoff():          # from beside the runway: in with A, along it, up
    for _ in range(6):
        p.run('a',6); p.run('',60)
        if s.map==5: break
        p.run('down',12)
    need(s.map==5,'in the airplane'); p.run('up',60); p.run('up r',60); p.run('up',90); p.run('',240)
def touchdown():          # over the runway: down, on it, out with B
    p.run('',30); p.run('l',240); p.run('a',8); p.run('',60); p.run('up l',20); p.run('a',8); p.run('',300); p.run('b',8); p.run('',150); s.loaded(); need(s.map==2,'out of the airplane'); outside()
def cell(cx,cy,to):          # an entrance on the world map, from the cell below it
    s.trek((cx*16+8,(cy+2)*16))
    for _ in range(40):
        d=cx*16-s.px[0]
        if abs(d)<=1 or s.map!=2: break
        p.run('right' if d>0 else 'left',1)
    for _ in range(40):
        p.run('up',2)
        if s.map!=2: break
    arrive(); need(s.map==to,'into %x'%to)
@leg
def airplane():          # by boat to Freedom, Nirlake, Will's airplane
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.story(); s.bad.clear(); s.leave(k=0); p.run('down',20); outside(); s.trek((104*16+8,112*16)); p.run('down',40); s.loaded(); p.run('',40)
    if s.map==0x3c8: s.bad.clear(); s.leave(k=8); outside()
    s.trek((104*16,115*16)); p.run('down',50); boat((204,107)); land(0x3aa); s.story(lim=900); s.bad.clear(); s.leave(k=0); outside(); s.trek((198*16+8,92*16)); hold('up',lambda:s.map!=2,60); s.loaded(); p.run('',60); s.story()
    if s.map==0x34b: s.bad.clear(); s.leave(k=9); p.run('down',20); s.loaded(); far(202,95); far(198,93); hold('up',lambda:False,120); arrive()
    need(s.map==0x3ae,'Nirlake'); need(way(0x3ae,0x3af,0x3b9),"Will's shop"); s.chat(); scene(); need(way(0x3b9,0x3af,0x3ae),'back')
@leg
def mosque():          # the first flight, the snowy town, the laboratory in the lake
    TN.CLAWS=TN.swim=TN.rocspear=True; s.bad.clear(); s.leave(k=1); p.run('down',30); s.loaded(); outside(); far(206,96); p.run('down',30); takeoff(); fly(69,81); touchdown()
    cell(68,73,0x40c); s.loot(); s.chat(); scene(); s.bad.clear(); s.leave(to=2); p.run('down',20); s.loaded(); outside(); s.trek((67*16+8,90*16+8)); arrive(); need(s.map==0x227,'the laboratory')
def switch(x,y):          # a switch on the wall above the cell
    s.bad.clear(); s.go((x,y)); p.run('up',16); p.run('',6); p.run('a',4); p.run('',60); s.story(); p.run('',60)
def pod(x,y):          # into a transporter of the laboratory: from below, with a jump
    for k in range(4):
        s.bad.clear(); s.go((x,y+2))
        for _ in range(20):
            d=x*16-s.px[0]
            if abs(d)<=2: break
            p.run('right' if d>0 else 'left',1)
        p.run('up',6); p.run('up b',30); p.run('up',20); p.run('',150); s.story(lim=600)
        if abs(s.pos[0]-x)>4 or abs(s.pos[1]-y)>4: return
    need(False,'the transporter at %s'%((x,y),))
@leg
def lab1():          # Beruga's laboratory: light, power, the lift down, a pipe to crawl through (L), two transporters
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.leave(k=2); s.loaded(); p.run('',40); need(s.map==0x228,'the dark halls'); switch(9,20); switch(41,47); thru(0); thru(1); need(s.map==0x226,'the lift')
    switch(11,7)
    for _ in range(20):
        p.run('',60); s.story()
        if s.map==0x229: break
    need(s.map==0x229,'one floor down'); s.loaded(); s.bad.clear(); s.leave(k=1); s.loaded(); p.run('',40); need(s.map==0x22a,'the belts'); thru(1,1,3); need(s.map==0x22c,'the transporters'); s.bad.clear(); s.go((45,41)); p.run('up',60)
    for _ in range(40):
        p.run('l up',30)
        if s.pos[1]<=12: break
    p.run('',20); need(s.pos[1]<=14,'through the pipe'); pod(51,26); need(s.pos[0]<44,'the first transporter'); s.bad.clear(); s.go((14,6)); s.leave(k=1); p.run('up',60); s.loaded(); p.run('up',60); s.story(); need(s.map==0x22d,'the next floor')
def lift():          # the right switch: one floor down
    m=s.map; switch(11,7)
    for _ in range(20):
        p.run('',60); s.story()
        if s.map!=m: break
    need(s.map!=m,'the lift goes'); s.loaded(); p.run('',60)
def atk2(kind,d):          # one blow: standing, a jump and a thrust, or at a run
    if kind=='stand': p.run(d,2); p.run(d+' a',3); p.run('',20)
    elif kind=='jump': p.run('b',4); p.run(d,8); p.run(d+' a',4); p.run('',34)
    elif kind=='dash': p.run(d,3); p.run('',3); p.run(d,10); p.run(d+' a',4); p.run('',34)
REACH={'stand':30,'jump':44,'dash':64}
def jumpers(kind,T=1500):          # beat what is in the room with this kind of blow only; leaves out who cannot be reached or hurt
    f=p.f; D_=[]; no={}
    while p.f-f<T:
        s.heal()
        if s.boxed(): s.story(lim=300)
        hx,hy=s.px; E_=sorted([o for o in s.foes() if 20<s.w(0x1102a+o['a'])<1000 and no.get(o['a'],0)<9],key=lambda o:abs(o['x']-hx)+abs(o['y']-hy))
        if not E_: break
        for o in E_:
            a=o['a']; dx,dy=o['x']-hx,o['y']-hy
            if abs(dx)+abs(dy)>100:
                r=s.near(o)
                if r is None: no[a]=no.get(a,0)+1; continue
                break
            if abs(dx)>=abs(dy): d='right' if dx>0 else 'left'; off=dy; q='down' if dy>0 else 'up'; dist=abs(dx)
            else: d='down' if dy>0 else 'up'; off=dx; q='right' if dx>0 else 'left'; dist=abs(dy)
            no[a]=no.get(a,0)+.1
            if abs(off)>6: p.run(q,3)
            elif dist>REACH[kind]+12: p.run(d,3)
            else:
                h=s.w(0x1102a+a); atk2(kind,d); v=s.w(0x1102a+a); hit=h-v if v<=h else h; D_.append(hit); no[a]=0 if hit else no[a]+1
            break
        else: p.run('',4)
    return D_
@leg
def train26():          # the guard robot below: at level 24 every blow takes 1 or 2 of 620, at 26 it is a fight. Here the SeaSpear and a jump take 100 of the robots' 285
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); need(s.map==0x22d and s.box('Weapon','Sea'),'the SeaSpear'); f=p.f
    for k in range(60):
        s.bad.clear(); jumpers('jump',5000); s.log('train',hex(s.map),XPV(),'level',int(p.ram[0x656]),p.f-f)
        if p.ram[0x656]>=26 and s.map==0x22d: break
        s.bad.clear(); m=s.map; s.leave(k=0 if m==0x22d else 1); s.loaded(); p.run('',20); need(s.map!=m,'the next room')
    need(p.ram[0x656]>=26,'level 26'); p.run('',60); s.story(); need(s.box('Weapon','Geo'),'the GeoStaff')
@leg
def lab2():          # the switch above, the block from its other side, back down the pipe, the lift
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.fight(lim=2500); switch(25,8); s.bad.clear(); s.leave(k=1); p.run('down',60); s.loaded(); p.run('',30); p.run('down',160); p.run('',30); need(s.map==0x22c and s.pos[1]>=9,'the block pushed away'); s.fight(lim=1500); s.bad.clear(); s.go((45,14)); p.run('down',50)
    for _ in range(40):
        p.run('l down',30)
        if s.pos[1]>=39: break
    p.run('',20); need(s.pos[1]>=37,'back through the pipe'); thru(0,2,0,0); s.bad.clear(); s.leave(k=0); s.loaded(); p.run('',60); need(s.map==0x226,'the lift'); lift(); need(s.map==0x22e,'the floor with the belts')
def beltpod(x,y,leads):          # a transporter behind a belt that runs to the left: beside it to the right, drift, jump
    for lead in leads:
        p.save('belt')
        for _ in range(60):          # against the belt by jumps
            if s.px[0]>x*16+lead+14: break
            p.run('right',4); p.run('right b',24); p.run('',2)
        for _ in range(200):
            if s.px[0]<=x*16+lead: break
            p.run('left' if s.px[0]>x*16+40 else '',1)
        p.run('up',6); p.run('up b',30); p.run('up',10); p.run('',150)
        if abs(s.pos[1]-y)>8: return
        p.load('belt')
    need(False,'the transporter behind the belt')
@leg
def lab3():          # the belts, three transporters to the computer, BLOODY MARY, back, the lift to the last floor
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.go((28,8)); s.fight(lim=1500); s.bad.clear(); s.go((28,7)); p.run('',90); beltpod(44,5,(3,2,4,1,5,6)); need(s.pos[1]>20,'over the belt')
    for k in range(12):
        p.run('right',4); p.run('right b',24)
        if s.pos[0]>=22: break
    p.run('down right',40); pod(27,34); pod(34,36)
    for k in range(3):          # he logs in twice: the first time Yomi names the password
        s.bad.clear(); s.go((55,9))
        for _ in range(30):
            d=880-s.px[0]
            if abs(d)<=1: break
            p.run('right' if d>0 else 'left',1)
        p.run('up',40); p.run('',6); p.run('a',4); p.run('',50)
        q=0
        for _ in range(90):          # pages turn with A, the lists of topics close with B
            w=str(s.words()) if s.boxed() else ''; q=0 if w else q+1
            if q>6: break
            p.run('b' if 'Dawn' in w or 'Access' in w else 'a' if w else '',4); p.run('',50)
        s.story(lim=600)
        if k: break
    p.run('down',30); pod(50,21); pod(34,53); s.bad.clear(); s.go((18,28)); p.run('',10); beltpod(11,26,(4,3,5,2,6,8,0)); need(s.pos[1]<14,'back over the belt'); s.bad.clear(); s.go((5,46)); s.leave(k=0); s.loaded(); p.run('',60); need(s.map==0x226,'the lift'); lift(); need(s.map!=0x22e,'the last floor')
def to_px(x,y,n=150,near=3):          # to a place in pixels; where something is in the way, round it on the other axis
    q=0; side=0
    for _ in range(n):
        hx,hy=s.px; dx,dy=x-hx,y-hy
        if abs(dx)<=near and abs(dy)<=near: return True
        if side>0: p.run(way_,2); side-=1; continue
        k=[]
        if abs(dx)>near-1: k.append('right' if dx>0 else 'left')
        if abs(dy)>near-1: k.append('down' if dy>0 else 'up')
        p.run(' '.join(k),2); q=q+1 if s.px==(hx,hy) else 0
        if q>2: way_=('left' if hx<256 else 'right') if abs(dy)>=abs(dx) else 'down'; side=9; q=0
    return False
def robot(lim=60000,log=False):          # Beruga's guard: three feet of 620 each; from below, a jump and a thrust upward. A foot that is done smokes and takes nothing more
    H=lambda a:s.w(0x1102a+a); t=p.f; m=s.map; n=0; hit=0; seen=0
    while s.map==m and p.f-t<lim and int(p.ram[0x4a8])&7!=7:
        s.heal()
        if s.boxed(): s.story(lim=300); continue
        L_=[o for o in s.objects() if 0x99b700<=o['pc']<0x99b7d0 and H(o['a']) and not o['f']&0x8000 and 120<o['y']<430]
        if not L_: (s.go((16,24)) if abs(s.px[0]-256)+abs(s.px[1]-392)>30 else None); p.run('',4); continue
        o=min(L_,key=lambda o:(H(o['a'])>619,abs(o['x']-s.px[0])+abs(o['y']+26-s.px[1]))); h=H(o['a'])
        gx,gy=o['x'],o['y']+26
        if abs(gx-s.px[0])+abs(gy-s.px[1])>70:          # far off: along free cells
            q=s.path((gx>>4,(gy-1)>>4))
            if q: s.step(q[0]); continue
        if not to_px(gx,gy,60): continue
        q=[v for v in s.objects() if v['a']==o['a']]
        if not q or abs(q[0]['x']-s.px[0])>8 or not 14<s.px[1]-q[0]['y']<40: continue
        p.run('b',4); p.run('up',8); p.run('up a',4); p.run('',26); n+=1; hit+=H(o['a'])<h
        if log and n%15==0: print('  ',p.f-t,s.px,s.hp,'blows',n,'landed',hit,[H(a) for a in (0x1540,0x1580,0x15c0)],int(p.ram[0x4a8]),flush=True)
    return int(p.ram[0x4a8])&7==7
@leg
def guard():          # the last floor: the guard robot
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.go((16,22)); p.run('',300); s.story(); need(robot(150000),'the guard robot'); p.run('',500); s.story()
    for k in range(20):          # its seven little ones jump about; the door opens when all are beaten
        s.fight(lim=1500); s.story(lim=300)
        if not [o for o in s.objects() if 0x99af90<=o['pc']<0x99b160]: break
    p.run('',200); s.bad.clear(); s.leave(k=0); s.loaded(); p.run('',60); need(s.map==0x22f,'the last hall')
def plain(want,lim=20000):          # texts without a box: A until the next room
    t=p.f
    while s.map!=want and p.f-t<lim: p.run('a',4); p.run('',26); s.boxed() and s.story(lim=900)
@leg
def beruga():          # he wakes, shows his zombies, calls his robots; NeoTokio is lost; the dream; Lhasa, Kumari: five Starstones
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.leave(k=1); s.loaded(); p.run('',600); s.story(); need(s.map==0x230,'the chamber'); s.go((15,8)); p.run('up',30); p.run('',30); scene()
    s.bad.clear(); s.leave(k=0); s.loaded(); p.run('',800); need(s.map==0x22f,'after him'); s.bad.clear(); s.go((16,30)); p.run('',1600); s.bad.clear(); s.go((9,28)); p.run('left',8); p.run('',20); p.run('a',4); p.run('',60); need(s.boxed(),'Beruga by the tanks'); scene()
    s.bad.clear()
    for q in ((8,25),(8,26),(7,25),(7,25),(9,25),(7,26)):          # the zombie answers only at one place before his tank
        s.go(q); p.run('up',3); p.run('',8); p.run('a',5); p.run('',50)
        if not s.boxed(): p.run('a',5); p.run('',50)
        if s.boxed(): break
    need(s.boxed(),'the zombie'); scene(); s.bad.clear(); s.go((9,28)); p.run('left',3); p.run('',8); p.run('a',5); p.run('',60); need(s.boxed(),'Beruga again')
    t=p.f
    while s.map!=0x94 and p.f-t<20000: s.story(lim=1500); p.run('',30)
    need(s.map==0x94,'the dream'); plain(0x7e); s.loaded()
    for _ in range(8): p.run('',200); s.story()
    for _ in range(3): p.run('right',30); p.run('',20); s.story()
    s.bad.clear(); need(s.map==0x7e and len(s.reach())>9,'out of bed'); s.chat(); s.story(); rt(0x7f,0x82,0x84); s.chat(); s.story(); p.run('',60); s.story(); rt(0x82,0x83,0x79,2); s.loaded(); p.run('',60); need(s.map==2,'out of Lhasa')
doom=lambda: bool(s.w(0x66c)&0x8000)          # the curse of death: a count, then he falls
SORC=lambda: [q for q in s.objects() if 0x8e98a0<=q['pc']<0x8e9a10 and not q['f']&0x8000]
ORB=lambda: [q for q in s.objects() if 0x8e9a10<=q['pc']<0x8e9a5a]
def wary(goal,lim=6000,log=False):          # to a cell past sorcerers: out of the way of their orbs, and a jump and a thrust for whoever is near
    f=p.f; m=s.map; V={'left':(-1,0),'right':(1,0),'up':(0,-1),'down':(0,1)}
    while p.f-f<lim and s.map==m:
        if s.boxed(): s.story(lim=300)
        if s.pos==goal: return True
        hx,hy=s.px; o=sorted([(abs(q['x']-hx)+abs(q['y']-hy),q['x']-hx,q['y']-hy) for q in ORB()])
        if o and o[0][0]<64:
            _,ox,oy=o[0]; c=('left','right') if abs(ox)<abs(oy) else ('up','down'); c=sorted(c,key=lambda d:V[d][0]*ox+V[d][1]*oy)
            for d in c:
                if s.free(s.pos[0]+V[d][0],s.pos[1]+V[d][1]): p.run(d,7); break
            else: p.run('r',4)
            continue
        w=sorted([(abs(q['x']-hx)+abs(q['y']-hy),q['a'],q['x']-hx,q['y']-hy) for q in SORC()])
        if w and w[0][0]<120 and w[0][1] not in s.WEB_:
            _,a,dx,dy=w[0]
            if min(abs(dx),abs(dy))<=9 and max(abs(dx),abs(dy))<=46:
                d=('left' if dx<0 else 'right') if abs(dx)>abs(dy) else ('up' if dy<0 else 'down'); h=s.w(0x1102a+a); atk2('jump',d); s.TRY_[a]=s.TRY_.get(a,0)+1
                if log: print('   blow at',s.pos,h,s.w(0x1102a+a),flush=True)
                if s.TRY_[a]>8: s.WEB_.add(a)
                continue
            q=[(len(L),L) for L in (s.path(((hx+dx)//16+i,(hy+dy-1)//16+j)) for i,j in ((2,0),(-2,0),(0,2),(0,-2))) if L]
            if q: s.step(min(q,key=lambda z:z[0])[1][0]); continue
        L=s.path(goal)
        if not L: s.bad.clear(); p.run('',6); continue
        s.step(L[0])
    return s.pos==goal
TN.WEB_=set(); TN.TRY_={}
def stretches(Q,st='wary',tries=9,log=True,after=None):          # cell after cell; a stretch in which the curse hits him is played again a moment later
    m=s.map
    for g_ in Q:
        p.save(st)
        for a in range(tries):
            if a: p.load(st); s.bad.clear(); TN.WEB_=set(); TN.TRY_={}; p.run('',13*a)
            r=wary(g_,2500) if s.map==m else False
            if r and after and not doom(): r=after()
            if r and not doom(): break
        else: return False
        if log: print('  ',g_,'after',a+1,'tries',p.f,flush=True)
    return True
def duel(lim=2500,r=150):          # beat the sorcerers near him, on the spot: wait for them, dodge or block, strike when they are in reach
    f=p.f
    while p.f-f<lim and not doom():
        hx,hy=s.px; w=sorted([(abs(q['x']-hx)+abs(q['y']-hy),q['a'],q['x']-hx,q['y']-hy) for q in SORC()])
        if not w or w[0][0]>r: return True
        _,a,dx,dy=w[0]; o=[q for q in ORB() if abs(q['x']-hx)+abs(q['y']-hy)<34]
        d=('left' if dx<0 else 'right') if abs(dx)>abs(dy) else ('up' if dy<0 else 'down')
        if min(abs(dx),abs(dy))<=14 and max(abs(dx),abs(dy))<=30: p.run(d,2); p.run(d+' a',3); p.run('',10)
        elif min(abs(dx),abs(dy))<=14 and max(abs(dx),abs(dy))<=46 or o: atk2('jump',d)          # in the air the orb passes below
        else:
            t=s.pos; i=(dx>0)-(dx<0) if abs(dx)>abs(dy) else 0; j=0 if i else (dy>0)-(dy<0)
            if s.free(t[0]+i,t[1]+j): p.run(d,4)
            else: p.run('',4)
    return not doom()
def wizard(way,w=None,lim=5000,log=False):
    f=p.f; n=0
    while s.pos[1]>27 and p.f-f<200 and not doom(): p.run('up',2)
    p.run('up '+way,10); p.run(way,30)
    while p.f-f<lim and SORC() and not doom() and s.map==0x24e:
        q=SORC()[0]; hx,hy=s.px; dx,dy=q['x']-hx,q['y']-hy; o=[o for o in ORB() if abs(o['x']-hx)+abs(o['y']-hy)<70]
        if o:
            ox,oy=o[0]['x']-hx,o[0]['y']-hy
            if abs(ox)<abs(oy): d='left' if ox>0 else 'right'
            else: d='up' if oy>0 else 'down'
            a=s.px; p.run(d,6)
            if s.px==a: p.run({'left':'right','right':'left','up':'down','down':'up'}[d],8)
            continue
        if abs(dy)>7: p.run('down' if dy>0 else 'up',3); continue
        d='left' if dx<0 else 'right'
        if abs(dx)>50: p.run(d,3); continue
        atk2('jump',d); n+=1
    return n
def door_k(k,tries=4):          # through door k of this room, monsters in the way beaten; False if it cannot be done
    m=s.map
    for a in range(tries):
        s.bad.clear(); s.leave(k=k); s.loaded(); p.run('',40); s.story()
        if s.map!=m: return True
        s.fight(lim=900)
    return False
@leg
def japan():          # no way north from Lhasa: over the Indus to Safarium, the gull to Sanctuar, through Colorado to Freedom; the boat to NeoTokio
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); outside(); s.bad.clear(); far(79,108,1); fine(18); arrive(); need(s.map==0x38d,'the Indus'); s.bad.clear(); s.leave(k=0); s.loaded(); s.story(); outside(); fine(1); arrive(); need(s.map==0x53,'Safarium')
    for _ in range(6):
        o=[o for o in s.objects() if 0x989800<=o['pc']<0x989900]
        if o: x,y=o[0]['t']; s.bad.clear(); person(x-1,y-1,x+1,y+1,tries=2); s.story(lim=900); p.run('',120)
        if s.map!=0x53: break
        p.run('',120)
    flight(0x4d); arrive(); s.bad.clear(); s.go((24,44)); p.run('down',70); s.loaded(); s.story(lim=600); need(s.map==0x4c,'Sanctuar'); s.bad.clear(); s.leave(k=0); s.loaded(); need(s.map==2,'out of Sanctuar'); p.run('down',20); outside()
    far(191,108,2); s.map==2 and fine(24); arrive(); need(s.map==0x78,'Colorado'); s.bad.clear(); s.leave(k=0); s.loaded(); need(s.map==2 and s.pos[0]>193,'over the bridge'); outside(); far(204,103,2); arrive(); need(s.map==0x34b,'Freedom')
    s.bad.clear(); s.leave(k=9); s.loaded(); p.run('',30); p.run('down',6); outside()
    for _ in range(60):
        d=204*16+2-s.px[0]
        if abs(d)<=2 or s.map!=2: break
        p.run('right' if d>0 else 'left',1)
    hold('down',lambda:s.map!=2,80); arrive(); need(s.map==0x3aa,'the port'); s.bad.clear(); s.go((18,5)); p.run('down',60); s.loaded(); p.run('',40); need(s.map==2,'on the boat'); boat((120,105)); p.run('right',10); p.run('down',14)
    for X in (1920,1916,1924,1912):          # the pier of NeoTokio is only a few dots wide
        for _ in range(200):
            dx,dy=X-s.px[0],1712-s.px[1]
            if s.map!=2 or (abs(dx)<=1 and abs(dy)<=1): break
            p.run(('right' if dx>0 else 'left') if abs(dx)>1 else ('down' if dy>0 else 'up'),1)
        for _ in range(8):
            p.run('up',8)
            if s.map!=2: break
        if s.map!=2: break
    s.loaded(); s.story(lim=600); need(s.map==0x3d8,'NeoTokio')
@leg
def sewer1():          # the voice in the police station; the door that was locked; the Sewer Key
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.leave(k=0); s.loaded(); p.run('',60); s.story(); need(s.map==0x3d9,'the police station'); s.go((10,23)); p.run('right',4); p.run('',6); p.run('a',5); p.run('',60); scene(); need(have('Transc'),'the transceiver')
    thru(0,4); s.leave(k=4); s.loaded(); p.run('',60); s.story()
    if s.map==0x3e0: s.bad.clear(); s.go((36,5)); p.run('up',20); p.run('a',5); p.run('',60); s.story(); p.run('up',40); s.loaded(); p.run('',60); s.story()
    need(s.map==0x3e3,'behind the locked door'); s.bad.clear(); s.go((55,6)); p.run('up',50); s.loaded(); p.run('',60); s.story(); need(s.map==0x24e,'the sewer')
    need(way(0x24e,0x24f,0x250,0x251,0x252),'the storeroom'); s.loot(); s.story(); need(have('Sewer'),'the Sewer Key')
@leg
def sewer2():          # back, past the sorcerer at the locked door (his orb is death by counting), the holy water, the pond
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.leave(k=0); s.loaded(); p.run('',60); p.run('down b',50); p.run('',840); s.fight(lim=2000); s.bad.clear(); s.go((52,56)); s.box('Item','Sewer'); need(way(0x252,0x251,0x250,0x24f),'back'); s.story()
    for _ in range(20):          # beside the door a blow throws him out again: away from it first, listen then
        if s.map==0x24f:
            p.run('left',50); s.boxed() and s.story(); s.bad.clear(); s.go((8,59)) if s.map==0x24f else 0
            if s.map==0x24f and s.pos[0]<12: s.story()
            if s.map==0x24f and s.pos[0]<12: break
        elif s.map==0x250: s.bad.clear(); s.leave(to=0x24f)
        else: need(way(0x252,0x251,0x250),'back')
    need(s.map==0x24f,'back past the lion'); p.save('sorcerer')
    for a in range(8):
        if a: p.load('sorcerer'); p.run('',17*a)
        s.bad.clear(); s.go((6,35))
        for _ in range(80):
            p.run('up',2)
            if s.map!=0x24f: break
        for k in range(4):
            if k and not SORC() or doom(): break          # (he is not on the list yet in the first pictures)
            wizard('left')
        if s.map!=0x24e or doom(): continue
        s.bad.clear(); s.go((6,21)); p.run('up',20); p.run('a',5); p.run('',40); s.story(); p.run('up',40); s.loaded(); p.run('',60); s.story()
        if s.map!=0x253: continue
        s.bad.clear(); s.loot(); s.story()
        if s.map!=0x253: continue
        if doom(): s.box('Item','H.W'); doom() and (p.run('x',4),p.run('',60),s.story(lim=300))
        if not doom() and door_k(1) and not doom(): break
    need(s.map==0x254 and not doom(),'the pond without the curse')
@leg
def pond():
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); need(stretches(((40,50),(40,38),(40,33),(32,33)),after=duel,tries=16),'the two on the bridge'); p.save('bridge')
    for a in range(14):
        if a: p.load('bridge'); s.bad.clear(); p.run('',9*a)
        p.run('left',3); p.run('',3); still=0
        for _ in range(140):
            q=s.px; p.run('left',3); still=still+1 if s.px==q else 0
            if s.pos[0]<=12 or still>6: break
        if s.pos[0]<=12 and not doom(): break
    need(not doom() and s.pos[0]<=12,'over the bridge'); need(stretches(((12,24),(12,16),(20,15),(25,15),(25,9),(25,5),(16,5),(6,5),(6,14),(6,27),(6,40),(8,55),(8,60)),tries=12),'round the pond'); need(door_k(1) and s.map==0x253,'out of the pond')
@leg
def liem():          # an old friend; the first Starstone
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); scene(6000); need(door_k(3) and s.map==0x255,'after them'); s.bad.clear()
    for _ in range(3): s.loot(); s.story(lim=300); s.fight(lim=600); s.bad.clear()
    need(door_k(1) and s.map==0x256,'the end of the sewer'); scene(20000); s.bad.clear(); s.go((10,7)); scene(20000); need(person(4,6,6,8),'the girl'); scene(20000); need(have('Starstone'),'a Starstone')
HARBOR=[0,0]
def onsea(): return s.map==2 and int(s.earth()[s.px[1]//16%256,s.px[0]//16%256]) in SEA
def at_x(X,n=200):          # sideways to an exact column (the world goes round: a ship that has sailed over its edge counts on beyond 4096)
    for _ in range(n):
        d=(X-s.px[0]+2048)%4096-2048
        if abs(d)<1 or s.map!=2: break
        p.run('right' if d>0 else 'left',1)
def ashore(xs,ylim):          # from the ship north to a beach: places beside each other, until he stands on land above row ylim
    p.save('beach')
    for i,X in enumerate(xs):
        if i: p.load('beach')
        at_x(X)
        for _ in range(16):
            p.run('up',6)
            if s.map!=2: break
        if s.map!=2 or s.px[1]<ylim*16 and not onsea(): HARBOR[:]=[X,s.px[1]]; s.map==2 and outside(); s.bad.clear(); return
    need(False,'the beach')
def aboard2(cx,cy,xs):          # back to the beach from inland: by way of a cell, then down at one of these columns
    walk(cx,cy); p.save('beach')
    for i,X in enumerate(xs):
        if i: p.load('beach')
        at_x(X)
        for _ in range(16): p.run('down',6)
        if onsea(): return
    need(False,'on the ship')
def walk(cx,cy,T=90):          # over the map to a cell, with time to find the way
    soil(); TN.TREK=patient(T); r=s.trek((cx*16+8+s.px[0]//4096*4096,cy*16+8),wall=WALL,cell=8); need(r is not None and s.map==2,'the way to %s'%((cx,cy),))
def upinto(k,xs=range(-8,20,2)):          # into entrance k of the world map from right below it
    e=exits(2)[k]; p.save('below')
    for i,x in enumerate(xs):
        if i: p.load('below')
        at_x(e[0]*16+x); p.run('up',60)
        if s.map!=2: break
    arrive(); need(s.map==e[4],'into %x'%e[4])
def bird(a,b):          # he flies from one stopover to the other
    for _ in range(6):
        person(6,5,8,7); s.story(lim=900); p.run('',120)
        if s.map!=a: break
    flight(b); arrive(); s.bad.clear()
def idols(): return {o['a']:(o['x'],o['y']) for o in s.objects() if o['pc']==0x90fa1d or o['a'] in IDOLS}
IDOLS=set()
def shovel(a,d,to,lim=600):          # push the statue with address a in direction d until its place on that axis is `to`
    ax=0 if d in('left','right') else 1; t=p.f
    while p.f-t<lim:
        r=(to-idols()[a][ax])*(1 if d in('right','down') else -1)
        if r<=0: break
        p.run(d,8 if r>12 else 2 if r>3 else 1)
    p.run('',6); s.bad.clear(); need(abs(idols()[a][ax]-to)<=2,'the statue')
def longscene(lim=40000,idle=700):          # a scene through many rooms: read on until nothing has happened for a while and he can walk
    t=last=p.f; m=None
    while p.f-t<lim:
        if s.map!=m: m=s.map; last=p.f
        if s.boxed(): s.story(lim=1500); last=p.f; continue
        p.run('',30)
        if p.f-last>idle:
            a=s.px; p.run('down',10); p.run('',2); b=s.px; p.run('up',10); p.run('',4)
            if a!=b or s.px!=b: break
            last=p.f-idle//2
    s.bad.clear()
@leg
def sewer3():          # out again, round the pond and over the bridge. Who meets the sorcerers' curse falls, and wakes in the last port: Liotto
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.story(); thru(0,0); need(s.map==0x253,'the sluice'); need(door_k(2) and s.map==0x254,'the pond')
    need(stretches(((6,40),(6,27),(6,14),(6,5),(16,5),(25,5),(25,9),(25,15),(20,15),(12,16),(12,24),(12,33)),tries=12) or s.map==0x3ab,'round the pond'); s.map==0x254 and duel()          # (0x3ab: the curse has caught him, he wakes in Liotto's port)
    s.map==0x254 and stretches(((16,33),(20,33),(24,33),(28,33),(32,33),(40,33),(40,38),(40,50)),after=duel,tries=14)
    for _ in range(4):
        if s.map!=0x254: break
        door_k(0)
    for k in (0,0,0,1):          # sluice, sewer, police station, NeoTokio
        if s.map==0x3ab: break
        s.bad.clear(); s.leave(k=k); s.loaded(); p.run('',40); s.story()
    if s.map==0x3d8: s.leave(k=10); s.loaded(); p.run('down',20); outside(); slide((1920,1690)); p.run('down',50); need(onsea(),'on the ship')
    need(s.map in(2,0x3ab),'out of the sewer'); s.story()
@leg
def astarica():          # by sea to the west coast of South America; the goblet; the priests of another world
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded()
    if s.map==0x3ab: s.bad.clear(); s.go((17,7)); p.run('down',60); s.loaded(); p.run('',40)
    need(s.map==2,'on the ship'); boat((202,166)); ashore((202*16+x for x in (0,4,8,12)),165.8); far(200,142,2); upinto(47); s.bad.clear(); s.go((7,9)); p.run('up',12); p.run('',4); p.run('a',5); p.run('',70); longscene(); need(any(o['pc']==0x90fa1d for o in s.objects()),'the other Astarica')
    for b in ((5,11,7,13),(8,11,10,13),(6,22,8,24)): need(person(*b),'the priests')
    s.bad.clear(); s.go((9,6)); p.run('left',120); s.bad.clear(); thru(1); need(s.map==0x27b,'behind the statue'); a,b=sorted(idols()); IDOLS.update((a,b))
    s.go((3,40)); shovel(a,'right',128); s.go((8,42)); shovel(a,'up',144,2500); s.go((10,8)); shovel(a,'left',64); s.go((4,9)); shovel(a,'up',112,300)
    s.go((13,40)); shovel(b,'left',128); s.go((8,42)); shovel(b,'up',144,2500); s.go((6,8)); shovel(b,'right',192); s.go((12,9)); shovel(b,'up',112,300); p.run('',120); IDOLS.clear(); s.bad.clear(); thru(1); need(s.map==0x27c,'the passage')
    for _ in range(6):
        s.bad.clear(); s.loot(); s.story(lim=300); s.fight(lim=1200)
        if have('HolySuit'): break
    need(have('HolySuit'),'the HolySuit'); need(door_k(1) and s.map==0x27d,'the goblets')
@leg
def goblet():          # who once drank the right one; the second Starstone
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); s.go((8,17)); longscene(); need(person(6,8,10,12),'Elle'); longscene()
    for q in ((8,9),(7,9),(4,9),(11,9)):
        s.bad.clear(); s.go(q); p.run('up',10); p.run('a',5); p.run('',60); longscene(lim=3000)
        if s.map==0x125: break
    need(s.map==0x125,'awake'); s.loot(); s.story(); need(have('Starstone'),'the second Starstone'); s.bad.clear(); s.leave(k=0); s.loaded(); outside()
@leg
def penginea():          # by sea to the other coast, with the bird to Greenland: a flower for a stone
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); p.run('down',24); outside(); aboard2(203,164,[203*16-4,202*16+8,202*16+4,202*16]); boat((211,181)); ashore((211*16+x for x in (0,6,12,-6)),179.5); walk(210,167); upinto(80,range(4,16,2)); need(s.map==0x416,'the stopover'); bird(0x416,0x418)
    s.leave(k=0); s.loaded(); p.run('down',24); outside(); s.bad.clear(); far(224,55,2); s.map==2 and upinto(3); need(s.map==0x95,'Penginea'); s.box('Item','retty Fl'); s.bad.clear(); n=len(TN.got); need(person(24,25,26,28),'the penguin'); s.story(); need(any('penguin' in x for x in s.got),'the third Starstone')
    thru(0); s.loot(); s.story(); thru(0); s.leave(k=9); s.loaded(); p.run('down',10); outside(); s.bad.clear(); far(225,44,1); s.map==2 and upinto(82); need(s.map==0x418,'the bird again'); bird(0x418,0x416); s.leave(k=0); s.loaded(); p.run('down',24); outside()
@leg
def airsrock():          # round the reef to Australia; the scientist on the rock
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); aboard2(210,178,[211*16+x for x in (0,6,12,-6)]); boat((126,175)); ashore((1998,2001,1995,2004),170); p.run('up',16); p.run('left',44); outside(); O=s.px[0]//4096*4096; walk(114,157); at_x(114*16); slide((114*16+O,157*16)); upinto(76); TN.got.discard('Starstone'); s.loot(); s.story(); need(have('Starstone'),'the fourth Starstone')
    s.bad.clear(); thru(0); outside(); O=s.px[0]//4096*4096; walk(118,164); slide((1898+O,2640)); p.run('right',50); slide((1998+O,2650))
    for _ in range(20): p.run('down',8)
    need(onsea(),'on the ship')
@leg
def sahara():          # the bones in the desert
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); boat((33,133)); ashore(range(32*16,35*16,2),130.5); walk(41,110); upinto(52); TN.got.discard('Starstone'); s.go((24,12)); s.loot(); s.story(); need(have('Starstone'),'the fifth Starstone')
    s.bad.clear(); s.leave(k=3); s.loaded(); p.run('down',20); outside(); aboard2(31,126,[31*16+x for x in (0,-2,2,4)])
@leg
def skulls():          # through the gap in the rocks to the graveyard at the end of the world: five stones, the hero, a child, two Elles
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); boat((142,245)); slide((2268+s.px[0]//4096*4096,3920)); at_x(2268); p.save('ice')
    for a in range(12):
        if a: p.load('ice'); at_x(2268+(0,2,-2,4,-4,6,-6,8,-8,10,-10,12)[a])
        for d,n in (('right',8),('up',16),('right',8),('up',16),('right',8),('left',32),('up',70)): p.run(d,n)
        if s.map!=2: break
    if s.map==2: need(s.px[1]<237*16,'through the ice'); outside(); upinto(75)
    arrive(); longscene(idle=300); need(s.map==0x205,'the graveyard'); s.go((3,30)); need(s.box('Item','Starstone'),'a Starstone')          # picked once: to pick it again would put it away
    for x,y in ((3,27),(9,37),(15,29),(21,37),(27,27)):
        s.bad.clear(); s.go((x,y+2)); p.run('up',10); p.run('',6); p.run('x',5); p.run('',70); s.story(lim=900)
    longscene(idle=1500); need(s.map==0x203,'the cellar in Storkolm')
@leg
def twoelles():          # chapter 4: Elle and Yomi; the arms of the hero
    s.bad.clear(); s.go((8,10)); need(person(7,5,10,9),'Elle'); longscene(idle=900); need(person(6,16,9,21),'Elle of the surface'); longscene(idle=900); s.go((8,25)); person(7,22,9,24); longscene(idle=900); need(have('Hero Armor'),'the arms of the hero'); thru(0); longscene(idle=300)
def doors(*K):          # through these exits one after another; who stands in the way is beaten
    for k in K: m=s.map; need(door_k(k),'exit %d of %x'%(k,m)); s.story()
def rooms(*Q):          # the same with the number of the room, to be sure of the way: (room, exit), ...
    for m,k in Q: need(s.map==m,'room %x'%m); doors(k)
def take(room,what):          # into the box and along every row of that room until the thing called so is under the hand (box() misses some places)
    s.tapb('select',220)
    for x in ('left','left','right','right','right'):
        if s.label().startswith(room): break
        s.tapb(x)
    s.tapb('a',220)
    for b in 'up up up up left left left left left left left'.split(): s.tapb(b,40)
    for r in range(6):
        for c in range(8):
            if what.lower() in s.label().lower():
                for b,n in (('a',90),('a',90),('b',90),('select',220)): s.tapb(b,n)
                return True
            s.tapb('right' if r%2==0 else 'left',40)
        s.tapb('down',40)
    s.tapb('b',90); s.tapb('select',220); return False
@leg
def letter():          # a bird with a letter from Meihou; back through the forest
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); doors(0,0,0,0); need(s.map==0x1f4,'outside in Storkolm'); longscene(idle=300)
    rooms((0x1f4,0),(0x19f,0),(0x19e,0),(0x19d,0),(0x19c,0),(0x195,2),(0x196,2),(0x19b,0),(0x19a,0),(0x199,0),(0x198,0),(0x197,0),(0x196,0),(0x195,0),(0x193,1),(0x190,3),(0x194,0))
@leg
def siberia():          # to the ship, out through the strait, Freedom, by airplane to Mosque, over the small grey bridge and the snow to the tower
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); soil(); s.bad.clear(); s.leave(k=0); s.loaded(); outside(); need(s.map==2,'out of the forest'); p.run('right',40); T0=TN.TREK; TN.TREK=1e9 if p.__class__ is Play else 60
    s.trek((38*16+8,90*16+8),wall=WALL,cell=8)          # there is no way there by land: he comes to the shore, and walking into the water is boarding
    for _ in range(20):
        if onsea() and s.px[1]>104*16: break
        p.run('down',20)
    need(onsea(),'on the ship'); boat((33,101))
    for d in ('down left','left','down','left','down','down left','left')*3:
        if boatway((204,107)): break
        p.run(d,8)
    boat((204,107)); land(0x3aa); s.story(lim=900); s.bad.clear(); s.leave(k=0); outside(); far(206,96); p.run('down',30)
    if s.map==0x34b: s.bad.clear(); s.leave(k=9); p.run('down',20); s.loaded(); outside(); far(206,96); p.run('down',30)
    takeoff(); fly(69,81); touchdown(); far(90,70); far(104,72); p.save('bridge')
    for x in (1596,1600,1604,1608,1592):
        p.load('bridge'); far(100,65); O=s.px[0]//4096*4096; slide((x+O,1050))
        for _ in range(14): p.run('up',6)
        if s.map==2 and s.px[1]<62*16: break
    need(s.map==2 and s.px[1]<62*16,'over the bridge'); far(138,62); at_x(138*16+8); hold('down',lambda:s.map!=2,130); TN.TREK=T0; arrive(); need(s.map==0x258,'the lab tower')
@leg
def labtower1():          # Meihou, Meilin, Perel; the camera, the crane, the laser, Fyda's levers
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); longscene(idle=300)
    for q,d in (((54,54),'right'),((55,53),'down'),((55,55),'up')):
        s.bad.clear(); s.go(q); p.run(d,8); p.run('',4); p.run('a',5); p.run('',50)
        if s.boxed(): s.story(); longscene(idle=300)
        if len([o for o in s.objects() if o['pc']>>16==0x93])<3: break
    doors(1); longscene(idle=300); doors(1); longscene(idle=300); doors(1); need(s.map==0x25b,'the hall with the crane'); R=set(s.reach())
    for q in [(x,y) for y in range(25,60,4) for x in range(33,64,5)]:
        if q not in R: continue
        s.go(q); a=s.px; p.run('',40)
        if s.px!=a or any(0x93bd00<=o['pc']<0x93c000 and o['t']!=(0,0) for o in s.objects()): break
    longscene(idle=600); need(s.pos[0]<30,'carried over'); s.chat(); s.story(); longscene(idle=250); doors(1); longscene(idle=300); s.chat(); s.story(); doors(1,1,1); need(s.map==0x25f,'the levers'); s.bad.clear(); s.go((44,39)); p.run('up',12); p.run('',4); p.run('a',5); p.run('',60); s.story(); longscene(idle=400); doors(1)
@leg
def labtower2():          # up to Royd's cannon; four levers at the same time; the jump down on the airship
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.loot(); s.story(); doors(1,1,1,1,1,1,1,1); need(s.map==0x26a,"Royd's cannon"); s.bad.clear(); s.go((56,22)); p.run('up',30); p.run('',30); longscene(idle=500); doors(1); doors(1); need(s.map==0x26c,'the last floor')
    for k in (1,2,4):
        doors(k); s.story(); s.chat(); s.story(); s.loot(); s.story(); need(s.map!=0x26c or k,'a friend')
        if s.map!=0x26c: doors(0)
    doors(3); need(s.map==0x26f,'the empty room'); s.bad.clear(); s.go((8,22)); p.run('up',12); p.run('',4); p.run('a',5); p.run('',60); s.story(); longscene(idle=500); doors(0)
    for a in range(6):
        s.bad.clear(); s.go((56,10)); p.run('down',14); p.run('down b',30); p.run('down',30); p.run('',80)
        if s.map==0x28b: break
        s.fight(lim=900)
    need(s.map==0x28b,'on the airship'); s.loaded(); longscene(idle=300)
def across(m0,k0,m1,k1,ok,n=16):          # out by k0, on by k1 until he is where ok() says: on arriving he sometimes stumbles back through the door he came by
    for _ in range(n):
        if ok(): return
        need(s.map in(m0,m1),'room %x or %x'%(m0,m1))
        if s.map==m0: s.aside(); p.run('',13*_); s.bad.clear(); s.leave(k=k0); s.loaded(); p.run('',10)
        else: s.fight(lim=900); s.story(); s.map==m1 and doors(k1)
    need(ok(),'through %x'%m1)
def bombs():          # a time bomb at every computer of this room; item in hand: $0648, chosen twice it goes back into the box
    for a in range(6):
        T=[t for t in sorted({o['t'] for o in s.objects() if o['pc']>>8==0x93db and o['f']&0x8000}) if not any(o['pc']==0x93db33 and abs(o['t'][0]-t[0])<=2 for o in s.objects())]
        if not T: return
        if a: s.fight(lim=1200); s.story()
        for t in T:
            s.bad.clear(); C=[q for q in s.reach() if abs(q[0]-t[0])<=1 and t[1]<q[1]<=t[1]+3]
            if s.w(0x648)!=0x48: s.box('Item','Time')
            if C and s.w(0x648)==0x48: s.go(min(C,key=lambda q:(q[1],abs(q[0]-t[0])))); p.run('up',14); p.run('',6); p.run('x',5); p.run('',50); s.story(); p.run('',60)
    need(False,'the bombs')
def stern():          # from the right side of the rear deck to the upper deck: a step that takes a jump
    s.bad.clear(); s.go((46,3)); p.run('up b',30); p.run('up',30); p.run('',40); s.loaded(); need(s.map==0x28b,'the upper deck')
@leg
def airship():          # seven computers
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); doors(14); s.chat(); s.story(); longscene(idle=300); need(have('Time Bomb'),'the bombs'); bombs()
    doors(1); across(0x28b,10,0x290,0,lambda:s.map==0x28b and s.pos[0]>=30); doors(2,3,1); need(s.map==0x294,'the lower machine room'); bombs(); s.story(); doors(0,0,0); need(s.map==0x28e,'the upper machine room'); bombs(); doors(0,2,1,1); need(s.map==0x28d,'the bow'); bombs(); doors(1,5,6,3,3); need(s.map==0x28c,'the rear deck'); stern()
    doors(8); across(0x28b,8,0x291,1,lambda:s.map==0x28b and s.pos[0]>=49); doors(16); need(s.map==0x293,'the right wing'); s.chat(); s.story(); bombs(); doors(0); across(0x28b,12,0x291,0,lambda:s.map==0x28b and s.pos[0]<49); doors(3,4); need(s.map==0x295,'inside again')
@leg
def berugasend():          # the bombs go off; Beruga and his propeller; the gull to Airs Rock
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); doors(4); longscene(idle=400); doors(1); longscene(idle=700); need(s.map==0x28c,'the stern'); g=[o for o in s.objects() if o['pc']==0x93d241]; need(g and s.talk(g[0]['a']),'the gull'); s.story(); longscene(idle=900); need(s.map==0x209,'Airs Rock'); s.chat(); s.story()
@leg
def homeward():          # by sea to South America, to the hole he once came out of; the hero's arms; Columbus
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); s.bad.clear(); thru(0); outside(); O=s.px[0]//4096*4096; walk(118,164); slide((1898+O,2640)); p.run('right',50); slide((1998+O,2650))
    for _ in range(20): p.run('down',8)
    need(onsea(),'on the ship'); boat((222,159)); land(0x3ab); s.story(lim=900); s.bad.clear(); s.go((28,3)); p.run('up',60); s.loaded(); outside(); p.run('left',60)          # at once: beside the port the town draws him in
    O=s.px[0]//4096*4096; slide(*[(x+O,y) for x,y in ((3496,2496),(3512,2496),(3520,2486),(3506,2480),(3504,2434),(3520,2432),(3520,2378),(3536,2358),(3536,2272),(3376,2272),(3376,2314),(3364,2320),(3346,2320),(3344,2304),(3336,2300))]); s.map==2 and far(208,143)          # up along the river and across it at the top
    need(s.map==2,'the way to the hole'); upinto(74); need(s.map==0x128,'the hole')
    TN.ANSWER=dict(TN.ANSWER,**{'Are you going':'down'}); s.story(); s.chat(); s.story(); longscene(idle=400); need(take('Weapon','ero'),'the Hero Pike'); need(s.box('Armor','Hero'),'the Hero Armor'); p.save('hole')
    for q in ((49,8),(47,8),(52,8)):
        p.load('hole'); s.bad.clear(); s.go(q); p.run('down',30); p.run('down b',30); p.run('down',40); p.run('',120)
        if s.map!=0x128: break
    need(s.map!=0x128,'down the hole'); s.loaded(); s.story(); longscene(idle=500); need(s.map==0x127,'the Underworld')
@leg
def gaiastone():          # home; what the Elder has to show
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); p.save('under')
    for k in (0,3,2,1):          # beside the hole he is easily drawn back in
        p.load('under'); s.bad.clear(); s.leave(k=k); s.loaded(); p.run('',60)
        if s.map==3: world(0)
        if s.map==0xa: break
    need(s.map==0xa,'Crysta'); s.story(); doors(2); s.chat(); s.story(); doors(1,2); s.chat(); s.story(); longscene(idle=400); doors(0,0,0); longscene(idle=500); need(s.map==0x282,'the Gaia Stone')
def gaiahp(): return s.w(0x1102a+0x1040)
@leg
def darkgaia():          # the endless path; the first Dark Gaia: from the side points of the star every blow that meets his orb sends it back; 540 in all, about 20 each
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); m=s.map
    for _ in range(200):
        if s.map!=m: break
        p.run('up',40); p.run('a',4); p.run('',20)
    need(s.map==0x280,'Dark Gaia'); t=p.f
    while gaiahp()==0 and p.f-t<3000: p.run('',12)
    t=k0=p.f; n=0; last=gaiahp(); P=((88,925),(168,925))
    while s.map==0x280 and p.f-t<150000:
        x,y=P[n%2]; dx,dy=x-s.px[0],y-s.px[1]
        if abs(dx)>6 or abs(dy)>6: p.run(('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up'),3)
        else: p.run('up',2); p.run('a',3); p.run('',7)
        h=gaiahp()
        if h!=last: last=h; k0=p.f
        if last==0 or last>3000: break
        if p.f-k0>3000: n+=1; k0=p.f
    need(last==0 or s.map!=0x280,'the first Dark Gaia, %d left'%last); t=p.f
    while s.map==0x280 and p.f-t<6000: p.run('',30); s.boxed() and s.story()
    need(s.map==0x281,'the second one')
@leg
def darkgaia2():          # 972. He keeps 60 dots above the hero: lure him down from the bottom edge, run up to him, quick blows. Below level 32 each takes 1 to 5
    TN.CLAWS=TN.swim=TN.rocspear=True; guarded(); t=p.f; O=lambda:next((o for o in s.objects() if o['a']==0x1040),None)
    while gaiahp()==0 and p.f-t<4000: p.run('',12)
    t=p.f; last=lg=gaiahp()
    while s.map==0x281 and p.f-t<400000:
        o=O(); h=gaiahp()
        if h==0 or h>3000 or o is None: break
        if lg-h>=100: s.log('Dark Gaia',h,p.f-t); lg=h
        d=min(max(o['x']-8,64),176)-s.px[0]
        if o['y']<118 or abs(d)>40: p.run('down' if s.px[1]<192 else ('right' if d>0 else 'left') if abs(d)>6 else '',3); continue
        p.run('up',4); p.run('',2)
        for _ in range(14):
            o=O()
            if o is None or s.px[1]-o['y']<=28: break
            d=o['x']-8-s.px[0]; p.run('up'+(' right' if d>5 else ' left' if d<-5 else ''),3)
        p.run('a',3); p.run('',6)
    need(gaiahp()==0 or s.map!=0x281,'Dark Gaia'); t=p.f; guarded(False)
    while s.map==0x281 and p.f-t<12000: p.run('a',4); p.run('',26)
    need(s.map==0xa,'Crysta once more')
@leg
def theend():          # Yomi, Light Gaia, the last day, the dream, the staff, a knock at the door
    guarded(False); t=p.f
    while s.map!=0x14 and p.f-t<40000: p.run('a',4); p.run('',26)
    need(s.map==0x14,"Elle's room"); p.run('',300); s.story(); s.chat(); s.story(); doors(0,0); s.chat(); s.story(); doors(2,1,1,0); need(s.map==0xf,'his room'); s.bad.clear(); s.go((18,6)); p.run('',150); need(s.busy(),'to bed'); t=p.f
    while s.map!=0x26 and p.f-t<15000: p.run('a',4); p.run('',26)
    need(s.map==0x26,'the dream'); t=p.f
    while s.map!=0x1f7 and p.f-t<40000: p.run('',60)
    need(s.map==0x1f7,'the knock'); p.run('',6000)
if __name__=='__main__':
    TRIES=int(os.environ.get('TRIES',3)); kind=sys.argv[1]; first=sys.argv[2] if len(sys.argv)>2 else None; last=sys.argv[3] if len(sys.argv)>3 else None
    p=Emu('tn','t_full_emu') if kind=='emu' else Play('tn','t_full_port',god=True); s=TN(p); s.echo=True; Eyes(p,lambda:s.map) if kind=='port' else None; names=[f.__name__ for f in LEGS]; i0=names.index(first) if first else 0
    if i0: p.load('leg_'+names[i0-1])
    for f in LEGS[i0:]:
        t=p.f; e=None; got0=set(TN.got); s.pushed.clear(); push0=set()          # what he had when the stage began; blocks and pods are back in their places when a room is entered again
        for k in range(TRIES):
            try: f(); e=None; break
            except (Fail,IndexError,TypeError,ValueError,KeyError) as x:          # (the others: he is not where the stage thinks he is)
                if not isinstance(x,Fail): import traceback; traceback.print_exc()
                e=x; print('attempt',k+1,'of',f.__name__,repr(x),hex(s.map),s.pos,flush=True)
                if f is LEGS[0] or k==TRIES-1: break
                p.load('leg_'+names[names.index(f.__name__)-1]); s.bad={}; s.WEB.clear(); WALL.clear(); TN.got=set(got0); s.pushed.clear(); s.pushed|=push0; p.run('',37*(k+1))
            except Dead as x: e=x; break
        if e: print('FAILED',f.__name__,repr(e)); p.save('failed'); break
        p.save('leg_'+f.__name__); print('leg',f.__name__,'ok',p.f-t,'frames f%d'%p.f,hex(s.map),s.pos,'hp',s.hp,flush=True)
        if f.__name__==last: break
    p.quit()
