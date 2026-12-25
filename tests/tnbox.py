from tour2 import *
import g as G_
from gw import wide
G_.G['tn']=('tnrecomp/build-rc','TerranigmaSNESRecomp','tn_eu.sfc'); CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
ev,b=intro('tn'); ev=list(ev); T0=10500
for f in range(b,T0):
    k=(f-b)%72
    if k==0: ev.append((f,'press','a',5))
    if k==13: ev.append((f,'press',('left','down','right','up')[(f//288)%4],46))
ev.append((T0+70,'poke',0x6d0,'ff'*16)); t=T0+90; tags=[]
# the box: each room is reached by walking; then every page of it
K=[('select',5,150),('right',40,30),('a',5,110),('b',5,90),('left',70,30),('up',30,20),('a',5,110),('b',5,90),('down',60,120),('left',60,60),('up',60,120),('a',5,110),('b',5,90),('start',5,110),('b',5,90),('l',5,110),('r',5,110),('select',5,140)]
for i,(k,h,w) in enumerate(K): ev+=[(t,'press',k,h),(t+h+w,'dump',f'n{i:02d}')]; t+=h+w+3; tags.append(f'n{i:02d}')
ev.sort(key=lambda x:x[0])
rc,o,tm,d=run('tn','tnbox','turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=280,files={'config.ini':CFG}); A=[wide(d,x) for x in tags]; A=[a[::1] for a in A if a is not None]; print(rc,round(tm),len(A),[hex(wr(d,x)[0x47e]|int(wr(d,x)[0x47f])<<8) for x in tags if os.path.exists(f'{d}/dump/{x}.wram.bin')])
sheet([[a[::2,::2] for a in A[i:i+6]] for i in range(0,len(A),6)],OUT+'tnbox.png')
