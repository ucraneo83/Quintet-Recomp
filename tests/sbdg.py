# Soul Blazer in play: the stick pushed fully, but not exactly straight. Where does the hero go?
import sbst
from sbst import *
C={'up, 30 degrees to the right':('50,-87','up'),'up, 30 degrees to the left':('-50,-87','up'),'right, 30 degrees down':('87,50','right'),'down, 30 degrees to the left':('-50,87','down'),'left, exact':('-100,0','left')}
def one(j):
    v,c=j; f=dict(ST); f['config.ini']=cfg(25); i=list(C).index(c); st,want=C[c]
    rc,out,tm,d=P[v].port(f'sbdg_{v}_{i}','wait 30\nloadstate 2\nwait 70\ndump a\nquit\n',files=f,env={'LD_PRELOAD':H+'/tools/vpad2.so','VPAD_HOLD':st},timeout=60)
    m=np.fromfile(f'{d}/dump/a.wram.bin',np.uint8); w=lambda a:int(m[a])|int(m[a+1])<<8; x,y=w(0x374),w(0x376); ox,oy=S
    dx,dy=x-ox,y-oy; go='stands' if not(dx or dy) else ('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up'); return v,c,rc,(dx,dy),go,'ok' if go==want else 'WRONG'
if __name__=='__main__':
    import importlib.util
    def mod(e):
        s=importlib.util.spec_from_file_location('q'+str(len(e)),A+'an/port.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m.EXE=e; return m
    P={'old':mod(OLD),'new':mod(NEW)}
    f=dict(ST); f['config.ini']=cfg(25); rc,out,tm,d=P['new'].port('sbdg_ref','wait 30\nloadstate 2\nwait 5\ndump a\nquit\n',files=f,timeout=60); m=np.fromfile(d+'/dump/a.wram.bin',np.uint8); S=(int(m[0x374])|int(m[0x375])<<8,int(m[0x376])|int(m[0x377])<<8); print('start',S)
    with T(4) as t:
        for r in t.map(one,[(v,c) for v in ('old','new') for c in C]): print(*r,sep=' | ',flush=True)
