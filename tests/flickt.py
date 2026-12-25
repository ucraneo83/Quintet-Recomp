# Terranigma: every picture while walking on some wide maps at 1280x800; do the sides switch between landscape and black?
from tour2 import *
import g as G_
from wide2 import ppm
G_.G['tn']=('tnw_fin','TerranigmaSNESRecomp','tn_eu.sfc'); k=sys.argv[1]; want=[int(x,16) for x in sys.argv[2].split(',')]
CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
PL={p[0]:p for p in places('tn')}; ev,b=intro('tn'); ev=list(ev); t=b+4; T=[]
for s in want: ev+=warp('tn',t+8,PL[s])+[(t+165,'turbo','off')]+[(t+170,'press','right',90),(t+265,'press','down',70),(t+340,'press','left',120),(t+465,'press','up',80),(t+552,'turbo','on')]; T.append((s,t)); t+=560
rc,o,tm,d=run('tn','flt'+k,'turbo on\n'+script([x for x in ev if x[0]<b+4])+'turbo off\n'+script([x for x in ev if x[0]>=b+4],b)+'wait 5\nquit\n' if 0 else 'turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=600,files={'config.ini':CFG},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'})
R=[r.split(',') for r in open(d+'/dump/presents.csv').read().split('\n')[1:] if r]; P=sorted(glob.glob(d+'/dump/*.ppm')); fr=[int(r[1]) for r in R]; res=[]
for s,t0 in T:
    I=[i for i,f in enumerate(fr) if t0+150<=f<t0+555 and i<len(P)]; S=[]
    for i in I:
        a=ppm(P[i]); w=a.shape[1]; l=(w-256)//2; q=lambda z:(z.max(2)>24).mean(); S.append((q(a[50:205,l+16:l+240]),q(a[50:205,:l-2]),q(a[50:205,l+258:])))
    S=np.array(S) if S else np.zeros((1,3)); lit=S[:,0]>.25; out=[]
    for j in (1,2):
        st=[bool(x) for x in (S[:,j]<.01)[lit]]; runs=[]
        for v in st:
            if runs and runs[-1][0]==v: runs[-1][1]+=1
            else: runs.append([v,1])
        out.append((len(runs)-1,sum(1 for r in runs[1:-1] if r[1]<12)))
    st=np.abs(np.diff(S[:,1:],axis=0))[lit[1:]&lit[:-1]]; 
    dj=np.abs(np.diff(S[:,1:],axis=0)).max(1)*(lit[1:]&lit[:-1]); q=int(dj.argmax()); np.save(f'{H}/runs/flj_{s:03x}.npy',np.array([ppm(P[I[min(max(q+z,0),len(I)-1)]])[::2,::2] for z in (-20,-1,0,1,2,20)])); print(hex(s),'step at frame',fr[I[q]]-t0,'pictures',[round(float(x),2) for x in S[max(q-2,0):q+4,1]],[round(float(x),2) for x in S[max(q-2,0):q+4,2]]); res.append((hex(s),len(I),'left/right (changes, short flashes)',out,'largest step between two pictures',round(float(st.max()),2) if st.size else None))
print(k,rc,round(tm),res,flush=True); shutil.rmtree(d+'/dump')
