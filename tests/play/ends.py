"""The added sides of the wide picture at both ends of a place, where the view stops and all the extra width lies on one side, and in the middle.
usage: T=500 run.sh ends.py sb|iog|tn [every n-th state] [walk|look]
walk: from every kept state the hero goes to the farthest cell he can reach on the left, then on the right, in 4:3; the buttons are kept (run/ends_<game>/walks.json).
look: the same buttons in every shape. Checked: the game's memory is that of 4:3, the 4:3 picture is a part of the wide one, and each place looks the same again when
it is loaded after all the others (what the program remembers from another map must not show). The pictures, ends_<shape>_*.png, have to be LOOKED AT: a row is one
place: on the way to the left, at the left end, on the way to the right, at the right end; the thin lines are the edges of the original picture. Look at every
layer (clouds, water, distant scenery, light, status line, text boxes), at figures and at what appears late or stops at the line."""
import sys,glob,shutil,pickle
from play import *
from PIL import Image,ImageDraw
g=sys.argv[1]; nth=int(sys.argv[2]) if len(sys.argv)>2 else 3; what=sys.argv[3] if len(sys.argv)>3 else 'both'
SRC={'sb':'full_port','iog':'g_full_port','tn':'t_full_port'}[g]; SH=[(a,('4x3','16x9','16x10','21x9')[a-1]) for a in SHAPES[g]]
names=[os.path.basename(f)[:-4] for f in sorted(glob.glob(f'{H}/play/run/{SRC}/st/leg_*.sav'),key=os.path.getmtime)][::nth]; out=f'{H}/play/run/ends_{g}'+os.environ.get('OUT',''); os.makedirs(out,exist_ok=True); WF=f'{H}/play/run/ends_{g}/walks.json'
def take(p,n):
    os.makedirs(p.d+'/st',exist_ok=True)
    for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{SRC}/st/{n}{x}',p.d+'/st/x'+x)
    p.load('x'); p.run('',12)
if what in('both','walk'):
    sys.argv=[{'sb':'sbplay.py','iog':'iogplay.py','tn':'tnplay.py'}[g]]; p=Play(g,f'ends_{g}_walk',files=shapefiles(g,1),god=True); p.run('',300)
    if g=='sb': from sb import SB as C
    elif g=='iog': from iog import IOG as C
    else: from tn import TN as C
    s=C(p); W=json.load(open(WF)) if os.path.exists(WF) else {}
    seen={}
    for n in names:
        if n in W: continue
        w=[]
        for left in (True,False):
            try:
                take(p,n) if left else None; p.hist=[]; f=p.f
                if hasattr(s,'bad'): s.bad.clear()
                R=[tuple(map(int,q)) for q in s.reach()]; X=[q[0] for q in R]; x=(min if left else max)(X)
                if left and max(X)-min(X)<17: print(n,'one screen wide, left out'); break          # nothing to scroll
                k=(getattr(s,'map',None),min(X),max(X))
                if left and k[0] is not None and k in seen: print(n,'the same stretch as',seen[k]); break
                if left: seen[k]=n
                q=min((q for q in R if q[0]==x),key=lambda q:abs(q[1]-s.pos[1])); a=s.pos; s.go(q); w.append([[int(b),int(k)] for b,k in p.hist if isinstance(b,(int,np.integer))]); print(n,'left' if left else 'right',a,'->',q,'now',s.pos,p.f-f,'frames',flush=True)
            except Exception as e: print(n,'no walk',repr(e)[:90],flush=True); w.append([])
        W[n]=w; json.dump(W,open(WF,'w'))
    p.quit()
