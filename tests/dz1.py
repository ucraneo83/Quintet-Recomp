# a stored 10 % dead zone: what does each launcher show and keep? real launcher, simulated controller
import os,sys,shutil,subprocess,glob,re
from concurrent.futures import ThreadPoolExecutor as T
H=os.path.expanduser('~/quintet'); G={'sb':('soulblazerecomp','SoulBlazerSNESRecomp'),'tn':('tnrecomp','TerranigmaSNESRecomp'),'iog':('babel','GaiaSNESRecomp')}
GUID=None
def run(d,g,exe,script,n):
    bd,ex=G[g]; b=d+'/app'
    if exe: shutil.copy(exe,b+'/'+ex)
    e=dict(os.environ); e.pop('DISPLAY',None); e.pop('WAYLAND_DISPLAY',None); e.update(SDL_VIDEODRIVER='offscreen',SDL_AUDIODRIVER='dummy',HOME=d,LD_PRELOAD=H+'/tools/vpad.so',LNG_TEST_HIDDEN='1',LNG_SCRIPT=script)
    try: rc=subprocess.run([b+'/'+ex],cwd=b,env=e,stdout=open(f'{d}/log{n}.txt','w'),stderr=subprocess.STDOUT,timeout=150).returncode
    except subprocess.TimeoutExpired: rc='TIMEOUT'
    v=re.findall(r'\[vpad\].*',open(f'{d}/log{n}.txt',errors='replace').read()); return rc,v[:1]
def dzs(d): return [l.strip() for f in glob.glob(d+'/app/**/*.ini',recursive=True) for l in open(f,errors='replace') if 'eadzone' in l or l.startswith('[Controller')]
def mk(tag,g):
    d=f'{H}/runs/dz_{g}_{tag}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/app/saves')
    for x in ('assets','mods','i18n'):
        s=f'{H}/{G[g][0]}/build-rc/{x}'
        if os.path.isdir(s): shutil.copytree(s,f'{d}/app/{x}')
    return d
def shot(d,n): return f'wait:40;view:controller;wait:20;shot:{d}/{n}.png;quit'
if __name__=='__main__':
    def one(g):
        d=mk('fresh',g); r=run(d,g,f'{H}/{G[g][0]}/build-rc/{G[g][1]}',shot(d,'new'),1); shutil.copy(d+'/new.png',f'/tmp/quintet-work/an/dz_{g}.png'); return g,r,dzs(d)
    with T(3) as p:
        for x in p.map(one,G): print(*x)
