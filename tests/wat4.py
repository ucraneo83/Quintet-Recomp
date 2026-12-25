from boss_lib import *
from tour import script,setini
from wide2 import ppm
import port as pp
b=np.load(H+'/runs/valley.npy'); em=b[430:510,500:600]
pp.EXE=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'
CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read()
x,y=40,28; ev=[(10,'poke',0x1b88,'28002800',1),(13,'poke',0x37c,le(x*16)+le(y*16)+'00',1),(16,'poke',0x318,'0101',1)]
rc,o,t,d=pp.port('wat','turbo on\nwait 16\nloadstate 1\n'+script(ev,2).rstrip()+'\nwait 230\nquit\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,3)},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},timeout=60)
P=sorted(glob.glob(d+'/dump/*.ppm')); a=ppm(P[-5]); print(rc,a.shape,len(P))
# line them up: find the emulator strip (no clouds) in the port picture
best=(1e9,0,0); q=(em[20:60]>>3).astype(int)
for yy in range(40,a.shape[0]-40):
    for xx in range(0,a.shape[1]-100):
        c=(a[yy:yy+40:4,xx:xx+100:3]>>3).astype(int); v=np.abs(c-q[::4,::3]).sum()
        if v<best[0]: best=(v,xx,yy)
print('match',best); _,xx,yy=best; po=a[yy-20:yy+60,xx:xx+100]
row=np.concatenate([em.repeat(8,0).repeat(8,1),np.full((640,12,3),255,np.uint8),po.repeat(8,0).repeat(8,1)],1); png(W+'wat4.png',np.ascontiguousarray(row)); png(W+'wat5.png',np.ascontiguousarray(a))
n=(np.abs((em>>3).astype(int)-(po>>3)).max(2)>0); print('pixels that differ',int(n.sum()),'of',n.size)
print('columns, mean colour original:',[tuple(int(v) for v in em[:,k].mean(0)) for k in range(36,54,2)]); print('port:',[tuple(int(v) for v in po[:,k].mean(0)) for k in range(36,54,2)])
