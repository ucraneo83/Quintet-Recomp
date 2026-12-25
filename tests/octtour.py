# where does the runaway loop strike? every map of both games with its music, 10 s each
from tour2 import *
import tour,start,collections
from concurrent.futures import ThreadPoolExecutor
T2=600
def sbw(t,a):
    n,s,i,_,_,x,y=a[:7]; return [(t,'poke',0x1b88,'2800'),(t+3,'poke',0x37c,le(x*16)+le(y*16)+'00'),(t+6,'poke',0x318,'%02x%02x'%(s,n))]
def go(j):
    g,k,M=j
    if g=='sb': ev=[(f,'press',x,n) for f,x,n in start.new_game_inputs() if f<3000]; b=3100
    else: ev,b=intro('iog'); ev=list(ev)
    for q,p in enumerate(M): ev+= sbw(b+q*T2,p) if g=='sb' else warp('iog',b+q*T2,p)
    rc,o,t,d=run(g,f'oct_{g}_{k}','turbo on\n'+script(ev)+f'wait {T2}\nquit\n',timeout=300)
    C=collections.Counter(); intro_=0
    for l in o.splitlines():
        if l.startswith('[oct]'):
            f=int(l.split()[1])/1024000*60.0988; q=int((f-b)//T2)
            if f<b: intro_+=1
            elif 0<=q<len(M): C[q]+=1
    return g,k,rc,intro_,[((M[q][2] if g=='sb' else M[q][0]),n) for q,n in sorted(C.items())],len(M),t
SB=[a for a in json.load(open(H+'/runs/spots.json'))]; IO=places('iog')
J=[('sb',k,SB[k::6]) for k in range(6)]+[('iog',k,IO[k::12]) for k in range(12)]
R=list(ThreadPoolExecutor(6).map(go,J))
for g in ('sb','iog'):
    A=[r for r in R if r[0]==g]; print(g,'exits',[r[2] for r in A],'maps',sum(r[5] for r in A),'long loops before the first map',[r[3] for r in A][:3],'| maps with the long loop:',sorted(sum([r[4] for r in A],[]),key=lambda z:-z[1])[:40],'time %.0f'%max(r[6] for r in A))
