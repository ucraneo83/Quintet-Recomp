# the wide sky compared with the emulator's 4:3 sky for the camera with the same picture centre
from edge import *
pp.EXE=H+"/old/"+sys.argv[1]; a=[a for a in SP if a[2]==0x3e][0]; n,s,i,mw,_,x,y=a[:7]
CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read()
C=[0,30,59,90,130,200,300,460]   # cameras
L='turbo on\nloadstate 1\n'+script([(10,'poke',0x1b88,'28002800',1),(13,'poke',0x37c,le(11*16)+le(y*16)+'00',1),(16,'poke',0x318,'%02x%02x'%(s,n),1)],2)+'wait 240\nturbo off\n'
L+=''.join(f'pokefor 800 {le(c+112)} 12\n' for c in C)+'quit\n'
rc,o,t,d=pp.port('skymid',L,files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,0)},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},timeout=120)
P=sorted(glob.glob(d+'/dump/*.ppm')); W=[ppm(P[len(P)-13*(len(C)-k)+10]) for k in range(len(C))]
e=Retro(CORE,ROM,H+"/runs/s9x"); e.run(3); e.load_state(H+"/runs/base.st")
for f in range(260):
    if f==13: e.poke(0x37c,bytes.fromhex(le(11*16)+le(y*16)+"00"))
    if f==16: e.poke(0x318,[s,n])
    e.run()
R=[]
for c,w in zip(C,W):
    span=w.shape[1]-256; d_=span//2+8; l=min(d_,c); ce=max(0,min(mw-256,c-l+span//2))
    for _ in range(12): e.poke(0x800,bytes.fromhex(le(ce+112))); e.poke(0x1b88,bytes.fromhex('28002800')); e.run()
    b=rfb(e); full=np.full_like(w,40); full[:,span//2:span//2+256]=b[:224]
    m=w[60:216,span//2:span//2+256].astype(int); dif=(np.abs((m&0xf8)-(b[60:216].astype(int)&0xf8)).max(2)>8).mean()*100
    R.append((w,full,round(dif,1)))
print(rc,'cameras',C,'difference with the emulator in the middle 256 columns, %',[r[2] for r in R])
sheet([[R[k][0],R[k][1],R[k+1][0],R[k+1][1]] for k in range(0,len(R),2)],'skymid.png')
