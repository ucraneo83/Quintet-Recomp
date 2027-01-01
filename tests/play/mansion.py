"""Illusion of Gaia, the end of the Red Jewels: the jeweller in Dao hands out all his rewards, leads to his mansion, and Solid Arm is beaten there.
usage: T=500 run.sh mansion.py [port|emu]          (starts at iogplay.py's state leg_ankor4; the count of 50 is set by hand, jewels.py fetches the jewels themselves)
Passed: herb, life, strength and defence go up, the mansion, its hall, the boss loses, the hero stands in the Tower of Babel. Pictures: run/mansion_<kind>/."""
import sys,shutil
KIND=sys.argv[1] if len(sys.argv)>1 else 'port'; sys.argv=['iogplay.py']
import iogplay as G0
from play import *
from iog import IOG,need
SRC=f'{H}/play/run/g_full_port/st/leg_ankor4'; p=(Emu if KIND=='emu' else Play)('iog','mansion_'+KIND,god=True); s=G0.s=IOG(p); G0.p=p; p.run('',60); os.makedirs(p.d+'/st',exist_ok=True)
for x in ('.sav','.json'): shutil.copy(SRC+x,p.d+'/st/x'+x)
p.load('x'); p.run('',20); s.settle(); s.story(); s.echo=True
need(s.leave(to=0xc3) is True,'Dao'); s.story(); was=(s.mhp,p.b(0xade),p.b(0xadc),s.items().count(6)); p.poke(0xab0,b'\x50'); s.talk((20,6)); s.story(); p.run('',60); s.settle()
now=(s.mhp,p.b(0xade),p.b(0xadc),s.items().count(6)); print('life, strength, defence, herbs',was,'->',now); need(all(b==a+1 for a,b in zip(was,now)),'rewards'); need(s.scene==0xe9,'the mansion'); p.png(p.d+'/1_mansion.png',scale=2)
def under():          # the low opening below the stairs: only two steps of run-up
    y=next(a['y'] for a in s.actors() if a['pc']==0x80d16f)
    for lead in (20,28,12,36,44):
        if s.go((40,47))!='ok': continue
        p.run('down',8); p.run('',20); p.run('up',3); p.run('',4)
        for _ in range(60):
            p.run('up',1)
            if abs(s.px[1]+16-y)<=lead: break
        p.run('a up',3); p.run('up',10); p.run('',150); s.settle()
        if s.pos[1]<43: return True
    return False
f0=p.f; goal=[(12,60),(10,52),(11,36),(12,16),(22,12),(22,36),(30,47),(40,47)]          # statues stand in the doorways: beat them, then a doorway further
while s.path((40,47)) is None and p.f-f0<60000:
    try: s.clear(lim=3000)
    except Exception as e: print('  fight',repr(e)[:50])
    for q in goal[::-1]:
        if s.path(q) is not None and s.pos!=q: s.go(q); break
    else: p.run('',60)
print('before the stairs',s.info(),flush=True); need(under(),'slide under the stairs'); need(s.leave(k=0) is True,'the hall'); s.story(); p.run('',60); s.settle(); need(s.scene==0xea,'the hall'); p.png(p.d+'/2_hall.png',scale=2)
for _ in range(60):          # he rises from his seat first
    L=[a['a'] for a in s.actors() if a['a']!=p.w(0x9aa) and a['pc']>>16==0x88 and 20<=a['hp']<=40]
    if L: break
    p.run('',20)
need(L,'Solid Arm'); B=L[0]; f0=p.f; old=None
while s.scene==0xea and p.f-f0<90000:
    if s.boxed(): s.text(); continue
    b=next((a for a in s.actors() if a['a']==B),None); s.heal()
    if b is None: p.run('',30); continue
    if b['hp']!=old: old=b['hp']; print('  boss',old,'after',p.f-f0,flush=True) if old%10==0 else None
    (x,y),me=b['t'],s.pos
    if abs(me[0]-x)<=1 and 0<me[1]-y<=2: p.run('up',2); p.run('a',4); p.run('',8)
    elif abs(me[1]-y)<=1 and 0<abs(me[0]-x)<=2: p.run('left' if x<me[0] else 'right',2); p.run('a',4); p.run('',8)
    else: s.go((x,y+1),lim=40) if s.path((x,y+1)) is not None else s.go((x,y),near=True,lim=40); p.run('',1)
need(s.scene!=0xea,'the boss is beaten'); s.story(); p.run('',600); s.story(); need(s.scene==0xe3,'the Tower of Babel'); p.png(p.d+'/3_tower.png',scale=2); print('all of it'); p.quit()
