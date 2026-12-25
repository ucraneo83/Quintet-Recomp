# writes the test scripts for the finished packages (all three games, Windows and Linux)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from q6 import seq
from start import new_game_inputs
S=os.path.dirname(os.path.abspath(__file__))+'/../t10/'; os.makedirs(S,exist_ok=True)
def mk(ev,sh):
    o=['turbo on'];c=0
    for f,k,x,n in sorted([(f,0,x,n) for f,x,n in ev]+[(f,1,t,0) for f,t in sh]):
        if f>c: o.append(f'wait {f-c}'); c=f
        if k: o.append(f'dump {x}')
        else: o.append(f'press {x} {n}'); c=f+n+1
    return '\n'.join(o)+'\nquit\n'
T0=7400; ev=[(f,x,n) for f,x,n in new_game_inputs() if f<T0-60]+[(T0+f,x,n) for f,x,n in seq(655)]
ev+=[(T0+1500,'start',5)]; t=T0+3200; ev+=[(t,'start',5)]+[(t+90+40*i,'b',5) for i in range(6)]          # title -> first record -> play
open(S+'rest.txt','w',newline='\n').write(mk(ev,[(T0+640,'ask'),(T0+1150,'gone'),(T0+1490,'tune'),(T0+3100,'title'),(t+60,'pick'),(t+500,'again')]))
open(S+'menu.txt','w',newline='\n').write(mk([(1100,'start',5),(1260,'down',5)],[(1400,'menu')]))
