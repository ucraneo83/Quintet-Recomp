# Soul Blazer from New Game to THE END. usage: sbplay.py emu|port [first leg]
# every leg ends with a checkpoint; a leg that fails stops the run with its name
import sys,time,signal,traceback; import sb as _m; from sb import *
W=sys.argv[1]; NAME=os.environ.get('RUN','full_'+W); first=sys.argv[2] if len(sys.argv)>2 else None
p=(Emu if W=='emu' else Play)('sb',NAME,god=True,fresh=first is None) if W=='port' else Emu('sb',NAME); s=SB(p); T0=time.time(); PICS=s.p.d+'/pics'; os.makedirs(PICS,exist_ok=True)
if W=='port': SB.ok='a'                  # the port's own setting when nothing is stored: A confirms in menus
C1=[0,1,2,3,4,5,6]; C2=[0x14,0x15,0x16,0x17,0x18]; D2=list(range(0x19,0x23)); C3=[0x28,0x29,0x2a,0x2b,0x2c,0x2e,0x2f,0x30,0x31,0x32,0x34]; C4=[0x3c,0x3d,0x3e,0x3f,0x41,0x42,0x44,0x45,0x46,0x47]
C5=[0x50,0x51,0x52,0x53,0x54,0x56,0x57,0x58,0x59]; C6=[0x64,0x65,0x66,0x67,0x68,0x6a,0x6b,0x6c,0x6d,0x6e,0x6f,0x70,0x71]; C7=[0x78,0x79,0x7a,0x7b,0x7c]
LEGS=[]
def leg(f): LEGS.append(f); return f
def need(c,t): 
    if not c: raise AssertionError(t)
def got(i): need(i in s.items(),f'item {i} is missing')
def scene(n=40):
    for i in range(n):
        if s.boxed(): s.text()
        p.run('',40)
        if i>6 and s.lit and not s.boxed(): return
def folk(k,near=None):
    P=s.people()
    if k not in P: print("   nobody",hex(k)); return "nobody"
    r=s.ask(P[k]); print("   folk",hex(k),P[k],r,flush=True); return r
def chest():
    """open what stands before the hero"""
    for _ in range(4):
        p.run("up",5); p.run("",10); p.tap("b",5,60)
        if s.boxed(): s.text(); s.arm(); return True
        p.run("",40)
def wheel():
    for _ in range(4):
        s.go((38,23)); p.run("up",6); p.run("",10); p.tap("b",5,60)
        if s.boxed(): s.text(); p.run("",60); return
        p.run("",60)
def region(act,maps,towns,n=3,wear=(),ok=lambda:False):
    same=0
    for i in range(n):
        a=(len(s.left(act)),tuple(s.items())); s.arm(); [s.equip(w) for w in wear]; print(s.explore(maps),flush=True)
        if ok(): break
        print(s.tour(towns),flush=True); s.arm(); b=(len(s.left(act)),tuple(s.items())); print(f'== region {act} round {i}: left {b[0]}, new',[x for x in b[1] if x not in a[1]],'level %x'%s.level,flush=True)
        same=same+1 if a==b else 0
        if ok() or same>1: break
@leg
def start():
    s.new()
    for i in range(140):
        p.tap('b',5,35)
        if p.f>7900: break
    s.settle(); s.text(); s.leave(0); p.run('',60); s.go((4,5)); p.run('up',6); p.run('',8); p.tap('b',5,60); s.text(); got(1); print(s.equip(1)); print(s.free(LAIR[0])); s.p.run('',200)
    print(s.ask((12,5))); got(17); s.leave(0); need(s.mid==0,'not in the shrine')
