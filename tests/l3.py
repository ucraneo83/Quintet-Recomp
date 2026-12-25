import sbst
from sbst import *
for v,e in (('old',OLD),('new',NEW)):
    pp.EXE=e; f=dict(ST); f['config.ini']=cfg(25); rc,out,tm,d=pp.port('l3_'+v,'wait 30\nloadstate 2\nwait 400\ndump a\nquit\n',files=f,env={'LD_PRELOAD':H+'/tools/vpad3.so','VPAD_L3':'1'},timeout=50)
    print(v,'exit',rc,'| Select+L3 opened the settings menu:','game menu OPEN' in out,'| Start closed it:','game menu CLOSED' in out)
