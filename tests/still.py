# still.py <tag> <exe> <maps|all>: while the wide picture rests at a map border, nothing but animation may change.
# Compares the picture with the camera at the border and ~90 px away from it (window at the same place in both).
from edge import *
from concurrent.futures import ProcessPoolExecutor
def one(j):
    a,tag,side=j; i,side,rc,F=go(a,tag,side); n=len(F); mid=n//2; G=F[:,50:216].astype(np.int16)
    A=G[mid-34:mid+34]                    # camera at the border
    B=np.concatenate([G[mid-65:mid-56],G[mid+57:mid+66]])  # camera 26..42 px away, window still pinned
    # a pixel is "moved" when no picture of the other group ever shows a similar colour there
    def never(P,Q):
        m=np.zeros((len(P),)+P.shape[1:3],bool)
        lo,hi=Q.min(0)-20,Q.max(0)+20
        return ((P<lo)|(P>hi)).any(3).mean(0)>0.5
    mv=never(A,B)|never(B,A); E=mv[:,:40] if side=='left' else mv[:,-40:]
    return i,side,rc,round(mv.mean()*100,1),round(E.mean()*100,1)
if __name__=='__main__':
    tag=sys.argv[1]; pp.EXE=sys.argv[2]; J=[(a,tag,sd) for a in sel(sys.argv[3]) for sd in ('left','right')]
    if len(sys.argv)>4: k,K=map(int,sys.argv[4].split('/')); J=J[k::K]
    with ProcessPoolExecutor(int(os.environ.get("W","5")),mp_context=__import__("multiprocessing").get_context("fork")) as p: 
        R=[]
        for r in p.map(one,J): R.append(r); open(f'{H}/runs/still_{tag}.log','a').write(json.dumps(r)+'\n')
    json.dump(R,open(f'{H}/runs/still_{tag}_{sys.argv[4].replace("/","_") if len(sys.argv)>4 else "x"}.json','w'))
    for r in R: print('%02x %-5s rc%s moved %5.1f%% edge %5.1f%%'%r)