@leg
def castle1(): need(s.travel(5)=='ok','no way'); s.sweep(); s.loot(); got(28); need(s.freed(LAIR[14]),'water mill man')
@leg
def castle2():
    s.travel(1); folk(0xe0); folk(0xee); wheel(); s.travel(6); s.sweep(); s.travel(5); s.sweep(); s.equip(28); s.travel(3); s.loot(); got(9); s.arm(); s.travel(1); s.equip(28)
    for _ in range(3):
        folk(0x10a); p.run('',120); s.settle()
        if s.mid==0xe: break
    need(s.mid==0xe,'dream'); print(s.dream(1)); s.travel(6); s.sweep(); s.loot(); got(29); need(not [l for l in LAIR if l.map in(5,6) and not s.freed(l)],'castle not cleared')
@leg
def painting():
    s.travel(1); s.equip(29); s.reachto((55,4)); need(s.go((48,4))=='ok','painting'); p.run('up',6); p.run('',10); p.tap('b',5,60); s.text(); s.settle(); need(s.mid==7,'not in the painting'); s.sweep(); s.travel(8); s.sweep(); s.travel(9); s.sweep()
    s.travel(0xb); s.sweep()
    for _ in range(4):
        if s.mid==0xc: break
        s.leave(1); s.settle()
        if s.mid==0xb and not s.freed(LAIR[52]): s.sweep()
    need(s.mid==0xc,'no boss room')
@leg
def boss1():
    t=p.f; d='up'; s.go((7,9)) if s.pos[1]>9 else 0
    while p.b(0x965) and p.f-t<20000 and s.mid==12:
        s.heal(); a=s.px; p.run(d+'+l',8)
        if s.px[1]<=56 or s.px==a and d=='up': d='down'
        elif s.px[1]>=136 or s.px==a and d=='down': d='up'
    p.run('',300); print('boss 1 in',p.f-t); print(s.free(LAIR[9])); s.settle(); s.text(); need(s.freed(LAIR[9]),'chief')
    s.travel(0xb); s.sweep(); s.travel(0); need(s.mid==0,'way back')
@leg
def valley():
    s.travel(1); s.arm(); folk(0x134)
    for _ in range(4):
        r=s.go((47,54)); 
        if r=='ok': break
        p.run('',60)
    p.run('left',60); p.run('',10); s.text(); s.go((46,54)); p.run('',40); s.text(); got(27); s.equip(27); s.ask((45,17)); s.settle(); folk(0x196); s.go((45,20)); p.run('',200); s.travel(2); s.travel(1)
    s.travel(4); s.text(); print([s.ask(t) for t in list(s.people().values())]); got(58); s.travel(0); need(s.record(),'record'); need(s.goregion(0x14),'flight')
@leg
def wood1():
    s.travel(0x15); s.tour([0x15]); print(s.explore(D2)); s.explore(C2+D2,sweep=False,stop=lambda:s.mid==0x15); got(37); s.equip(37); s.travel(0x18); print([s.ask(t) for t in list(s.people().values())]); got(2); print(s.arm()); s.travel(0x15); s.travel(0x19); print(s.explore(D2)); need(s.freed(LAIR[88]) and s.freed(LAIR[91]) and s.freed(LAIR[97]),'fire shrine')
@leg
def wood2():
    s.explore(C2+D2,sweep=False,stop=lambda:s.mid==0x15); s.equip(28); need(s.goto(C2,0x15,(9,44),False)=='ok','island')
    for q in ((9,44),(9,43)):
        s.go(q); p.run('left',6); p.run('',12); p.tap('b',5,40); s.text(); s.settle()
        if s.mid==0x24: break
    need(s.mid==0x24,'stump'); print(s.dream(0x15)); s.settle(); s.goto(C2,0x15,(16,6),False); s.loot(); got(10); s.arm(); s.equip(28)
    s.goto(C2,0x15,(25,29)); s.go((25,31)); p.run('down',30); p.tap('b',5,50); s.text(); p.run('',60); p.run('down',60); s.align(); s.go((23,37)); p.run('down',20); p.tap('b',5,50); s.text(); p.run('',30); p.run('down',80); s.align(); folk(0x674); s.settle(); need(s.mid==0x23,'bird')
    l=LAIR[116]; s.go((l.x,l.y)); p.run('',150); s.text(); s.ask((25,25)); s.settle()
    if s.mid==0x23: s.ask((25,27)); s.settle()
    s.goto(C2,0x16,(25,26)); s.text(); p.run('',60); s.text(); got(30)