if what in('both','look'):
    W=json.load(open(WF)); names=[n for n in names if n in W and any(W[n])]; I={}; M={}; bad=0

    def replay(p,w,cap):          # the buttons of a walk; pictures at half way and at the end
        tot=sum(k for _,k in w); t=0; o=[]
        for b,k in w:
            while k>0:
                q=min(k,max(1,tot//2-t) if t<tot//2 else k); p.run(b,q); t+=q; k-=q
                if t==tot//2 and len(o)<1: o.append(p.pic('',1)) if cap else p.run('',1)
        if len(o)<1: o.append(p.pic('',1)) if cap else p.run('',1)
        o.append(p.pic('',30)) if cap else p.run('',30); return o
    mark=open(f'{H}/play/{g}'+os.environ.get('VARIANT','')+'/VERSION').read().strip(),os.environ.get('OPT',''),names          # a shape once filmed is kept: a run that was cut short goes on from there
    for a,sh in SH:
        kept=f'{out}/look_{a}.pkl'
        if os.path.exists(kept):
            K=pickle.load(open(kept,'rb'))
            if K[0]==mark: bad+=K[1]; I.update(K[2]); M.update(K[3]); print(sh,'kept from before',flush=True); continue
        was=bad
        p=Play(g,f'ends_{g}_{a}',files=shapefiles(g,a,(os.environ.get('OPT','')+',').replace(',','\n').lstrip()),god=True); p.run('',300); print(sh,flush=True)
        for n in names: take(p,n); I[n,a]=replay(p,W[n][0],1)+replay(p,W[n][1],1); M[n,a]=bytes(p.ram)
        if a==SH[-1][0]:
            for n in names[::-1]:          # once more in the other order, only the left end
                take(p,n); v=replay(p,W[n][0],1)
                if any(x.shape!=y.shape or (x!=y).any() for x,y in zip(v,I[n,a])): bad+=1; print('  looks different after another place:',n,int((v[1]!=I[n,a][1]).any(2).sum()),'dots',flush=True)
        p.quit(); pickle.dump((mark,bad-was,{k:v for k,v in I.items() if k[1]==a},{k:v for k,v in M.items() if k[1]==a}),open(kept+'.new','wb')); os.replace(kept+'.new',kept)
    ends=0
    for a,sh in SH[1:]:
        if max(i.shape[1] for n in names for i in I[n,a])<=256: sys.exit(f'FAULT {sh}: the picture is never wider than 256, nothing was tested')
        rows=[]
        for n in names:
            c=[]
            for k,(i,b) in enumerate(zip(I[n,a],I[n,1])):
                o=origin(i,b); w=i.shape[1]; d=int((np.abs(i[:,o:o+256].astype(int)-b).max(2)>8)[40:192].sum()) if b.shape[1]==256 else -1; ends+=o!=(w-256)//2; j=np.array(i); j[:14,min(o,w-1)]=j[:14,min(o+255,w-1)]=(255,0,255); j[-6:,min(o,w-1)]=j[-6:,min(o+255,w-1)]=(255,0,255); c.append((j,o,d))
            q=sum(x!=y for x,y in zip(M[n,a],M[n,1])); rows.append((n,c)); bad+=q>0 or any(x[2]>0 for x in c); print(sh,n,'view begins at',[x[1] for x in c],'dots',[x[2] for x in c],'bytes',q,flush=True)
        for k in range(0,len(rows),5):
            w=rows[0][1][0][0].shape[1]+4; S=Image.new('RGB',(4*w,5*238),(90,0,90)); D=ImageDraw.Draw(S)
            for y,(n,c) in enumerate(rows[k:k+5]):
                D.text((2,y*238),n+'   '+sh,fill='yellow')
                for x,(j,_,_) in enumerate(c): S.paste(Image.fromarray(np.ascontiguousarray(j)),(x*w,y*238+12))
            S.save(f'{out}/ends_{sh}_{k//5}.png')
    print(len(names),'places, pictures with the view at an end:',ends,'| to look at first:',bad,'| pictures in',out)
    os.makedirs(H+'/checks',exist_ok=True); open(f'{H}/checks/{g}_ends.txt','w').write(open(f'{H}/play/{g}'+os.environ.get('VARIANT','')+'/VERSION').read().strip()+f'\n{bad} to look at\n')
