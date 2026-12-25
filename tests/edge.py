# edge.py <tag> <exe> <maps|all> [k/K]: moves the hero along the left and right map border and measures the picture
from boss_lib import *
from tour import SP,script,setini
import re,port as pp
from concurrent.futures import ThreadPoolExecutor
def ppm(p):
    b=open(p,'rb').read(); m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s',b); return np.frombuffer(b[m.end():],np.uint8).reshape(int(m[2]),int(m[1]),3)
def go(a,tag,side):
    n,s,i,mapw,_,x,y=a[:7]
    CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto',"WindowSize = "+os.environ.get("SZ","1280x800")).replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read()
    X=[*range(180,24,-4),*range(24,180,4)]
    if side=='right': X=[mapw-q-32 for q in X]
    L='turbo on\nloadstate 1\n'+script([(10,'poke',0x1b88,'28002800',1),(13,'poke',0x37c,le(X[0]//16*16)+le(y*16)+'00',1),(16,'poke',0x318,'%02x%02x'%(s,n),1)],2)+f'wait 240\npokefor 800 {le(X[0])} 30\nwait 5\nturbo off\n'
    L+=''.join(f'poke 800 {le(q)}\n' for q in X)+'wait 4\nquit\n'
    name=f'{tag}_{i:02x}{side[0]}'; rc,o,t_,d=pp.port(name,L,files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,0)},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},timeout=170)
    ps=sorted(glob.glob(d+'/dump/*.ppm'))[-2*len(X)-4:-4]; F=np.array([ppm(p) for p in ps]); shutil.rmtree(d+'/dump'); (os.environ.get("NOSAVE") or np.savez_compressed(f"{H}/runs/{name}.npz",f=F)); return i,side,rc,F
def sel(arg): return [a for a in SP if a[3]>256 and (arg=='all' or a[2] in [int(q,16) for q in arg.split(',')])]
if __name__=='__main__':
    tag=sys.argv[1]; pp.EXE=sys.argv[2]; J=[(a,sd) for a in sel(sys.argv[3]) for sd in ('left','right')]
    with ThreadPoolExecutor(5) as p:
        for i,side,rc,F in p.map(lambda j:go(j[0],tag,j[1]),J):
            # how much the outermost 40 columns change from one picture to the next
            e=F[:,50:216,:40] if side=='left' else F[:,50:216,-40:]; ch=[(np.abs(e[k].astype(int)-e[k+1]).max(2)>16).mean()*100 for k in range(len(e)-1)]
            print(f'{i:02x} {side} rc{rc} {F.shape}',' '.join('%.0f'%c for c in ch[::2]),flush=True)
