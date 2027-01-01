# Gaia at 40 health with ten enemy orbs: port above, original below
from tour2 import *
import g as G_
from gw import wide
G_.G['iog']=('babel/build-rc','GaiaSNESRecomp','iog_us.sfc'); CFG=open(H+'/runs/gm1cfg.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
P=[p for p in places('iog') if p[0]==0x3f][0]; ev,b=intro('iog'); ev=list(ev)+warp('iog',b,P); HP=[(b+150+4*k,'poke',0xad0,'0000') for k in range(3)]
EN=[(b+160+4*k,'poke',a,h) for k,(a,h) in enumerate(((0xad6,'2800'),(0xad8,'0000')))]
ev+=HP; T=b+200; ev+=[(T,'dump','h')]
rc,o,t,d=run('iog','hudg','turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=100,files={'config.ini':CFG}); a=wide(d,'h')[:48]; print(rc,a.shape)
v=G_.wr(d,'h'); print('hp',v[0xace],v[0xaca])
r=np.full((48,310,3),90,np.uint8); r[:48,:a.shape[1]]=a; png(OUT+'hudg.png',np.ascontiguousarray(r.repeat(4,0).repeat(4,1)))
