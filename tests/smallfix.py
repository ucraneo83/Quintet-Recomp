# tests for the smaller audit faults. usage: smallfix.py <game sb|iog|tn> <program> <tag>
import os,sys,subprocess,time,signal,shutil,fcntl,glob,zlib
H=os.path.expanduser('~/quintet/'); g,exe,tag=sys.argv[1],os.path.expanduser(sys.argv[2]),sys.argv[3]
bd,ex,rom,zp={'sb':('soulblazerecomp','SoulBlazerSNESRecomp','sb_us.sfc','sb.zip'),'iog':('babel','GaiaSNESRecomp','iog_us.sfc','iog.zip'),'tn':('tnrecomp','TerranigmaSNESRecomp','tn_eu.sfc','tn.zip')}[g]
Z='/tmp/quintet-work/ziproms/'
def app(name):
    d=f'{H}runs/small_{g}_{tag}_{name}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(b+'/saves')
    for x in ('assets','mods','i18n'):
        if os.path.isdir(f'{H}{bd}/build-rc/{x}'): shutil.copytree(f'{H}{bd}/build-rc/{x}',f'{b}/{x}')
    shutil.copy(exe,b+'/'+ex); return d,b
env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software'); env.pop('DISPLAY',None)
# 1. a full output pipe: the game ends on a quit signal, and the pipe we gave it is still a blocking one for us
d,b=app('pipe'); r,w=os.pipe(); keep=os.dup(w); os.set_blocking(w,False)
try:
    while 1: os.write(w,b'x'*4096)
except BlockingIOError: pass
os.set_blocking(w,True); p=subprocess.Popen([b+'/'+ex,'--no-launcher','--rom',H+'roms/'+rom],cwd=b,env=dict(env,HOME=d),stdout=w,stderr=w); os.close(w); time.sleep(5); t=time.time(); p.send_signal(signal.SIGTERM)
try: rc=p.wait(12); res='ended after %.1f s, code %s'%(time.time()-t,rc)
except subprocess.TimeoutExpired: p.kill(); p.wait(); res='HANGS'
nb=bool(fcntl.fcntl(keep,fcntl.F_GETFL)&os.O_NONBLOCK); S=sorted(os.listdir(b+'/saves'))
print(g,tag,'full pipe:',res,'| our end of the pipe was switched to non-blocking:',nb,'| save files:',[(x,os.path.getsize(b+'/saves/'+x)) for x in S]); os.close(r); os.close(keep)
# 2. a zip named .sfc
d,b=app('zip'); shutil.copy(Z+zp,d+'/renamed.sfc'); open(d+'/s.txt','w').write('wait 300\nquit\n')
try: rc=subprocess.run([b+'/'+ex,'--no-launcher','--rom',d+'/renamed.sfc','--script',d+'/s.txt'],cwd=b,env=dict(env,HOME=d),stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=90).returncode
except subprocess.TimeoutExpired: rc='TIMEOUT'
L=open(d+'/log.txt',errors='replace').read().splitlines(); print(g,tag,'zip named .sfc: exit',rc,'|',[l[-60:] for l in L if 'rom loaded' in l or 'first frame' in l or 'not ' in l.lower() and 'rom' in l.lower()][:3],'| real ROM size',os.path.getsize(H+'roms/'+rom))
