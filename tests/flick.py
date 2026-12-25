# every picture of a boss defeat at 1280x800: do the sides go black while the middle does not?
from vic3 import *
from wide2 import ppm
from tour import setini
nm=list(B)[int(sys.argv[1])]; exe=sys.argv[2]; pp.EXE=os.path.expanduser(exe); n,s,x,y=B[nm]
C2=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
o=['turbo on','wait 16','loadstate 1','wait 20','poke 1b88 28002800','poke 37c '+le(x)+le(y)+'00','wait 3','poke 318 %02x%02x'%(s,n),'wait 300','turbo off','wait 120']
for a in (STATUES if MAIN[nm] is None else [MAIN[nm]]): o+=[f'poke {a+0x36:x} 00',f'poke {a+0x25:x} 00',f'poke {a+0x18:x} 10aa',f'poke {a+0x14:x} 0000',f'poke {a+0x16:x} 0004']
o+=['wait 700','quit']; rc,out,t,d=pp.port('fl'+sys.argv[1],'\n'.join(o)+'\n',env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},files={'saves/save1.sav':open(H+'/runs/norm_new.sav','rb').read(),'config.ini':C2,'sb_menu.ini':setini(0,3)},timeout=110)
P=sorted(glob.glob(d+'/dump/*.ppm'))[-820:]; S=[]
for p in P:
    a=ppm(p); w=a.shape[1]; l=(w-256)//2; mid=a[60:200,l+16:l+240].max(2); si=np.concatenate([a[60:200,:l-2],a[60:200,l+258:]],1).max(2); S.append((float((mid>24).mean()),float((si>24).mean())))
S=np.array(S); nar=(S[:,0]>.25)&(S[:,1]<.01); sw=int((nar[1:]!=nar[:-1]).sum()); print(nm,'exit',rc,'pictures',len(P),'narrow',int(nar.sum()),'changes wide/narrow',sw,'at',[int(i) for i in np.nonzero(nar[1:]!=nar[:-1])[0]][:12],flush=True)
k=[int(i) for i in np.linspace(0,len(P)-1,8)]; np.save(H+f'/runs/flp_{sys.argv[1]}.npy',np.array([ppm(P[i])[::2,::2] for i in k]))
shutil.rmtree(d+'/dump')
