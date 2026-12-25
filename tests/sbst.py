# Soul Blazer in play, simulated stick held at a given deflection (percent): does the hero walk? old build against new
import sys,os,shutil,glob,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
import port as pp
from start import new_game_inputs
A='/tmp/quintet-work/'; H=pp.H; NEW=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'; OLD=H+'/old/sb_rc11'
def script(L):
    o=[];t=0
    for f,b,n in L: o+=[f'wait {f-t}',f'press {b} {n}']; t=f
    return '\n'.join(o)
S0=H+'/runs/sbst_seed'
if not os.path.exists(S0+'/ok'):
    pp.EXE=NEW; rc,out,tm,d=pp.port('sbst_seed',"turbo on\n"+script(new_game_inputs())+'\nturbo off\nwait 60\nsavestate 2\nwait 30\ndump a\nquit\n',timeout=100); print('seed',rc,round(tm)); print([os.path.relpath(x,d) for x in glob.glob(d+'/app/**/*',recursive=True) if 'mods' not in x and 'assets' not in x]); open(S0+'/ok','w')
ST={os.path.relpath(x,S0+'/app'):open(x,'rb').read() for x in glob.glob(S0+'/app/saves/**/*',recursive=True) if os.path.isfile(x)}
cfg=lambda dz:f'[GamepadMap]\nEnableGamepad1 = true\nGamepadDeadzone = {round(dz*327.67)}\n[Controller]\nSourceP1 = 2\n'
CASES={ # name: launcher value, in-game menu file, stick percent, should walk
 'launcher 25, stick 20':(25,None,20,0),'launcher 25, stick 30':(25,None,30,1),
 'launcher changed to 20 after 40 in the game menu, stick 30':(20,'deadzone=40\ndzbase=25\n',30,1),
 'launcher 20, then 40 in the game menu, stick 30':(20,'deadzone=40\ndzbase=20\n',30,0),
 'old 10 left in the game menu, stick 15':(25,'deadzone=10\n',15,0),
 'older 35 in the game menu, stick 30':(25,'deadzone=35\n',30,0)}
def one(j):
    v,c=j; lz,ini,st,want=CASES[c]; f=dict(ST); f['config.ini']=cfg(lz)
    if ini: f['sb_menu.ini']=ini
    name='sbst_%s_%d'%(v,list(CASES).index(c)); exe=OLD if v=='old' else NEW
    d=f'{H}/runs/{name}'; rc,out,tm,d=P[v].port(name,'wait 30\nloadstate 2\nwait 100\ndump a\nwait 40\ndump b\nquit\n',files=f,env={'LD_PRELOAD':H+'/tools/vpad2.so','VPAD_HOLD':f'0,{st}'},timeout=60)
    a,b=[np.fromfile(f'{d}/dump/{t}.wram.bin',np.uint8) for t in 'ab']; p=lambda m:(int(m[0x378])|int(m[0x379])<<8,int(m[0x37a])|int(m[0x37b])<<8); q=lambda m:[int(m[k])|int(m[k+1])<<8 for k in range(0x800,0x840,2)]
    ch=[(hex(0x800+2*i),x,y) for i,(x,y) in enumerate(zip(q(a),q(b))) if x!=y]
    walk=p(b)!=(7,6); return v,c,rc,p(b),'walks' if walk else 'stands','ok' if walk==bool(want) else 'WRONG','pad' if 'attached' in out else 'NO PAD'
if __name__=='__main__':
    import importlib.util
    def mod(e):
        s=importlib.util.spec_from_file_location('p'+str(len(e)),A+'an/port.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m.EXE=e; return m
    P={'old':mod(OLD),'new':mod(NEW)}
    with T(4) as t:
        for r in t.map(one,[(v,c) for v in ('old','new') for c in CASES]): print(*r,sep=' | ')
