from tnw import *
W=lambda m,a:int(m[a])|int(m[a+1])<<8
s=int(sys.argv[1],16); SP=[int(x) for x in sys.argv[2].split(',')]; PL={p[0]:p for p in places('tn')}; ev,b=intro('tn'); e=emu('tn'); I={}
for x in ev:
    for f in range(x[0],x[0]+x[3]): I.setdefault(f,set()).update(BUTTONS[q] for q in x[2].split('+'))
for f in range(b): e.held=I.get(f,set()); e.run()
e.held=set(); st=e_save(e); R=[]
for n in SP:
    e_load(e,st); P={x[0]:x for x in warp('tn',8,PL[s])+[(200,'poke',0x648,'%02x00'%n),(203,'poke',0x100e,'0000'),(206,'poke',0x100a,'50c78d00'),(209,'poke',0x100e,'0000'),(212,'poke',0x918,'0100')]}; A=[];L=[]
    for f in range(1000):
        if f in P: e.poke(P[f][2],bytes.fromhex(P[f][3]))
        if 320<=f<900 and f%30==0: e.poke(0x13000,bytes(e.wram()[0x13002:0x13004]))
        e.run()
        if f>=212 and f%5==0:
            m=np.frombuffer(e.wram(),np.uint8); L.append('%02x:%04x'%(m[0x100c],W(m,0x100a)))
        if f>=300 and (f-300)%58==0: A.append(rfb(e)[:224][::2,::2].copy())
    m=np.frombuffer(e.wram(),np.uint8); print('spell',n,[(x,L.count(x)) for x in dict.fromkeys(L)],'end loop %04x'%W(m,0x49e),flush=True); R.append(A[:12])
sheet(R,'/tmp/quintet-work/an/magemu.png')