@leg
def wood3():
    s.explore(C2,sweep=False,stop=lambda:s.mid==0x15); s.travel(0x19); s.arm(); s.equip(30); need(s.goto(D2,0x19,(15,29))=='ok','raft'); s.go((15,28)); s.go((15,27)); s.ride([(15,27),(15,26),(16,26)]); s.settle(); s.arm(); s.equip(30); s.sweep(); seen=set()
    for n in range(9):
        F=s.rafts(); new=[k for k in F if k not in seen]
        if not new or 5 in s.odoors(D2): break
        k=new[0]; seen.add(k); a=s.pos; r=s.ride(F[k]); print('ride',k,r,a,'->',s.pos,flush=True); s.sweep()
    need(5 in s.odoors(D2),'no way to the Light Shrine'); s.leave(5); print(s.explore([0x14,0x20,0x21,0x22],stop=lambda:s.mid==0x22)); need(s.mid==0x22,'statues'); print(s.lairboss(LAIR[80])); need(s.freed(LAIR[80]),'guardian')
@leg
def wood4():
    s.travel(0x15); print(s.tour(C2[1:])); got(59); print(44 in s.items()); need(s.record(),'record'); need(s.goregion(0x28),'flight')
@leg
def sea1():
    s.travel(0x29); s.tour([0x29]); region(2,C3[:-3]+[0x31,0x34],[0x29,0x2b,0x2c],n=8,ok=lambda:3 in s.items() and 11 in s.items() and s.freed(LAIR[192])); got(11); got(3); s.explore(C3,sweep=False,stop=lambda:s.mid==0x29); s._stay=True; print(s.reachto((42,57),near=False),s.pos); chest(); s._stay=False; got(33)
@leg
def sea2():
    s.explore(C3,sweep=False,stop=lambda:s.mid==0x29); s._stay=True; s.goto([0x28,0x29,0x2b,0x2c],0x29,(4,51),False); s.go((3,49)); p.run('down',8); p.run('',6); p.tap('b',5,60); s.text(); p.run('',900); s.settle(); s.loot(); got(32); s.go((3,23)); s.face((3,24)); p.tap('b',5,60); s.text(); p.run('',900); s._stay=False; s.settle()
    s.go((10,36)); print('   doorkeeper',s.ask((10,39))); p.run('',200)          # he stands in a house door until spoken to
    for _ in range(4):
        s.explore([0x28,0x29,0x2b,0x2c],sweep=False,stop=lambda:s.mid==0x2c and s.path((16,10),near=True) is not None)
        if s.mid==0x2c and s.path((16,10),near=True) is not None: break
        print(s.tour([0x29,0x2b,0x2c]))
        if 36 in s.items(): break
    if 36 not in s.items(): print([s.ask(t) for t in list(s.people().values()) if t[0]>12]); got(36)
    s.equip(28); s.goto(C3,0x2c,(2,8)); folk(0xc16); s.settle(); need(s.mid==0x2d,'dolphin dream'); s.equip(32); s.ask((3,44)); p.run('',200); s.settle(); l=LAIR[121]; s.go((l.x,l.y)); p.run('',150); s.text(); s.settle(); need(s.freed(l),'dream tile')
@leg
def sea3():
    s.equip(33); print(s.explore(C3)); s.arm(); s.equip(36); need(s.goto(C3,0x31,(10,8))=='ok','rain island'); L=LAIR[185]; s.hit=lambda rng=0:False
    for rnd in range(12):
        if not s.lob(L): break
        s._go1((11,8),lim=60); p.run('',60)
        for t in ((16,8),(20,8),(24,8),(27,9),(29,9),(29,7),(28,10),(32,11),(32,13)):
            s._go1(t,lim=40); p.run('',50)
            if not s.lob(L): break
    del s.hit; print(s.free(L)); need(s.freed(L),'fourth statue')
