"""Every picture shape together with the other options, at many places of the played game: 4:3 original, 16:9, 16:10, 21:9.
usage: T=300 run.sh shapes.py sb|iog|tn [every n-th state] [options]      options: lines for the menu's file, e.g. flash=1,flashmax=1
From each state a playthrough kept, the same buttons in every shape. Checked: the game's own memory stays the same whatever the shape; the 4:3 picture
is a part of the wide one, its middle but for a room's end where the view stops (origin() in play.py), but for what the port moves (status lines, drawn in the top 40 and bottom 32 rows). Both only point at places to look at:
the pictures side by side are in run/shapes_<game>/sheet_*.png and have to be LOOKED AT.
The edges, after every change that reaches a build: edges_*.png shows the left and right side of the widest and of the 16:9 picture, twice as large, at six
moments of the walk. The thin line is the edge of the original picture. Look for colours (fades, colour effects and windows that stop at the line), figures
(appearing late, cut in half, on the wrong side) and background (missing or wrong columns, layers that end at the line or stand still)."""
import sys,glob,shutil
from play import *
from PIL import Image,ImageDraw
g=sys.argv[1]; step=int(sys.argv[2]) if len(sys.argv)>2 else 3; opt=sys.argv[3].replace(',','\n')+'\n' if len(sys.argv)>3 else ''; SH=[(a,('4:3','16:9','16:10','21:9')[a-1]) for a in SHAPES[g]]
SRC={'sb':'full_port','iog':'g_full_port','tn':'t_full_port'}[g]; WALK=[('',30),('left',24),('right',40),('down',24),('up',24),('',4)]
names=[os.path.basename(f)[:-4] for f in sorted(glob.glob(f'{H}/play/run/{SRC}/st/leg_*.sav'),key=os.path.getmtime)][::step]; R={}; E={}
for a,name in SH:
    p=Play(g,f'shapes_{g}_{a}',files=shapefiles(g,a,opt)); os.makedirs(p.d+'/st',exist_ok=True); p.run('',300)
    for n in names:
        for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{SRC}/st/{n}{x}',p.d+'/st/x'+x)
        p.load('x')
        E[n,a]=[p.pic(b,k) for b,k in WALK]; R[n,a]=(E[n,a][-1],bytes(p.ram))
    p.quit(); print(name,'width',R[names[0],a][0].shape[1],len(names),'places',flush=True)
out=f'{H}/play/run/shapes_{g}'; os.makedirs(out,exist_ok=True); bad=0; rows=[]
for n in names:
    base,mem=R[n,1]; line=[]
    for a,name in SH:
        i,m=R[n,a]; w=i.shape[1]; o=origin(i,base); c=i[:,o:o+256]; d=int((np.abs(c.astype(int)-base).max(2)>8)[40:192].sum()) if base.shape[1]==256 else -1; q=sum(x!=y for x,y in zip(m,mem))
        line.append((name,d,q)); bad+=d>0 or q>0
    rows.append(n); print(n,' '.join(f'{x}: dots {d}, bytes {q}' for x,d,q in line[1:]),flush=True)
W=sum(R[names[0],a][0].shape[1]+6 for a,_ in SH)
for k in range(0,len(rows),6):
    S=Image.new('RGB',(W,6*238),(90,0,90)); D=ImageDraw.Draw(S)
    for y,n in enumerate(rows[k:k+6]):
        x=0
        for a,_ in SH: i=R[n,a][0]; S.paste(Image.fromarray(np.ascontiguousarray(i)),(x,y*238+12)); x+=i.shape[1]+6
        D.text((2,y*238),n,fill='yellow')
    S.save(f'{out}/sheet_{k//6}.png')
def edge(i,old):          # both sides with 24 columns more, a line where the original picture begins and ends
    w=i.shape[1]; m=(w-256)//2; o=origin(i,old); i=np.array(i); i[:,min(o,w-1)]=(255,0,255); i[:,min(o+255,w-1)]=(255,0,255); l=i[:,:m+24]; r=i[:,-(m+24):]; return np.concatenate([l,np.zeros((i.shape[0],3,3),np.uint8),r],1)
for a in sorted({SH[-1][0],2},reverse=True):
    for k in range(0,len(rows),3):
        T=[(n,[edge(i,b) for i,b in zip(E[n,a],E[n,1])]) for n in rows[k:k+3]]; w=T[0][1][0].shape[1]+5; S=Image.new('RGB',(w*len(WALK),len(T)*236),(90,0,90)); D=ImageDraw.Draw(S)
        for y,(n,e) in enumerate(T):
            D.text((2,y*236),n+'   '+dict(SH)[a],fill='yellow')
            for x,i in enumerate(e): S.paste(Image.fromarray(np.ascontiguousarray(i)),(x*w,y*236+11))
        S.resize((S.width*2,S.height*2),0).save(f"{out}/edges_{dict(SH)[a].replace(':','x')}_{k//3}.png")
print('pictures in',out,'| places to look at first:',bad)
os.makedirs(H+'/checks',exist_ok=True); open(f'{H}/checks/{g}_shapes.txt','w').write(open(f'{H}/play/{g}'+os.environ.get('VARIANT','')+'/VERSION').read().strip()+f'\n{bad} to look at\n')          # pack.py asks for it
