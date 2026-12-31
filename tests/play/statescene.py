"""Save states of many scenes loaded one after another in one run: does anything of the scene before stay in the picture?
usage: run.sh statescene.py sb|iog|tn [every n-th state]      (VARIANT=_name: another test copy, play/<game>_name)
Every state is loaded twice, once with the scenes in order and once backwards, so each time after a different one. The picture must be the same.
Differences: pictures side by side in run/statescene_<game>."""
import sys,glob,shutil
from play import *
g=sys.argv[1]; nth=int(sys.argv[2]) if len(sys.argv)>2 else 2; SRC={'sb':'full_port','iog':'g_full_port','tn':'t_full_port'}[g]; AT=(3,20,60)
names=[os.path.basename(f)[:-4] for f in sorted(glob.glob(f'{H}/play/run/{SRC}/st/leg_*.sav'),key=os.path.getmtime)][::nth]; R=[]
p=Play(g,'statescene_'+g); os.makedirs(p.d+'/st',exist_ok=True); p.run('',300)
for way in (names,names[::-1]):
    r={}
    for n in way:
        for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{SRC}/st/{n}{x}',p.d+'/st/x'+x)
        p.load('x'); t=0; r[n]=[]
        for a in AT: r[n].append(p.pic('',a-t)); t=a
    R.append(r)
p.quit(); bad=0; out=f'{H}/play/run/statescene_{g}'
for n in names:
    d=[int((np.abs(a.astype(int)-b).max(2)>8).sum()) for a,b in zip(R[0][n],R[1][n])]
    if max(d)>0: bad+=1; sheet([i for q in zip(R[0][n],R[1][n]) for i in q],f'{out}/{n}.png',2); print(n,'dots that differ after',dict(zip(AT,d)),'pictures')
print(g,len(names),'scenes,',bad,'with leftovers of another','-> ok' if not bad else '-> WRONG, see '+out); sys.exit(bad!=0)
