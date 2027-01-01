# menus of the three games at 1280x800
import sys
from tour2 import *
import g as G_
from gw import wide
from boss_lib import le as le2
which=sys.argv[1]; rows=[]
if which=='sb':
    import port as pp; from tour import setini; from wide2 import ppm
    pp.EXE=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'; CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/norm_new.sav','rb').read()
    o=['turbo on','wait 16','loadstate 1','wait 10','poke 37c '+le(40*16)+le(8*16)+'00','wait 3','poke 318 0203','wait 230','turbo off']; pts=[]
    f=0
    for b in ('start','start','select','right','b','b','y','y'): o+=[f'press {b} 5','wait 55']; f+=61; pts.append((b,f))
    o+=['quit']; rc,out,t,d=pp.port('msb','\n'.join(o)+'\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,3)},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},timeout=100); P=sorted(glob.glob(d+'/dump/*.ppm')); print(rc,len(P),pts); n=len(P)
    A=[ppm(P[min(n-1,n-f+q-3)]).copy() for b,q in pts]
else:
    ev,b=intro(which); ev=list(ev); t=b+30; g=which
    if g=='iog': ev+=warp('iog',t,[p for p in places('iog') if p[0]==1][0]); t+=260
    if g=='tn': ev+=warp('tn',t,[p for p in places('tn') if p[0]==int(os.environ.get('MAP','0x10'),16) or p[0]>=0x46][0]); t+=330
    K=('start','start','select','right','a','b','b','x','x') if g=='iog' else ('start','right','a','b','b','select','select','x','x'); tags=[]
    for i,k in enumerate(K): ev+=[(t,'press',k,5),(t+70,'dump',f'm{i}')]; t+=75; tags.append(f'm{i}')
    G_.G['iog']=('gdbg/b' if 0 else 'babel/build-rc','GaiaSNESRecomp','iog_us.sfc'); G_.G['tn']=('tnrecomp/build-rc','TerranigmaSNESRecomp','tn_eu.sfc')
    src=H+'/runs/gm1cfg.ini' if g=='iog' else H+'/runs/boot_tn/app/config.ini'; CFG=open(src).read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
    rc,o,tm,d=run(g,'m'+g,'turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=110,files={'config.ini':CFG}); A=[wide(d,x) for x in tags]; print(g,rc,round(tm),[a.shape if a is not None else None for a in A][:3]); A=[a for a in A if a is not None]
if A: sheet([A[i:i+3] for i in range(0,len(A),3)],OUT+f'm_{which}.png')
