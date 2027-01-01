"""Illusion of Gaia in play with a simulated controller: the stick pushed fully at an angle. Does the game get the direction it points in?
usage: run.sh stickrun.py <folder with the program and its data> ... (older builds as they were unpacked, or the build folder)
Needs tools/vpad2.so (tests/vpad.c) and a state of the script player's full run (iogplay.py port)."""
import os,sys,subprocess,shutil
import numpy as np
H=os.path.expanduser('~/quintet'); W=H+'/play/run/stickrun'; ST=H+'/play/run/g_full_port/st/leg_coast.sav'
WANT={0:'right',12:'right',22:'right',34:'right down',45:'right down',56:'right down',68:'down',90:'down',102:'down',124:'left down',146:'left down',158:'left',180:'left',202:'left',214:'left up',236:'left up',248:'up',270:'up',292:'up',304:'right up',326:'right up',338:'right'}
def go(d,angle):
    import math
    r=f'{W}/{os.path.basename(d)}_{angle}'; shutil.rmtree(r,ignore_errors=True); os.makedirs(r+'/saves'); os.makedirs(r+'/dump')
    for x in os.listdir(d):
        if x in('assets','mods','i18n'): os.symlink(d+'/'+x,r+'/'+x)
    shutil.copy(d+'/GaiaSNESRecomp',r); shutil.copy(ST,r+'/saves/save1.sav')
    open(r+'/config.ini','w').write('[GamepadMap]\nEnableGamepad1 = true\n[Controller]\nSourceP1 = 2\n')          # the launcher writes this; the dead zone is the build's own
    open(r+'/s.txt','w').write('turbo on\nwait 30\nloadstate 1\nwait 190\ndump a\nquit\n')          # (the simulated controller begins after 200 queries)
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=r,SNESRECOMP_DUMP_DIR=r+'/dump',LD_PRELOAD=H+'/tools/vpad2.so',VPAD_HOLD='%d,%d'%(round(98*math.cos(math.radians(angle))),round(98*math.sin(math.radians(angle)))))
    subprocess.run(['nice','-n','19','./GaiaSNESRecomp','--no-launcher','--rom',H+'/roms/iog_us.sfc','--script','s.txt'],cwd=r,env=e,stdout=open(r+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=60)
    m=np.fromfile(r+'/dump/a.wram.bin',np.uint8); k=int(m[0x656])|int(m[0x657])<<8          # the directions the game sees
    return ' '.join(n for n,b in (('right',0x100),('left',0x200),('down',0x400),('up',0x800)) if k&b) or 'nothing'
if __name__=='__main__':
    bad=0
    for d in sys.argv[1:]:
        d=os.path.expanduser(d); R={a:go(d,a) for a in WANT}; b={a:R[a] for a in WANT if R[a]!=WANT[a]}; print(d.replace(H,'~'),'| all as pointed' if not b else '| wrong: %s'%b,flush=True); bad+=len(b)
    print('ok' if not bad else 'FAILED'); sys.exit(bad>0)
