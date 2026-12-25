# final build at 1280x800 against the original in the reference emulator: native 256 columns and game memory
import os,sys
os.environ['WIDE']='1'
import g as G_
from tour2 import *
g,bd,k,K=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); G_.G[g]=(bd,)+G_.G[g][1:]
M=places(g)[k::K]; ev,end=build(g,M); fl={'config.ini':open(f'{H}/runs/boot_{g}/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800'+('\nWidescreen = 1' if g=='iog' else '')).replace('DisableFrameDelay = 0','DisableFrameDelay = 1')}
rc,o,t,d=run(g,f'aud_{g}{k}','turbo on\n'+script(ev)+'quit\n',files=fl,timeout=580); R=compare(g,ev,end,d,save=False)
json.dump(dict(rc=rc,t=t,res=R,want=[x[2] for x in ev if x[1]=='dump']),open(f'{H}/runs/aud_{g}_{k}.json','w')); print(g,k,'exit',rc,'%.0fs'%t,len(R),'of',3*len(M),flush=True)
for x in glob.glob(d+'/dump/*'):
    if not x.endswith(('.wram.bin','.fb.bgrx')): os.remove(x)
