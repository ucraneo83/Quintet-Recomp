"""The whole recorded playthrough once more in a wide picture, filmed where the added sides matter most: text boxes and strong enemies.
usage: run.sh film.py sb|iog|tn [shape 2-4] [first stage] [last stage]       (the recordings of sbplay.py, iogplay.py, tnplay.py: run/<..>full_port/st)
Each stage begins at its saved state and gets the buttons that led to the next one. Pictures, at most four a place and kind, the hero at another spot in each:
run/film_<game>_<shape>/<stage>_<place>_box|boss_<n>.png, and sheets of 20. They have to be LOOKED AT. At the end of a stage the memory is compared with the next
saved state: "elsewhere" means that the recording fell out of step on the way, its pictures are still pictures of the game."""
import sys,glob,shutil
from play import *
from PIL import Image,ImageDraw
g=sys.argv[1]; a=int(sys.argv[2]) if len(sys.argv)>2 else 2; first=sys.argv[3] if len(sys.argv)>3 else None; last=sys.argv[4] if len(sys.argv)>4 else None
SRC=f'{H}/play/run/'+{'sb':'full_port','iog':'g_full_port','tn':'t_full_port'}[g]+'/st/'; out=f'{H}/play/run/film_{g}_{a}'; os.makedirs(out,exist_ok=True)
L=[os.path.basename(f)[:-5] for f in sorted(glob.glob(SRC+'leg_*.json'),key=os.path.getmtime)]; sys.argv=[{'sb':'sbplay.py','iog':'iogplay.py','tn':'tnplay.py'}[g]]
p=Play(g,f'film_{g}_{a}_run',files=shapefiles(g,a),god=True); p.run('',300)
if g=='sb': from sb import SB as C
elif g=='iog': from iog import IOG as C
else: from tn import TN as C
s=C(p)
def place(): return s.scene if g=='iog' else s.map
def boss():
    try:
        if g=='iog': return any(o['hp']>=60 and 0x8a<=o['pc']>>16<0x90 for o in s.actors() if o['a']!=p.w(0x9aa) and o['hp']<0x400 and o['hp']!=255)
        if g=='sb': return any(o['hp']>=60 for o in s.objs() if o['a']!=0x800)
        return any(60<=o.get('hp',0)<0x4000 for o in s.objects())
    except Exception: return False
ROOMS={int(x,16) for x in os.environ.get('ROOMS','').split(',') if x}          # ROOMS=29,55: only fights, only in these places, more pictures of each
K={}; N=0; drift=[]; want=[]          # want: pictures to be taken in the last frame of the next stretch, so that no frame is added
def see(leg):
    see.shot=getattr(see,'shot',-999)
    global N
    if want:
        h=np.frombuffer(p.m,np.uint32,4,44); _,w,hh,pt=map(int,h); i=Image.fromarray(np.ascontiguousarray(p.a[OP:OP+pt*hh].reshape(hh,w,4)[:,:,2::-1]))
        for f in want: i.save(f); N+=1
        see.top=max(getattr(see,'top',0),w)
        want.clear()
    for kind,on in ((('foe',bool(place() in ROOMS and s.foes())),) if ROOMS else (('box',s.boxed()),('boss',boss()))):
        if not on: see.was[kind]=0; continue
        see.was[kind]=see.was.get(kind,0)+1
        if see.was[kind]<2: continue
        k=(place(),kind); spot=(s.px[0]//96 if hasattr(s,'px') else s.pos[0]//6); q=K.setdefault(k,[])
        if not ROOMS and (spot in q or len(q)>=4) or ROOMS and (len(q)>=12 or p.f-see.shot<240): continue
        see.shot=p.f
        q.append(spot); want.append(f'{out}/{leg[4:]}_{k[0]:03x}_{kind}_{len(q)}.png')
i0=L.index('leg_'+first) if first else 1; i1=L.index('leg_'+last) if last else len(L)-1
for j in range(i0,i1+1):
    A=json.load(open(SRC+L[j-1]+'.json')); B=json.load(open(SRC+L[j]+'.json')); n=len(A['hist'])
    if B['hist'][:n-1]!=A['hist'][:-1]: print(L[j],'does not follow',L[j-1],'left out',flush=True); continue
    todo=[x[:] for x in B['hist'][n-1:]]
    if todo and A['hist'] and todo[0][0]==A['hist'][-1][0] and todo[0][0]!='poke': todo[0][1]-=A['hist'][-1][1]
    os.makedirs(p.d+'/st',exist_ok=True)
    for x in ('.sav','.json'): shutil.copy(SRC+L[j-1]+x,p.d+'/st/x'+x)
    p.load('x'); see.was=dict(box=0,boss=0); t=time.time(); f=p.f; was=N
    most=int(os.environ.get('LIMIT','0')) or 10**9          # LIMIT=20000: only the beginning of each stage
    for x in todo:
        if p.f-f>=most: break
        if x[0]=='poke': p.poke(x[1],bytes.fromhex(x[2])); continue
        b,k=x
        while k>0: q=min(k,20); p.run(b,q,shot=bool(want)); k-=q; see(L[j])
    want.clear(); here=(place(),s.pos)
    for x in ('.sav','.json'): shutil.copy(SRC+L[j]+x,p.d+'/st/x'+x)
    p.load('x'); p.hist=[]; there=(place(),s.pos); ok=here==there; drift.append(not ok)
    print(L[j],p.f-f,'pictures of the game,',round(time.time()-t),'s,',N-was,'kept,','in step' if ok else f'elsewhere: {here} instead of {there}',flush=True)
if a!=1 and N and see.top<=256: p.quit(); sys.exit('FAULT: the picture is never wider than 256, nothing was tested')
p.quit(); F=sorted(glob.glob(out+('/*_foe_*.png' if ROOMS else '/*_bo*.png')),key=os.path.getmtime)
for k in range(0,len(F),20):
    I=[Image.open(f) for f in F[k:k+20]]; w=max(i.width for i in I)+4; S=Image.new('RGB',(4*w,5*238),(90,0,90)); D=ImageDraw.Draw(S)
    for m,(f,i) in enumerate(zip(F[k:k+20],I)): S.paste(i,(m%4*w,m//4*238+12)); D.text((m%4*w+2,m//4*238),os.path.basename(f)[:-4],fill='yellow')
    S.save(f'{out}/{"fights" if ROOMS else "sheet"}_{k//20:02d}.png')
print(len(F),'pictures of',len(K),'places and kinds, stages out of step:',sum(drift),'of',len(drift),'|',out)
