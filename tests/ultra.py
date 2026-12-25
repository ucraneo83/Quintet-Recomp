from boss_lib import *
from tour import setini
from wide2 import ppm
import port as pp
pp.EXE=H+'/old/sb_rc8'; asp,win=int(sys.argv[1]),sys.argv[2]
CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = '+win).replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/norm_new.sav','rb').read()
o=['turbo on','wait 16','loadstate 1','wait 10']; pts=[]
for n,s,x,y in ((1,1,30,30),(2,1,40,32),(3,2,40,8),(5,1,30,30),(12,1,20,20),(16,1,30,30)): o+=['poke 1b88 28002800','poke 37c '+le(x*16)+le(y*16)+'00','wait 3','poke 318 %02x%02x'%(s,n),'wait 230','press right 40','turbo off','wait 4','turbo on']
o+=['quit']; rc,out,t,d=pp.port(f'ul{asp}','\n'.join(o)+'\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,asp)},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},timeout=100)
R=[r.split(',') for r in open(d+'/dump/presents.csv').read().split('\n')[1:] if r]; P=sorted(glob.glob(d+'/dump/*.ppm')); fr=[int(r[1]) for r in R]; I=[i for i in range(1,len(P)) if fr[i]-fr[i-1]==1 and (i+1>=len(P) or fr[min(i+1,len(fr)-1)]-fr[i]!=1)]
A=[ppm(P[i]) for i in I][-6:]; print(asp,win,rc,len(P),[a.shape for a in A][:1]); sheet([A[i:i+2] for i in range(0,len(A),2)],W+f'ul{asp}.png'); shutil.rmtree(d+'/dump')