@leg
def sea4():
    s.explore(C3,sweep=False,stop=lambda:s.mid==0x29); print(s.tour([0x29,0x2b,0x2c])); s.arm(); print(s.explore(C3,stop=lambda:s.mid==0x32)); need(s.mid==0x32,'ship'); s.arm(); s.equip(53); l=LAIR[182]
    for t in ((11,24),(11,21),(7,18),(7,13),(7,11)): print(t,s._go1(t,lim=300),s.pos)
    s.hit=lambda rng=0:False; F0=s._foes0; s._foes0=lambda:[o for o in F0() if not o['g']&0x140 and o['hp']<99]; p.run('',300)
    for i in range(40):
        s._imm.clear(); s._fight0(lambda:s.lob(l) is None,lim=250)
        if s.lob(l) is None: break
    del s.hit; del s._foes0; p.run('',200); print(s.free(l)); need(s.freed(l),'queen'); s.travel(0x28); s.travel(0x29); s.arm(); print(s.tour([0x29,0x2b,0x2c])); got(60); s.explore([0x28,0x29,0x2b,0x2c],sweep=False,stop=lambda:s.mid==0x28); need(s.record(),'record'); need(s.goregion(0x3c),'flight')
@leg
def mount1():
    s.explore([0x3c,0x3d,0x3e,0x3f,0x45],stop=lambda:s.freed(LAIR[233])); need(s.freed(LAIR[233]),'boy'); s.explore([0x3d,0x3e,0x3f,0x45],sweep=False,stop=lambda:s.mid==0x3d and 0xff8 in s.people()); s.tour([0x3d]); got(34); s.equip(34)
@leg
def mount2(): region(3,C4,[0x3d],n=3,wear=(34,),ok=lambda:61 in s.items()); got(61); need(s.freed(LAIR[259]),'Poseidon'); s.goregion(0x3c); need(s.record(),'record'); need(s.goregion(0x50),'flight')
@leg
def lab1():
    s.travel(0x51); folk(0x14f2); s.tour([0x51]); region(4,C5,[0x51,0x53,0x54],n=3,ok=lambda:not [l for l in LAIR if l.map in(0x56,0x57) and not s.freed(l)]); got(5); need(not [l for l in LAIR if l.map in(0x56,0x57) and not s.freed(l)],'basement')
@leg
def lab2():
    for m,k in ((0x5b,0x1482),(0x5c,0x1490)):
        s.explore([0x50,0x51,0x52,0x53,0x54,0x5b],sweep=False,stop=lambda:s.mid==0x52 and k in s.people()); s.arm(); folk(k); p.run('',200); s.settle(); s.text(); need(s.mid==m,'model town'); s.equip(53)
        for _ in range(4):
            s.sweep()
            for l in [l for l in LAIR if l.map==m and not s.freed(l) and s.lob(l)]:       # a house that is a monster
                for q,d in (((l.x,l.y+1),'up'),((l.x-1,l.y),'right'),((l.x+1,l.y),'left')):
                    if s.go(q)!='ok': continue
                    for i in range(25):
                        p.run(d,2); p.run('b',4); p.run('',9); s.heal()
                        if not s.lob(l) or s.mid!=m: break
                    if s.mid!=m: s.back(m)
                    if not s.lob(l): break
                s.free(l)
            if not [l for l in LAIR if l.map==m and not s.freed(l)]: break
        need(not [l for l in LAIR if l.map==m and not s.freed(l)],'model town not cleared'); s.leave(0)
