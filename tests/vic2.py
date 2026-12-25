import sys
from lair import *
from boss_lib import B,STAT,le
nm=list(B)[int(sys.argv[1])]; n,s,x,y=B[nm]
def st(b=None,k=1):
    for _ in range(k):
        for a,h in STAT[:1]: e.poke(a,bytes.fromhex(h))
        e.held={BUTTONS[q] for q in b.split('+')} if b else set(); e.run()
e.load_state(H+'/runs/lair1.st'); st(None,20); e.poke(0x37c,bytes.fromhex(le(x)+le(y)+'00')); st(None,3); e.poke(0x318,[s,n]); st(None,420); sv=H+f'/runs/vb_{sys.argv[1]}.st'; e.save_state(sv)
def objs(): 
    M=e.wram(); return [(a,M[a+0x25],M[a+0x38]|M[a+0x39]<<8,M[a+0x1a]|M[a+0x1b]<<8,M[a+0x16]|M[a+0x17]<<8,M[a+0x18]|M[a+0x19]<<8,M[a]|M[a+1]<<8,M[a+2]|M[a+3]<<8) for a in range(0x840,0x1800,0x40) if (M[a+0x38]|M[a+0x39]<<8)]
own={o[2] for o in objs() if o[1]==3}; hp=max(o[1] for o in objs() if o[2] not in own); T=[o for o in objs() if o[2] not in own and o[1]>=min(hp,15)][:9]; res=[]; pics=[]
def dead(a):
    M=e.wram(); f=M[a+0x16]|M[a+0x17]<<8; e.poke(a+0x36,[0]); e.poke(a+0x25,[0]); e.poke(a+0x18,[0x10,0xaa]); e.poke(a+0x14,[0,0]); e.poke(a+0x16,[(f|0x400)&255,(f|0x400)>>8])
def one(a): e.poke(a+0x25,[1]); M=e.wram(); f=(M[a+0x16]|M[a+0x17]<<8)|0x800; g=(M[a+0x1a]|M[a+0x1b]<<8)|0x40; e.poke(a+0x16,[f&255,f>>8]); e.poke(a+0x1a,[g&255,g>>8])
for how in ('one','dead','all1','alldead'):
    for o in (T if how in('one','dead') else T[:1]):
        e.load_state(sv); st(None,2)
        for a in ([o[0]] if how in('one','dead') else [q[0] for q in T]): (one if '1' in how or how=='one' else dead)(a)
        ev=[]; M=e.wram(); mp=(M[0x314],M[0x316]); so=(M[0x29],M[0x2a],M[0x2b]); left0=len([q for q in objs() if q[2] not in own and q[1]])
        for t in range(1000):
            st('b' if t%40<4 and t>500 else None); M=e.wram(); c=(M[0x314],M[0x316]); q=(M[0x29],M[0x2a],M[0x2b])
            if c!=mp: ev.append(('map',c,t)); mp=c
            if q!=so: ev.append(('song',hex(q[1]),t)); so=q
        l=len([q for q in objs() if q[2] not in own and q[1]]); res.append((how,hex(o[0]),ev,f'{left0}->{l}')); pics.append(rfb(e)[:224:2,::2].copy())
print(nm,'parts',[(hex(o[0]),o[1],'%04x'%o[3],'%04x'%o[5]) for o in T]); [print('   ',r) for r in res if r[2] or r[0].startswith('all')]; np.save(H+f'/runs/vicp_{sys.argv[1]}.npy',np.array([p.repeat(2,0).repeat(2,1) for p in pics]))
