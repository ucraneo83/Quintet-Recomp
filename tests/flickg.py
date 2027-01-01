# Gaia: every picture of some scenes at 1280x800, wide/narrow changes per scene
from gw import *
from wide2 import ppm
G_.G['iog']=('gaia_flick','GaiaSNESRecomp','iog_us.sfc'); want=[int(x,16) for x in sys.argv[2].split(',')]; k=sys.argv[1]
ev,b=intro('iog'); ev=list(ev); PL={p[0]:p for p in places('iog')}; o='turbo on\n'; t=b+4; T=[]
for s in want:
    if s not in PL: continue
    ev+=warp('iog',t+8,PL[s])+[(t+170,'press','right',60),(t+235,'press','down',50),(t+290,'press','left',70),(t+365,'press','up',50)]; T.append((s,t)); t+=430
i=script([x for x in ev if x[0]<b+4]).rstrip()
rc,out,tm,d=run('iog','flg'+k,o+script(ev)+'wait 5\nquit\n',timeout=500,files={'config.ini':CFG},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'})
R=[r.split(',') for r in open(d+'/dump/presents.csv').read().split('\n')[1:] if r]; P=sorted(glob.glob(d+'/dump/*.ppm')); fr=[int(r[1]) for r in R]; res=[]
for s,t0 in T:
    I=[i for i,f in enumerate(fr) if t0+150<=f<t0+428 and i<len(P)]; S=[]
    for i in I:
        a=ppm(P[i]); w=a.shape[1]; l=(w-256)//2; mid=(a[60:200,l+16:l+240].max(2)>24).mean(); L_=(a[60:200,:l-2].max(2)>24).mean(); R_=(a[60:200,l+258:].max(2)>24).mean(); S.append((mid,L_,R_))
    S=np.array(S); 
    if len(S)<5: res.append((hex(s),'no pictures')); continue
    lit=S[:,0]>.25; ch=[int(((S[1:,j]<.01)!=(S[:-1,j]<.01))[lit[1:]&lit[:-1]].sum()) for j in (1,2)]; res.append((hex(s),len(I),'left/right switches',ch))
print(k,rc,round(tm),res,flush=True); shutil.rmtree(d+'/dump')