@leg
def lab3(): region(4,C5,[0x51,0x52,0x53,0x54],n=3,ok=lambda:62 in s.items()); got(62); need(s.freed(LAIR[303]),'Marie'); s.goregion(0x50); need(s.record(),'record'); need(s.goregion(0x64),'flight')
@leg
def magridd1():
    region(5,[0x64,0x65,0x66,0x67,0x68],[0x65],n=1); got(6); need(s.freed(LAIR[370]),'singer'); s.equip(53); s.goto([0x64,0x65,0x66,0x67,0x68],0x66,(38,6),False); F0=s._foes0; s._foes0=lambda:[o for o in F0() if o['pc']>>16!=0x1f or o['g']&0x400==0 and o['hp']<90]; print(s.comb(38,45,4,8)); del s._foes0; got(26)
    s.arm(); s.travel(0x65); s.equip(26); s._stay=True; print(folk(0x16dc)); s.reachto((9,42)); R=[q for q in s.reach() if 2<q[0]<14 and 38<q[1]<49]
    for q in sorted(R,key=lambda q:(-q[1],q[0])):
        if 40 in s.items(): break
        if s.go(q)!='ok': continue
        p.run('up',3); p.run('',6); p.tap('b',4,20)
        if s.boxed(): s.text()
    s._stay=False; got(40); s.arm(); s.equip(40); folk(0x1706); region(5,C6,[0x65],n=2,ok=lambda:41 in s.items()); got(41)
@leg
def magridd2():          # (the ship takes some twelve seconds to leave)
    s.explore(C6,sweep=False,stop=lambda:s.mid==0x65); s.arm(); s.equip(41); folk(0x175a); print(s.explore([0x64,0x65,0x6d,0x6e,0x6f,0x70])); s.goto([0x64,0x65,0x6d,0x6e,0x6f,0x70],0x70,(3,4)); s.leave(0); scene(); need(s.mid==0x71,'airship')
    for k in (0x17d8,0x17f4,0x17e6):
        P=s.people()
        if k in P and 35 not in s.items():
            s.ask(P[k])
            for i in range(60):
                if s.boxed(): s.text()
                p.run('',50)
                if 35 in s.items() and not s.boxed(): break
    got(35); scene(); s.settle(); s.arm(); s.equip(35); need(s.go((23,15))=='ok','wheel'); p.run('up',6); p.run('',8); p.tap('b',5,60); s.text(); [p.run('',30) for _ in range(60) if s.mid==0x71]; scene(); s.settle(); need(s.mid==0x72,'flight'); s.equip(53); print(s.flyer(0x940,center=(23,18),lim=40000)); p.run('',300); print(s.free(LAIR[405])); scene(); s.settle(); need(s.freed(LAIR[405]),'king')
    s.equip(35); s.go((23,15)); p.run('up',6); p.run('',8); p.tap('b',5,60); s.text(); p.run('',600); s.settle()
    for _ in range(60):
        if s.mid==0x71: break
        p.run('',30)
    scene(); s.settle()
    for _ in range(8):          # Lisa stands on the gangway until spoken to
        if s.go((38,20))=='ok': break
        for k in list(s.people())[:3]: folk(k)
        scene(12); p.run('',200)
    need(s.travel(0x65)=='ok','back to the town'); s.arm(); print(s.tour([0x65])); got(63)
@leg
def redhot1():
    need(s.goregion(0x28),'flight'); s.arm(); s.equip(53); s.goto(C3,0x30,(18,47)); print(s.free(LAIR[142])); s.explore(C3,sweep=False,stop=lambda:s.mid==0x29); print(s.tour([0x29,0x2b,0x2c])); got(52)
