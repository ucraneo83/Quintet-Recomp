# original: scene numbers at boot and what FA..FF look like when entered from a room (sizes left over from the room?)
from tour2 import *
W=lambda m,a:int(m[a])|int(m[a+1])<<8
e=emu('iog'); ev,b=intro('iog'); I={}
for x in ev:
    for f in range(x[0],x[0]+x[3]): I.setdefault(f,set()).update(BUTTONS[q] for q in x[2].split('+'))
last=None; g=[]
for f in range(b):
    e.held=I.get(f,set()); e.run(); m=e.wram(); k=(m[0x644],W(m,0x692))
    if k!=last: print(f,'scene %02x size'%k[0],k[1],'mode',end=' | '); last=k
    if f in(300,700,900,1090): g.append(rfb(e)[:224].copy())
print(); s=e_save(e); P_=[p for p in places('iog') if p[0]==1][0]
for sc in (0xf8,0xf9,0xfa,0xfb,0xfc,0xfd,0xfe,0xff):
    e_load(e,s)
    for t in range(300):
        for x in warp('iog',8,P_):
            if x[0]==t: e.poke(x[2],bytes.fromhex(x[3]))
        e.held=set(); e.run()
    a=W(e.wram(),0x692); e.poke(0x642,[sc,0])
    for t in range(400): e.run()
    m=e.wram(); print('scene %02x -> %02x size before %d after %d cam %d limits %d %d'%(sc,m[0x644],a,W(m,0x692),W(m,0x68a),W(m,0x6d6),W(m,0x6da))); g.append(rfb(e)[:224].copy())
sheet([g[:4],g[4:8],g[8:]],OUT+'gsc.png')
