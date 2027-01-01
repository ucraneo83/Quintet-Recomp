# full screen in the three games; Illusion of Gaia's finer 3D ground on and off
from qt import *
def wr(d,t='a'): return np.fromfile(f'{d}/dump/{t}.wram.bin',np.uint8)
W=lambda m,a:int(m[a])|int(m[a+1])<<8
SEED={g:seed(g) for g in G}; TEXT=open(f'{H}/runs/qt_iog_lstay/app/saves/save1.sav','rb').read()
def pics(d): return [np.asarray(Image.open(f)).astype(int) for f in sorted(glob.glob(d+'/win/*.ppm'))]
E=lambda s,**k:dict({'QM_OPEN':'60','QM_SCRIPT':s,'VGRAB':'20'},**k); L=LOAD%200
def box(a): m=a.sum(2)>24; r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; return (int(c[0]),int(r[0]),int(c[-1]-c[0]+1),int(r[-1]-r[0]+1)) if len(r) and len(c) else None
def sv(a,n): Image.fromarray(a.astype(np.uint8)).save(A+f'an/q4_{n}.png')
def job(j):
    g,n=j; f=SEED[g]
    if n=='full':
        rc,d,o=run(g,'full',L,files=f,env=E('AR.s')); p=pics(d); a=p[-1]; sv(a,'full_'+g); c1=conf(d,'Fullscreen'); P=panels(d); P[0].save(A+f'an/q4_fullp_{g}.png')
        rc2,d,o=run(g,'full',L,env=E('A.sR.'),keep=1); q=pics(d); return g,n,'window then',p[0].shape[:2],'full screen',a.shape[:2],'picture',box(a),c1,'| after a restart',q[0].shape[:2],'back to a window',q[-1].shape[:2],conf(d,'Fullscreen')
    if n=='mode7':
        s='turbo on\nwait 5200\nquit\n'; r=[]
        for v in (0,1): d=run(g,f'mode7{v}',s,env={'VGRAB':'60'},cfg=CFG%('OpenGL','opengl')+f'[Graphics]\nEnhancedMode7 = {v}\n',timeout=300)[1]; r.append(d)
        x=[]; F=[sorted(glob.glob(d+'/win/*.ppm')) for d in r]
        for a,b in zip(*F): p,q=[np.asarray(Image.open(z)).astype(int) for z in (a,b)]; x.append((round(float(np.abs(p-q).mean()),1),os.path.basename(a)))
        x.sort(reverse=True); return g,n,[len(z) for z in F],x[:6]
if __name__=='__main__':
    J=[j.split(':') for j in sys.argv[1].split(',')]
    with T(4) as p:
        for r in p.map(job,J): print(*r,sep=' | ',flush=True)
