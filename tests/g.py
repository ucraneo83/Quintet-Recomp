# generic: run any of the snesrecomp ports headless with a script
from port import *
from retro import Retro,BUTTONS
OUT='/tmp/quintet-work/an/'
G={'sb':('soulblazerecomp/build','SoulBlazerSNESRecomp','sb_us.sfc'),'iog':('babel/build','GaiaSNESRecomp','iog_us.sfc'),'tn':('tnrecomp/build','TerranigmaSNESRecomp','tn_eu.sfc')}
def run(g,name,script,timeout=200,env=None,files=None,args=(),nomods=False):
    bd,ex,rom=G[g]; bd=f'{H}/{bd}'; d=f'{H}/runs/{name}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(d+'/dump'); os.makedirs(b+'/saves')
    shutil.copy(f'{bd}/{ex}',b)
    for x in os.listdir(bd):
        if os.path.isdir(f'{bd}/{x}') and x not in('CMakeFiles','snesrecomp_rom_identity','saves','_deps'): shutil.copytree(f'{bd}/{x}',f'{b}/{x}',symlinks=True)
    if nomods: shutil.rmtree(b+'/mods',ignore_errors=True)
    for k,v in (files or {}).items():
        os.makedirs(os.path.dirname(b+'/'+k),exist_ok=True); open(b+'/'+k,'wb').write(v if isinstance(v,bytes) else v.encode())
    open(d+'/s.txt','w').write(script)
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SNESRECOMP_DUMP_DIR=d+'/dump',HOME=d,**{k:v.replace('@',d) for k,v in (env or {}).items()}); e.pop('DISPLAY',None)
    t=time.time(); lg=open(d+'/log.txt','w')
    try: rc=subprocess.run(['nice','-n','10',b+'/'+ex,'--no-launcher','--rom',f'{H}/roms/{rom}','--script',d+'/s.txt',*args],cwd=b,env=e,stdout=lg,stderr=subprocess.STDOUT,timeout=timeout).returncode
    except subprocess.TimeoutExpired: rc='TIMEOUT'
    lg.close(); return rc,open(d+'/log.txt',errors='replace').read(),time.time()-t,d
def emu(g):
    os.makedirs(H+'/runs/s9x_'+g,exist_ok=True); return Retro(CORE,f'{H}/roms/{G[g][2]}',H+'/runs/s9x_'+g)
def wr(d,t): return np.fromfile(f'{d}/dump/{t}.wram.bin',np.uint8)
