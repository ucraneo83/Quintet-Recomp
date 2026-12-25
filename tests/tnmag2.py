from tnw import *
W=lambda m,a:int(m[a])|int(m[a+1])<<8
setup(); s=int(sys.argv[3],16); SP=[int(x) for x in sys.argv[4].split(',')]; CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); PL={p[0]:p for p in places('tn')}; ev,b=intro('tn'); ev=list(ev)+[(b,'savestate','1')]; t=b+4
for n in SP:
    E=[(t,'loadstate','1')]+warp('tn',t+8,PL[s])+[(t+200,'poke',0x648,'%02x00'%n),(t+203,'poke',0x100e,'0000'),(t+206,'poke',0x100a,'50c78d00'),(t+209,'poke',0x100e,'0000'),(t+212,'poke',0x918,'0100')]
    E+=[(t+334+29*i,'poke',0x13000,'0000') for i in range(20)]+[(t+303+58*i,'dump',f's{n:02d}_{i:02d}') for i in range(12)]; E.sort(key=lambda x:x[0]); ev+=E; t+=1000
rc,o,tm,d=run('tn','tnmag_'+tag,'turbo on\n'+script(ev)+'wait 3\nquit\n',timeout=560,files={'config.ini':CFG}); print(tag,'exit',rc,round(tm))
