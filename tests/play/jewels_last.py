"""Illusion of Gaia: the seven Red Jewels jewels.py does not reach by itself, each at its own place on our version: Seth on the wreck, three apples for Ann,
Lance in Luke's house, Snake Panic (51 hits in a minute, two jewels), the third wing of the pyramid as Will, the chest behind the rusty switch in the castle's well.
usage: T=900 run.sh jewels_last.py [seth ann luke snakes wing switch]          (needs the saved places of iogplay.py)"""
import sys,shutil,inspect
ONLY=sys.argv[1:]; sys.argv=['iogplay.py']
from play import *
import iogplay as G
from iog import IOG,WARP
SRC=f'{H}/play/run/g_full_port/st/'; OUT=f'{H}/play/run/jewels_port'; os.makedirs(OUT,exist_ok=True)
p=Play('iog','jewels_last',god=True); s=G.s=IOG(p); G.p=p; s.inner=s.inner|{0x95}; p.run('',60); os.makedirs(p.d+'/st',exist_ok=True)
cnt=lambda:(p.b(0xab0)>>4)*10+(p.b(0xab0)&15)+sum(v==1 for v in p.ram[0xab4:0xac4])+p.b(0xb56)
def take(n):
    for x in ('.sav','.json'): shutil.copy(SRC+n+x,p.d+'/st/x'+x)
    p.load('x'); p.run('',20); s.settle(); s.story(); s.looted=set(); s.used={}; s.bad.clear()
def seth():          # part of the recorded stage, up to waking in the wreck; then the deck
    t=inspect.getsource(G.goldship); t=t[t.index('def goldship'):t.index('    s.chat(); need(door(to=0x2b)')]; n=vars(G).copy(); exec(t,n); take('leg_castoth'); n['goldship'](); c=cnt()
    s.leave(to=0x2b); s.settle(); s.talk(next(a['a'] for a in s.actors() if a['pc']==0x85964f)); s.story(); return cnt()-c,s.flag(0xe0)
def town(): take('leg_glass'); s.leave(k=0); s.story(); s.leave(to=0x91); s.story(); s.settle()
def ann():
    town(); c=cnt()
    for n in range(5):
        for k in range(8):
            if 0x28 in s.items(): break
            s.go((21,58)); s.face((19,58)); p.tap(s.ok,4,40); s.text(); s.story(); p.run('',60)
        s.leave(k=3); s.settle(); s.story(); s.nook((6,22)); t=next(a['t'] for a in s.actors() if 0x87df00<=a['pc']<0x87e100); s.go(t,near=True); s.face(t); p.tap(s.ok,4,40)
        for q in range(14):
            if not s.boxed(): break
            if 'must' in s.words(): p.tap('down',5,20)          # "No, please don't"
            p.tap(s.ok,4,60)
        s.story()
        if cnt()>c: break
        s.nook((6,6)); s.leave(to=0x91); s.story(); s.settle()
    return cnt()-c,s.flag(0xe5)
def luke():
    town(); c=cnt(); s.go((61,69)); p.run('right',60); s.travel('Watermia'); s.story(); s.leave(to=0x79); s.story(); s.chat(rounds=2,until=lambda:cnt()>c); return cnt()-c,s.flag(0xe2)
def snakes():          # two blows are planned ahead: from a state kept at each choice every pot is tried
    score=lambda:int('%x'%p.w(0xaac)); POT=((4,9),(7,9),(10,9)); pot=lambda t:next((a for a in s.actors() if a['t']==t and 0x88b0e0<=a['pc']<0x88b180),None)
    def blow(t,lim=150):
        f=p.f; b=score()
        while p.f-f<lim:
            a=pot(t)
            if a is None or s.boxed(): break
            d=a['x']-s.px[0]
            if abs(d)>5: p.run('left' if d<0 else 'right',2); continue
            if a['pc']==0x88b11d: p.run('',1); continue          # the snake is down
            p.run('up',1); p.run(s.ok,2)
            for _ in range(14):
                p.run('',1)
                if score()>b: return p.f-f
        return 999
    take('leg_ankor4'); s.leave(k=0); s.story(); s.leave(k=2); s.story(); s.talk(next(a['a'] for a in s.actors() if a['pc']==0x88ae7b)); s.settle(); s.go((7,10)); p.run('up',2); p.run('',3); p.tap(s.ok,3,2); f0=p.f; c=cnt()
    while p.f-f0<3600 and not s.boxed():
        p.save('a0'); best=(9999,None)
        for t in POT:
            p.load('a0'); n=blow(t)
            if n>=best[0]: continue
            p.save('a1'); m=999
            for u in POT: p.load('a1'); m=min(m,blow(u,90))
            best=min(best,(n+m,t),key=lambda b:b[0])
        p.load('a0'); blow(best[1]) if best[1] else p.run('',10)
    print('   ',score(),'snakes'); p.run('',200); s.story(); p.run('',60); return cnt()-c,s.flag(0xe7)
def wing():
    take('leg_pyramid1'); c=cnt(); G.wing(5,0); s.story(); s.ramp((50,11)); s.loot(); return cnt()-c,bool(p.b(0xa45)>>3&1)
def switch():          # the recorded stage up to the moment he comes into the shaft; over the ledge onto the switch; the door below it
    A,B=(json.load(open(SRC+n+'.json'))['hist'] for n in ('leg_prison','leg_aqueduct1')); todo=[x[:] for x in B[len(A)-1:]]; todo[0][1]-=A[-1][1]; take('leg_prison'); p.load('x')
    seen=False
    for x in todo:
        if x[0]=='poke': p.poke(x[1],bytes.fromhex(x[2])); continue
        k=x[1]
        while k>0:
            q=min(k,30); p.run(x[0],q); k-=q
            if s.scene==0xf and not seen and not s.boxed(): seen=True; p.save('shaft')
    p.load('shaft'); p.run('',30); s.settle(); c=cnt(); s.clear(lim=2500); s.go((13,38)); p.run('down',50); p.run('',60); s.settle(); s.leave(k=2); s.story(); s.loot(); return cnt()-c,bool(p.b(0xa40)>>2&1)
bad=0
for f,n in ((seth,1),(ann,1),(luke,1),(snakes,2),(wing,1),(switch,1)):
    if ONLY and f.__name__ not in ONLY: continue
    try: r=f()
    except Exception as e: r=(0,repr(e)[:160])
    good=r==(n,True); bad+=not good; p.png(f'{OUT}/last_{f.__name__}.png',scale=2); print('ok   ' if good else 'FAULT',f.__name__,'jewels, flag:',r,s.info()[:60],flush=True)
print('faults:',bad); p.quit(); sys.exit(bad>0)
