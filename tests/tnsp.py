# Terranigma's seven special scenes, port at 1280x800 and original
from tour2 import *
import g as G_
from gw import wide
G_.G['tn']=('tnrecomp/build-rc','TerranigmaSNESRecomp','tn_eu.sfc'); CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
J=json.load(open(H+'/runs/tn_doors.json')); s=int(sys.argv[1],16); P=(s,)+tuple((J.get(str(s)) or [[128,128,1,0]])[0]); print(hex(s),P)
ev,b=intro('tn'); ev=list(ev)+warp('tn',b+20,P); T=[b+200,b+330,b+520,b+760]
ev+=[(T[1]+4,'press','right',8),(T[2]+4,'press','a',5)]; ev+=[(t,'dump',f'x{i}') for i,t in enumerate(T)]; ev.sort(key=lambda x:x[0])
rc,o,tm,d=run('tn',f'tnsp{s:x}','turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=100,files={'config.ini':CFG}); A=[wide(d,f'x{i}') for i in range(4)]
e=emu('tn') if os.makedirs(H+f'/runs/s9x_tn',exist_ok=True) is None else 0; I={}; PK={}
for x in ev:
    if x[1]=='press':
        for f in range(x[0],x[0]+x[3]): I.setdefault(f,set()).update(BUTTONS[q] for q in x[2].split('+'))
    if x[1]=='poke': PK.setdefault(x[0],[]).append(x)
B=[]
for f in range(T[-1]+1):
    for x in PK.get(f,[]): e.poke(x[2],bytes.fromhex(x[3]))
    e.held=I.get(f,set()); e.run()
    if f in T: B.append(rfb(e)[:224].copy())
m=wr(d,'x1'); print(hex(s),'exit',rc,'map now %x'%(m[0x47e]|int(m[0x47f])<<8),[a is not None for a in A]); np.savez(H+f'/runs/tnsp_{s:x}.npz',*[np.concatenate([a,b],1) for a,b in zip(A,B) if a is not None])