@leg
def redhot2():
    s.explore([0x28,0x29,0x2b,0x2c],sweep=False,stop=lambda:s.mid==0x28); need(s.goregion(0x14),'flight'); s.arm(); s.equip(53); s.goto(C2+D2,0x21,(3,4)); s.sweep(); need(s.freed(LAIR[55]),'bird'); s.goregion(0x14); s.travel(0x15)
    # The shy bird flies between two perches. It looks up only now and then, and stays when he is above it by 17 pixels or more:
    # come from the north, stand still 24 pixels off, take the last step and speak at once.
    P=lambda:s.people().get(0x620)
    def rest():
        for _ in range(150):
            a=P(); p.run('',20)
            if a and a==P():
                p.run('',40)
                if a==P(): return a
    for t in range(24):
        if 50 in s.items(): break
        b=rest()
        if not b: continue
        bl={(b[0]+i,b[1]+j) for i in range(-6,7) for j in range(-1,6)}; n=(b[0],b[1]-4)
        if n not in s.reach(): s.go((b[0],b[1]+1)); continue          # no way from the north here: send it to the other perch
        if s.go(n,block=bl)!='ok': continue
        y=16*(b[1]+1)
        for _ in range(60):
            if y-s.px[1]<=26 or P()!=b: break
            p.run('down',1)
        p.run('',30+7*(t%6))
        for _ in range(12):
            if y-s.px[1]<=16 or P()!=b: break
            p.run('down',1)
        p.run('b',4); p.run('',30)
        if s.boxed(): s.text(); p.run('',90); s.text(); p.run('',60)
        print('   bird',b,'try',t,'got',50 in s.items(),flush=True)
    got(50); need(s.goregion(0x78),'flight')
@leg
def evil():
    need(s.record(),'record'); s.go((7,7)); s.go((7,8)); p.run('down',30); s.settle(); s.arm(); s.equip(53); print(s.explore(C7[1:4])); got(8); got(16); s.explore(C7,sweep=False,stop=lambda:s.mid==0x79 and s.path((28,32)) is not None); s.loot(); got(51)
    s.explore(C7,sweep=False,stop=lambda:s.mid==0x78); need(s.goregion(0x3c),'flight'); s.travel(0x3d); s.tour([0x3d]); got(24); need(s.goregion(0x78),'flight back'); s.record()
@leg
def deathtoll():
    s.arm(); s.equip(24); s.equip(53); s.go((9,6)); s.leave(2); s.leave(1); need(s.mid==0x7c,'gate'); s.go((7,12)); scene(); s.go((7,8))
    for i in range(80):
        if s.boxed(): s.text()
        p.run('',30)
        if len(s._foes0())>1: break
    print(s.phoenix(lambda:next((o for o in s._foes0() if o['a']==0x840),None))); p.run('',60); need(s.mid==0x7d,'second form'); print(s.deathtoll())
@leg
def ending():
    n=0
    for i in range(900):
        if s.boxed(): p.tap('b',5,50)
        p.run('',100)
        if i%5==0: s.pic(f'end_{i:03d}')
        if s.mid==0x13 and s.pos[0]>100: n+=1
        if n>12: break
    need(n>12,'THE END did not come'); s.pic('the_end')
def pic(n):
    from PIL import Image
    Image.fromarray(np.ascontiguousarray(p.pic())).save(f'{PICS}/{n}.png')
s.pic=pic
# a picture every ten seconds of play, for looking through afterwards
_w=p.watch; last=[0,0]
def watch(q):
    _w(q)
    if p.f-last[0]>=600 and not last[1]:
        last[0]=p.f; last[1]=1
        try: pic(f'{p.f//600:05d}_{s.mid:02x}')
        finally: last[1]=0
p.watch=watch
if __name__=='__main__':
    names=[f.__name__ for f in LEGS]; i=names.index(first) if first else 0
    if first: p.load('leg_'+names[i-1])
    for f in LEGS[i:]:
        t=time.time(); f0=p.f; print(f'##### {f.__name__} at frame {p.f}',flush=True)
        try: f()
        except (AssertionError,Dead,Exception) as e:
            traceback.print_exc()
            try: p.save('fail_'+f.__name__); pic('fail_'+f.__name__)
            except Exception as x: print('state lost',x)
            print(f'##### FAILED {f.__name__}: {e!r} {s.info()} {hex(s.mid)}',flush=True); p.quit(); sys.exit(1)
        p.save('leg_'+f.__name__); print(f'##### ok {f.__name__}: {p.f-f0} frames in {time.time()-t:.0f} s, level {s.level:x}, map {s.mid:#x}',flush=True)
    print('##### THE END at frame',p.f,'after',round((time.time()-T0)/60),'minutes'); p.quit()
