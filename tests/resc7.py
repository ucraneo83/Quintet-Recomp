import sys
from lair import *
import lair as L, random
from boss_lib import le
n,s,lx,ly,seed=[int(v) for v in sys.argv[1:6]]
ev=[]; hx,hy=lx,ly+2
e.load_state(H+'/runs/lair1.st'); L.LOG.clear(); step(None,10); e.poke(0x37c,bytes.fromhex(le(hx*16)+le(hy*16)+'00')); step(None,3); e.poke(0x318,[s,n]); step(None,200); g=[rfb(e)[:224].copy()]
A=[a for a in range(0x800,0x1c00,0x40) if w(a)==lx*16 and w(a+2)==ly*16 and 1<=e.wram()[a+0x2e]<=60]; a=A[-1]; print('lair',hex(a),e.wram()[a+0x2e]); e.poke(a+0x2e,[1,1]); random.seed(seed); rel=None; x0=None
exp=lambda: rfb(e)
def chg(): m=e.wram(); return (m[0x314],m[0x316])!=(n,s)
for k in range(260):
    x,y=pos(); left=e.wram()[a+0x2e]
    if left and x0 is None:
        # swing towards where the monster comes from
        d='up' if y>=hy else 'down'
        if abs(x-hx)>1: d='left' if x>hx else 'right'
        elif abs(y-hy)>1: d='up' if y>hy else 'down'
        else: d=random.choice(['up','up','left','right'])
        step(d,3); step('b',4); step(None,9)
    else:
        if x0 is None: x0=k; print('cleared at',k); e.save_state(H+f'/runs/clr{seed}.st'); step(None,30); goto(lx,ly+1,150); step(None,2); json.dump(L.LOG,open(H+f'/runs/clr{seed}.json','w')); break; step(None,60); g.append(rfb(e)[:224].copy())
        for t in ((lx,ly),(lx,ly+1)):
            goto(*t,lim=80)
            for d in ('up','down','left','right'):
                for _ in range(8):
                    step(d,1); 
                    if chg(): break
                if chg(): break
            if chg(): break
        if k==x0+1: g.append(rfb(e)[:224].copy())
    if chg(): rel=k; break
    if k%40==0: g.append(rfb(e)[:224].copy())
print(seed,'scene change at step',rel,(e.wram()[0x314],e.wram()[0x316]),pos()); g.append(rfb(e)[:224].copy()); 
if rel is not None: e.save_state(H+f'/runs/rel{seed}.st')
for q in range(12): step(None,25); g.append(rfb(e)[:224].copy())
sheet([g[i:i+8] for i in range(0,len(g),8)],W+f'resc_{seed}.png')
