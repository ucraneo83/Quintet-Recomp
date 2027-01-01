"""Scrolling, picture by picture, in every shape: does the whole picture move together, also at the sides?
usage: T=400 run.sh scroll.py sb|iog|tn [every n-th state] [pictures per direction]
From kept states the hero walks in all four directions. For each two pictures in a row the step of the background is found in the old picture
(wherever that lies in the wide one: at a room's end the view stops, origin() in play.py), and the same step must fit both margins: a margin that moves differently, or changes without moving (tiles that come late, columns that
jump), stands out. The steps must be the same in every shape as in 4:3. What stands out is saved as a strip of three pictures in a row, to be looked at."""
import sys,glob,shutil
from play import *
from PIL import Image
g=sys.argv[1]; nth=int(sys.argv[2]) if len(sys.argv)>2 else 8; N=int(sys.argv[3]) if len(sys.argv)>3 else 40
SRC={'sb':'full_port','iog':'g_full_port','tn':'t_full_port'}[g]; SH=[(a,('4x3','16x9','16x10','21x9')[a-1]) for a in SHAPES[g]]
names=[os.path.basename(f)[:-4] for f in sorted(glob.glob(f'{H}/play/run/{SRC}/st/leg_*.sav'),key=os.path.getmtime)][::nth]
out=f'{H}/play/run/scroll_{g}'; shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
gray=lambda i:(i[...,0].astype(np.int32)<<16)|(i[...,1].astype(np.int32)<<8)|i[...,2]
def off(a,b,dx,dy,x0,x1,y0=48,y1=188,skip=1):          # share of dots in x0..x1 of picture b that are not those of picture a moved by the step
    w=a.shape[1]; x0=max(x0,-dx,0); x1=min(x1,w-dx,w)
    return 1.0 if x1-x0<4 else float((b[y0:y1:skip,x0:x1:skip]!=a[y0+dy:y1+dy:skip,x0+dx:x1+dx:skip]).mean())
def step(a,b,m):          # the step of the background between two pictures
    best=min((off(a,b,dx,dy,m+16,m+240,skip=5)+.0005*(abs(dx)+abs(dy)),dx,dy) for dx in range(-6,7) for dy in range(-6,7) if not(dx and dy)); return best[1:]
S={}; bad=0; OLD={}
for a,name in SH:
    p=Play(g,f'scroll_{g}_{a}',files=shapefiles(g,a)); os.makedirs(p.d+'/st',exist_ok=True); p.run('',300); seen=moved=top=0
    for n in names:
        for d in ('left','right','up','down'):
            for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{SRC}/st/{n}{x}',p.d+'/st/x'+x)
            p.load('x'); p.run('',30); I=[p.pic(d,1) for _ in range(N)]; V=[gray(i) for i in I]; w=V[0].shape[1]; top=max(top,w); m=(w-256)//2; T=[]; worst=(0,0,'')
            if a==1: OLD[n,d]=[v.astype(np.int32) for v in V]
            O_=[origin(v,o) for v,o in zip(V,OLD[n,d])]; C=[v[:,o:o+256] for v,o in zip(V,O_)]
            for k in range(1,N):
                q=step(C[k-1],C[k],0); T.append(q)
                if q==(0,0): continue
                moved+=1; o=O_[k]; q=(q[0]+O_[k-1]-o,q[1]); c=off(V[k-1],V[k],*q,o+16,o+240)
                if c>.45: continue                       # no clear step: a fade, a scene
                for side,x0,x1 in (('left',0,o),('right',o+256,w)) if m else ():
                    e=off(V[k-1],V[k],*q,x0,x1)-c if x1-x0>=4 else 0
                    if e>worst[0]: worst=(e,k,side)
            S[n,d,a]=T; seen+=1
            if m and worst[0]>.18:
                bad+=1; k=worst[1]; J=I[max(0,k-1):k+2]; W=sum(i.shape[1]+4 for i in J); o=Image.new('RGB',(W,224),(255,0,255)); x=0
                for i in J: o.paste(Image.fromarray(np.ascontiguousarray(i)),(x,0)); x+=i.shape[1]+4
                o.save(f'{out}/{name}_{n}_{d}_{worst[2]}.png'); print(f'{name} {n} {d}: the {worst[2]} margin does not follow, {worst[0]:.0%} more dots than the middle, picture {k}',flush=True)
    if a!=1 and top<=256: sys.exit(f'FAULT {name}: the picture is never wider than 256, nothing was tested')
    p.quit(); print(name,seen,'walks,',moved,'pictures that moved',flush=True)
for (n,d,a),T in S.items():
    if a!=1 and T!=S[n,d,1]:
        k=next(i for i,(x,y) in enumerate(zip(T,S[n,d,1])) if x!=y); bad+=1; print(f'{dict(SH)[a]} {n} {d}: other steps than 4:3 from picture {k+1}: {T[k]} instead of {S[n,d,1][k]}')
print('to look at:',bad,'| strips in',out)
os.makedirs(H+'/checks',exist_ok=True); open(f'{H}/checks/{g}_scroll.txt','w').write(open(f'{H}/play/{g}'+os.environ.get('VARIANT','')+'/VERSION').read().strip()+f'\n{bad} to look at\n')          # pack.py asks for it
