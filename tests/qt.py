# the shared settings menu in the three games: open it, press its buttons, photograph pages and game
import os,sys,re,glob,shutil,subprocess
import numpy as np
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image
H=os.path.expanduser('~/quintet'); A='/tmp/quintet-work/'
G={'sb':('soulblazerecomp','SoulBlazerSNESRecomp','sb_us'),'iog':('babel','GaiaSNESRecomp','iog_us'),'tn':('tnrecomp','TerranigmaSNESRecomp','tn_eu')}
CFG='[General]\nSkipLauncher = 1\n[Graphics]\nOutputMethod = %s\nRenderer = %s\nWidescreen = 1\nWindowScale = 3\nVSync = 0\n[Sound]\nVolume = 100\n[GamepadMap]\nEnableGamepad1 = true\nGamepadDeadzone = 13107\nControls = DpadUp, DpadDown, DpadLeft, DpadRight, Back, Start, B, A, Y, X, Lb, Rb\n[Controller]\nSourceP1 = 2\n'
def run(g,tag,script,files=None,env=None,gl=1,timeout=100,keep=None,cfg=None):
    bd,ex,rom=G[g]; d=f'{H}/runs/qt_{g}_{tag}'; b=d+'/app'
    if not keep:
        shutil.rmtree(d,ignore_errors=True); os.makedirs(b+'/saves')
        for x in ('assets','mods','i18n'):
            s=f'{H}/{bd}/build-rc/{x}'
            if os.path.isdir(s): shutil.copytree(s,f'{b}/{x}')
        open(b+'/config.ini','w').write(cfg or CFG%(('OpenGL','opengl') if gl else ('SDL','software')))
        for k,v in (files or {}).items(): os.makedirs(os.path.dirname(b+'/'+k),exist_ok=True); open(b+'/'+k,'wb').write(v if isinstance(v,bytes) else v.encode())
        subprocess.run(['cp','-l',(env or {}).get('OLDEXE') or f'{H}/{bd}/build-rc/{ex}',b+'/'+ex],check=True)
    for x in ('dump','win'): shutil.rmtree(f'{d}/{x}',ignore_errors=True); os.makedirs(f'{d}/{x}')
    if g=='iog': script=script.replace('loadstate 2','loadstate 1')   # Gaia's script knows one slot
    open(d+'/s.txt','w').write(script)
    e=dict(os.environ,SDL_VIDEODRIVER='offscreen' if gl else 'dummy',SDL_AUDIODRIVER='dummy',SNESRECOMP_DUMP_DIR=d+'/dump',HOME=d,LD_PRELOAD=f'{H}/tools/vpad.so:{H}/tools/vgrab.so',VGRAB_DIR=d+'/win'); e.update(env or {}); e.pop('DISPLAY',None); e.pop('WAYLAND_DISPLAY',None)
    try: rc=subprocess.run(['nice','-n','5',b+'/'+ex,'--no-launcher','--rom',f'{H}/roms/{rom}.sfc','--script',d+'/s.txt'],cwd=b,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=timeout).returncode
    except subprocess.TimeoutExpired: rc='TIMEOUT'
    return rc,d,open(d+'/log.txt',errors='replace').read()
def seed(g):
    f=f'{H}/runs/qseed_{g}'
    if not glob.glob(f+'/save*.sav'):
        s=open(A+f'win/run/{g}.txt').read().replace('\nquit','\nturbo off\nwait 5\nsavestate 2\nwait 40\nquit'); rc,d,o=run(g,'seed',s,gl=0,timeout=280); os.makedirs(f,exist_ok=True)
        for x in glob.glob(d+'/app/saves/save[12].sav'): shutil.copy(x,f)
        print('seed',g,rc,os.listdir(f))
    return {'saves/'+x:open(f+'/'+x,'rb').read() for x in os.listdir(f)}
def panels(d): return [Image.open(x) for x in sorted(glob.glob(d+'/dump/menu_*.ppm'))]
def conf(d,k): return re.findall(rf'^{k} = (.*)$',open(d+'/app/config.ini').read(),re.M)
def ini(d,g): p=d+'/app/'+('sb_menu.ini' if g=='sb' else 'menu.ini'); return open(p).read().replace('\n',' ') if os.path.exists(p) else 'none'
LOAD='wait 30\nloadstate 2\nwait %d\ndump a\nquit\n'
if __name__=='__main__':
    # every page once
    S={'sb':'s'+'A.s'+'DDDDDDDA.sB.B'+'DA.sB'+'DA.sA.sDA.sB'+'DDA.s'+'DA.sBUA.sBB'+'DA.s',
       'iog':'s'+'A.s'+'DDDDDDDA.sB.B'+'DA.sB'+'DA.sA.sDA.sB'+'DDA.s'+'DA.sBUA.sBB'+'DA.s'+'DDDDDDDDDDD.s','tn':'s'+'A.s'+'DDDDDDDA.sB.B'+'DA.sB'+'DA.sA.sDA.sB'+'DDA.s'+'DA.sBUA.sBB'+'DA.s'}
    def go(g): f=seed(g); return g,run(g,'pages',LOAD%200,files=f,env={'QM_OPEN':'90','QM_SCRIPT':S[g],'VGRAB':'40'})
    with T(3) as p: R=list(p.map(go,G))
    rows=[]
    for g,(rc,d,o) in R: P=panels(d); rows.append(P); print(g,'exit',rc,'opened','game menu OPEN' in o,'closed','game menu CLOSED' in o,'pages',len(P),'window pictures',len(glob.glob(d+'/win/*')),conf(d,'SourceP1'),ini(d,g))
    n=max(map(len,rows)); o=Image.new('RGB',(n*256,len(rows)*224))
    for y,P in enumerate(rows):
        for x,i in enumerate(P): o.paste(i,(x*256,y*224))
    o.save(A+'an/qt_pages.png')
