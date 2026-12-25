# Terranigma: sprites in the sides in normal play, in the magic loop (04A0=8080) and in the box loop (4040)
from tnw import *
W=lambda m,a:int(m[a])|int(m[a+1])<<8
def side(d,t):
    o=np.fromfile(f'{d}/dump/{t}.oam.bin',np.uint8); n=0
    for i in range(128):
        x=int(o[4*i])|((int(o[512+i//4])>>(2*(i%4)))&1)<<8; y=int(o[4*i+1]); n+=(y<216 and (256<=x<300 or 460<x<496))
    return n, sum(1 for i in range(128) if int(o[4*i+1])<216 and not (int(o[512+i//4])>>(2*(i%4)))&1)
setup(); S=[int(x,16) for x in sys.argv[3].split(',')]
CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); PL={p[0]:p for p in places('tn')}; ev,b=intro('tn'); ev=list(ev)+[(b,'savestate','1')]; t=b+4
for s in S: ev+=[(t,'loadstate','1')]+warp('tn',t+8,PL[s])+[(t+200,'press','right',30),(t+240,'dump','%xn'%s),(t+242,'poke',0x4a0,'8080'),(t+250,'dump','%xm'%s),(t+252,'poke',0x4a0,'4040'),(t+262,'dump','%xb'%s)]; t+=270
rc,o,tm,d=run('tn','tnloop_'+tag,'turbo on\n'+script(ev)+'wait 3\nquit\n',timeout=500,files={'config.ini':CFG}); R=[]; tot=[0]*6
for s in S:
    if not os.path.exists(f'{d}/dump/{s:x}b.oam.bin'): continue
    k=[side(d,f'{s:x}{c}') for c in 'nmb']; k=[a for a,b in k]+[b for a,b in k]; lp=['%04x'%W(np.fromfile(f'{d}/dump/{s:x}{c}.wram.bin',np.uint8),0x49e) for c in 'nmb']; R.append((hex(s),k,lp)); tot=[a+b for a,b in zip(tot,k)]
print(tag,'exit',rc,round(tm),'side sprites: play %d, magic %d, box %d | middle %d %d %d'%tuple(tot)); print(R)
