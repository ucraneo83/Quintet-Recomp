import gscan as Q, g as G_, sys
from tour2 import *
G_.G['iog']=('babel/build-rc','GaiaSNESRecomp','iog_us.sfc')
k=int(sys.argv[1]); M=places('iog')[k::12]; ev,end=build('iog',M)
rc,o,t,d=run('iog',f'goam_{k}','turbo on\n'+script(ev)+'quit\n',timeout=500,files={'config.ini':Q.CFG}); print(k,rc,round(t),flush=True)
