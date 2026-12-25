# Gaia, emulator: strongest enemy per boss scene, let its own death run, and list scenes and songs afterwards
from tour2 import *
W=lambda m,a:int(m[a])|int(m[a+1])<<8
k=int(sys.argv[1]); os.makedirs(H+f'/runs/s9x_ib{k}',exist_ok=True); e=Retro(CORE,H+'/roms/iog_us.sfc',H+f'/runs/s9x_ib{k}'); PL={p[0]:p for p in places('iog')}
ev,b=intro('iog'); I={}
for x in ev:
    for f in range(x[0],x[0]+x[3]): I.setdefault(f,set()).update(BUTTONS[q] for q in x[2].split('+'))
for f in range(b): e.held=I.get(f,set()); e.run()
s=e_save(e)
def acts():
    m=e.wram(); return sorted(((W(m,0x10000+a+0x26),a,W(m,a+0x14),W(m,a+0x16)) for a in range(0x1000,0x1e00,0x30) if W(m,a) and 0<W(m,0x10000+a+0x26)<=400),reverse=True)
for sc in ((0x29,),(0x55,),(0x67,),(0x8a,),(0xf6,),(0xe3,))[k]:
    p=PL[sc]; e_load(e,s); R=[]
    for t in range(700):
        for x in warp('iog',8,p):
            if x[0]==t: e.poke(x[2],bytes.fromhex(x[3]))
        if t%30==0 and t>30: e.poke(0xace,[40,0])
        e.held={BUTTONS['up']} if 260<t<400 and sc in(0x55,0x67) else set(); e.run()
    A=acts(); print(hex(sc),'enemies (health, actor, x, y)',[(h,hex(a),x,y) for h,a,x,y in A][:6],flush=True); g=[rfb(e)[:224].copy()]
    if not A: np.save(H+f'/runs/ibd_{sc:02x}.npy',np.array(g)); continue
    h,a,_,_=A[0]; m=e.wram(); pt=[W(m,0x11004+a),W(m,0x11006+a)]; print('  death script %04x %02x'%tuple(pt)); 
    f=W(m,a+0x10)|0x40; e.poke(0x10026+a,[0,0]); e.poke(a+0x10,[f&255,f>>8]); 
    if pt[0]: e.poke(a,[pt[0]&255,pt[0]>>8]); e.poke(a+2,[pt[1]&255]); e.poke(a+8,[0,0]); e.poke(a+0x2c,[0,0,0,0])
    M=[]
    for t in range(1500):
        e.held={BUTTONS['a']} if t%50<4 and t>300 else set(); e.run(); m=e.wram(); q=('scene %02x'%m[0x644],'song %02x'%m[0x687],len(acts()))
        if not M or M[-1][1][:2]!=q[:2]: M.append((t,q))
        if t%215==0: g.append(rfb(e)[:224].copy())
    print('  after:',M[:10],'enemies left',[(h,hex(a)) for h,a,_,_ in acts()][:3],flush=True); np.save(H+f'/runs/ibd_{sc:02x}.npy',np.array(g))
