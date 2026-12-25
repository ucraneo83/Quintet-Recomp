from port import *
import port as pp, start
from tour import script
from concurrent.futures import ThreadPoolExecutor
T=list(range(300,3300,100)); ev=sorted([(f,'press',x,n) for f,x,n in start.new_game_inputs() if f<3300]); X=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'; pp.EXE=X
def dumps(inputs):
    ev2=[]; free=0
    I=[(f,f+n+1) for f,_,_,n in inputs]
    for t in T:
        while any(a<=t<=b for a,b in I): t+=1
        ev2.append((t,'dump',f'k{t}'))
    return sorted(inputs+ev2)
def go(j):
    n,e,inp=j; E=dumps(inp); rc,o,t,d=pp.port('icmp_'+n,'turbo on\n'+script(E)+'quit\n',env=e,timeout=170)
    return n,rc,{x[2]:(open(f'{d}/dump/{x[2]}.fb.bgrx','rb').read(),open(f'{d}/dump/{x[2]}.wram.bin','rb').read()) for x in E if x[1]=='dump' and os.path.exists(f'{d}/dump/{x[2]}.fb.bgrx')}
old={'SNESRECOMP_SPC_OCTAVE_LOOP':'1'}
R=dict((n,(rc,D)) for n,rc,D in ThreadPoolExecutor(4).map(go,[('told',old,[]),('tnew',{},[]),('gold',old,ev),('gnew',{},ev)]))
for a,b,w in (('told','tnew','title left alone'),('gold','gnew','new game')):
    A,B=R[a][1],R[b][1]; print(w,'exit',R[a][0],R[b][0],'moments',len(A),'pictures identical',sum(A[k][0]==B[k][0] for k in A),'memory bytes that differ, max',max(sum(x!=y for x,y in zip(A[k][1],B[k][1])) for k in A),[ (k,sum(x!=y for x,y in zip(A[k][1],B[k][1]))) for k in A if A[k][0]!=B[k][0]][:8])
