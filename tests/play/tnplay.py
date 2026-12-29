# Terranigma from New Game on, played by script (emulator or port). usage: tnplay.py emu|port [first leg] [last leg]
import sys
from tn import *
LEGS=[]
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
@leg
def tower1():          # Eurasia
    need(s.sail([(528,560),(536,600),(536,690),(440,707),(387,790),(300,800),(216,812)]),'the way southwest')
    for _ in range(4):
        if s.map!=3: break
        p.run('up',60); p.run('',150)
    s.story(); need(s.map==0x100,'the first tower'); tower(range(0x100,0x107),0x105,(3,0x100)); s.fight(); s.go((32,21)); s.story(); p.run('up',12); p.run('a',5); p.run('',50); s.story(); p.run('',240); s.story(); s.fight(); s.story(); p.run('',240); s.story()
    s.go((32,20)); p.run('up',60); p.run('',150)
    for _ in range(12):
        if s.map==3: break
        s.story(lim=6000); p.run('',100)
    need(s.map==3,'Eurasia')
if __name__=='__main__':
    kind=sys.argv[1]; first=sys.argv[2] if len(sys.argv)>2 else None; last=sys.argv[3] if len(sys.argv)>3 else None
    p=(Emu if kind=='emu' else Play)('tn','t_full_'+kind); s=TN(p); s.echo=True; names=[f.__name__ for f in LEGS]; i0=names.index(first) if first else 0
    if i0: p.load('leg_'+names[i0-1])
    for f in LEGS[i0:]:
        t=p.f; e=None
        for k in range(3):
            try: f(); e=None; break
            except Fail as x:
                e=x; print('attempt',k+1,'of',f.__name__,repr(x),hex(s.map),s.pos,flush=True)
                if f is LEGS[0] or k==2: break
                p.load('leg_'+names[names.index(f.__name__)-1]); s.bad={}; p.run('',37*(k+1))
            except Dead as x: e=x; break
        if e: print('FAILED',f.__name__,repr(e)); p.save('failed'); break
        p.save('leg_'+f.__name__); print('leg',f.__name__,'ok',p.f-t,'frames f%d'%p.f,hex(s.map),s.pos,'hp',s.hp,flush=True)
        if f.__name__==last: break
    p.quit()
