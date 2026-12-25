# what the sound program does after the hero has left: notes per second, commands from the game, in a given build
import sys,json,os,collections
from start import *
import port as pp
from q6 import seq
pp.EXE=sys.argv[1]; tag=sys.argv[2]
CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
T0=7400; ev=[(f,x,n) for f,x,n in new_game_inputs() if f<T0-60]+[(T0+f,x,n) for f,x,n in seq(655)]
o=['turbo on'];c=0
for f,x,n in sorted(ev):
    if f>c: o.append(f'wait {f-c}'); c=f
    o.append(f'press {x} {n}'); c=f+n+1
o+=[f'wait {T0+int(sys.argv[3])-c}','quit']
rc,out,t,d=pp.port('q10'+tag,'\n'.join(o)+'\n',env={'SNESRECOMP_DSP_LOG':'1','SNESRECOMP_PORT_LOG':'1'},files={'config.ini':CFG},timeout=400)
L=[l.split() for l in out.splitlines() if l.startswith('[pl]')]; print(tag,'exit',rc,'%.0fs'%t,'lines',len(L),collections.Counter(l[1] for l in L).most_common(8))
K=[(int(l[3])/1024000,l[2]) for l in L if l[1]=='SE' and l[4]=='4C' and int(l[2],16)]; end=max(int(l[3]) for l in L if l[1] in('SE','SD'))/1024000
print('sound clock at the end %.1f s'%end,'expected %.1f'%((T0+int(sys.argv[3]))/60.0988)); s0=int((T0+900)/60.0988)
print('notes per second from',s0,':',[sum(1 for x,_ in K if s<=x<s+1) for s in range(s0,int(end)+1)])
