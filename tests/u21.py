# Soul Blazer at 21:9 (picture 512 wide): left and right edge strips, enlarged
from vic3 import *
from wide2 import ppm
from tour import setini
pp.EXE=os.path.expanduser('~/quintet/soulblazerecomp/build-rc/SoulBlazerSNESRecomp')
C2=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1720x720').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
A=[a for a in json.load(open(H+'/runs/spots.json')) if (a[0],a[1]) in ((2,1),(5,4),(7,1),(15,1))]
o=['turbo on','wait 16']; T=[]
for a in A:
    for gx in (600,603,605): o+=['loadstate 1','wait 20','poke 1b88 28002800','poke 37c '+le(gx)+le(520)+'00','wait 3','poke 318 %02x%02x'%(a[1],a[0]),'wait 200','dump %x_%x_%d'%(a[0],a[1],gx)]; T.append('%x_%x_%d'%(a[0],a[1],gx))
rc,out,t,d=pp.port('u21','\n'.join(o+['wait 4','quit'])+'\n',env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},files={'saves/save1.sav':open(H+'/runs/norm_new.sav','rb').read(),'config.ini':C2,'sb_menu.ini':setini(0,int(sys.argv[1]))},timeout=100)
P=sorted(glob.glob(d+'/dump/*.ppm')); print(rc,len(P),ppm(P[-1]).shape if P else None)
R=[]; n=len(T)
for j,tg in enumerate(T):
    a=ppm(P[min(len(P)-1,int((16+(j+1)*225)*len(P)/(22+n*225))-3)]); m=np.fromfile(f'{d}/dump/{tg}.wram.bin',np.uint8); cam=int(m[0x33a])|int(m[0x33b])<<8; w=a.shape[1]
    print(tg,'cam',cam,'width',w,'cam%8',cam%8); R.append([a[60:140,:40].repeat(4,0).repeat(4,1),a[60:140,-40:].repeat(4,0).repeat(4,1)])
sheet([sum(R[i:i+3],[]) for i in range(0,len(R),3)],'/tmp/quintet-work/an/u21.png'); shutil.rmtree(d+'/dump')
