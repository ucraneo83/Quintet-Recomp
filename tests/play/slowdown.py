"""Where does a game slow down? Replays the recorded playthrough from its saved points and looks where the processor stands at the end of every picture: in the game's wait loop (done in time) or
somewhere else (this picture brought no step).   run.sh slowdown.py sb|iog|tn [every n-th stage] [first] [pictures a stage]      (needs PACE_LOG in the test copy)"""
import sys,glob,collections
from play import *
g=sys.argv[1]; every=int(sys.argv[2]) if len(sys.argv)>2 else 1; first=int(sys.argv[3]) if len(sys.argv)>3 else 1; cap=int(sys.argv[4]) if len(sys.argv)>4 else 1800; tag=f'{g}_{every}_{first}'+os.environ.get('TAG','')
SRC=f'{H}/play/run/'+{'sb':'full_port','iog':'g_full_port','tn':'t_full_port'}[g]+'/st/'; L=[os.path.basename(f)[:-5] for f in sorted(glob.glob(SRC+'leg_*.json'),key=os.path.getmtime)]
out=f'{H}/play/run/pace_{tag}.bin'; os.environ['PACE_LOG']=out
if os.path.exists(out): os.remove(out)
p=Play(g,'pace_'+tag,god=True); p.run('',200); M=[]
for j in range(first,len(L),every):
    A=json.load(open(SRC+L[j-1]+'.json')); B=json.load(open(SRC+L[j]+'.json')); n=len(A['hist'])
    if B['hist'][:n-1]!=A['hist'][:-1]: continue
    os.makedirs(p.d+'/st',exist_ok=True); [shutil.copy(SRC+L[j-1]+e,p.d+'/st/x'+e) for e in ('.sav','.json')]; p.load('x'); rest=B['hist'][n-1:]
    try: rest=[[rest[0][0],rest[0][1]-A['hist'][-1][1]]]+rest[1:] if rest and rest[0][0]==A['hist'][-1][0] else rest
    except TypeError: continue
    left=cap; M.append((L[j],os.path.getsize(out)//8))
    for e in rest:
        if left<=0: break
        if e and e[0]=='poke': p.poke(e[1],bytes.fromhex(e[2])); continue
        if e[1]>0: k=min(e[1],left); p.run(e[0],k); left-=k
p.quit(); d=np.fromfile(out,np.uint32).reshape(-1,2); pc=d[:,0]&0xffffff; mp=d[:,1]&0xffff; ini=d[:,1]>>16&0xff; nmi=d[:,1]>>24&1; seen=(ini&0x80==0)&(ini&15>0)
c=collections.Counter(pc[seen].tolist()); tot=int(seen.sum()); print(g,len(d),'pictures,',tot,'with a picture to see,',len(M),'stages; where the processor stands:')
for a,k in c.most_common(14): print('  %06x %7d %5.1f %%'%(a,k,100*k/tot))
