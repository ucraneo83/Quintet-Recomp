import g as G_
from tour2 import *
from gw import wide
import gscan as Q
G_.G['iog']=(sys.argv[1],'GaiaSNESRecomp','iog_us.sfc'); PL={p[0]:p for p in places('iog')}; ev,b=intro('iog'); ev=list(ev)+[(b,'savestate','1')]; t=b+4; S=[int(x,16) for x in sys.argv[2].split(',')]
for s in S: ev+=[(t,'loadstate','1')]+warp('iog',t+8,PL[s])+[(t+162,'press','right',60),(t+240,'dump','n%x'%s)]; t+=260
rc,o,tm,d=run('iog','gnum','turbo on\n'+script(ev)+'quit\n',timeout=200,files={'config.ini':Q.CFG}); A=[wide(d,'n%x'%s) for s in S]; print(rc,[a.shape for a in A if a is not None]); sheet([[a for a in A if a is not None]],OUT+'gnum.png')
