# status bars at full length: port above, original below. usage: hud4.py
from boss_lib import *
from tour import setini
from wide2 import ppm
import port as pp, g as G_
W2=W; pp.EXE=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'
CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read()
P=[(0x1b88,'28002800'),(0x336,'28'),(0x338,'28'),(0x330,'80')]
o=['turbo on','wait 16','loadstate 1','wait 10','poke 1b88 28002800','poke 37c '+le(40*16)+le(8*16)+'00','wait 3','poke 318 0203','wait 240','turbo off']+sum([[f'poke {a:x} {h}' for a,h in P]+['wait 2'] for _ in range(12)],[])+['wait 1','quit']
rc,out,t,d=pp.port('hud4','\n'.join(o)+'\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,3)},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},timeout=60); a=ppm(sorted(glob.glob(d+'/dump/*.ppm'))[-3])[:48]
e=Retro(CORE,ROM,H+'/runs/s9x'); e.run(3); e.load_state(H+'/runs/base.st'); e.run(10); e.poke(0x1b88,bytes.fromhex('28002800')); e.poke(0x37c,bytes.fromhex(le(40*16)+le(8*16)+'00')); e.run(3); e.poke(0x318,[2,3]); e.run(240)
for _ in range(24):
    for x,h in P: e.poke(x,bytes.fromhex(h))
    e.run()
b=rfb(e)[:48]; r=np.full((100,358,3),90,np.uint8); r[:48,:a.shape[1]]=a; r[50:98,51:307]=b; png(W2+'hud4.png',np.ascontiguousarray(r.repeat(4,0).repeat(4,1))); print(rc,a.shape)
r=open(H+'/roms/iog_us.sfc','rb').read()
for x in range(0x8220,0x8300,32): print('%05x'%x,r[x:x+32].hex(' '))
