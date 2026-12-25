# starting points for the menu tests in rooms wider than a screen: Gaia (slot 1 only) and Terranigma
import sys; sys.argv=['x','x','x']
from tour2 import places,warp
from qt import *
C={'iog':[0x01,0x0a,0x4c,0x30],'tn':[0x147,0x192,0x3aa,0x4d]}
def one(j):
    g,m=j; P={p[0]:p for p in places(g)}
    if m not in P: return g,hex(m),'no entrance'
    slot=1 if g=='iog' else 2; f={'saves/save%d.sav'%slot:open(glob.glob(f'{H}/runs/qseed_{g}/save*.sav')[0],'rb').read()}
    o=['wait 30',f'loadstate {slot}']; c=32
    for e in warp(g,60,P[m]):
        o.append(f'wait {e[0]-c}'); c=e[0]
        if e[1]=='poke': o.append(f'poke {e[2]:x} {e[3]}'); c+=2
        else: o.append(' '.join(str(x) for x in e[1:])); c+=(e[3]+1 if e[1]=='press' else 0)
    o+=['wait 260','dump a',f'savestate {slot}','wait 20','quit']
    rc,d,log=run(g,'w%x'%m,'\n'.join(o)+'\n',files=f,gl=0); w=glob.glob(d+'/dump/a.*.wide.bgrx'); side=None
    if w: n=int(w[0].split('.')[-3]); a=np.fromfile(w[0],np.uint8).reshape(224,n,4)[:,:,:3].astype(int).sum(2); k=(n-256)//2; side=(n,round(float((a[:,:k]>24).mean()),2),round(float((a[:,-k:]>24).mean()),2)) if k else (n,0,0)
    return g,hex(m),rc,side,d
if __name__=='__main__':
    print({g:[hex(x) for x in C[g]] for g in C})
    with T(4) as p: R=list(p.map(one,[(g,m) for g in C for m in C[g]]))
    for r in R: print(*r)
    for g in C:
        ok=[r for r in R if r[0]==g and len(r)>4 and r[3] and r[3][1]>.6 and r[3][2]>.6]
        if ok:
            f=f'{H}/runs/qseed_{g}'; os.makedirs(f+'_old',exist_ok=True); [shutil.move(x,f+'_old/') for x in glob.glob(f+'/*')]; [shutil.copy(x,f) for x in glob.glob(ok[0][4]+'/app/saves/save[12].sav')]; print(g,'starts in',ok[0][1],os.listdir(f))
