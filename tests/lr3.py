# last row after the fix. Soul Blazer: six maps in 21:9; Terranigma: maps where only the middle was dark
from tour2 import *
import g as G_
from gw import wide
G_.G['tn']=('tnrecomp/build-rc','TerranigmaSNESRecomp','tn_eu.sfc'); CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
want=[int(x,16) for x in sys.argv[1].split(',')]; PL={p[0]:p for p in places('tn')}; ev,b=intro('tn'); ev=list(ev); t=b+4; T=[]
for s in want: ev+=warp('tn',t+8,PL[s])+[(t+296,'dump',f'{s:03x}c')]; t+=300; T.append(f'{s:03x}c')
rc,o,tm,d=run('tn','lr3','turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=110,files={'config.ini':CFG}); A=[wide(d,x) for x in T]
bl=lambda a,y:float((a[y].max(1)<8).mean())
print(rc,round(tm),[(x,round(bl(a,221),2),round(bl(a,222),2),round(bl(a,223),2)) for x,a in zip(T,A)]); sheet([[a[150:] for a in A[:3]]],OUT+'lr3.png')
