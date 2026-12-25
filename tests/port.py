# helpers: run the port with a script; run snes9x; read dumps; contact sheets
import os,sys,subprocess,time,glob,json,shutil
sys.path.insert(0,os.path.expanduser('~/ff4/test'))
import numpy as np, zlib, struct
H=os.path.expanduser('~/quintet'); EXE=H+'/soulblazerecomp/build/SoulBlazerSNESRecomp'; ROM=H+'/roms/sb_us.sfc'
CORE='/usr/lib/x86_64-linux-gnu/libretro/snes9x_libretro.so'
def port(name,script,ini=None,timeout=100,env=None,srm=None):
    d=f'{H}/runs/{name}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/dump')
    b=d+'/app'; os.makedirs(b); shutil.copy(EXE,b); os.symlink(H+'/soulblazerecomp/build/assets',b+'/assets'); shutil.copytree(H+'/soulblazerecomp/build/mods',b+'/mods')
    if srm: os.makedirs(b+'/saves'); open(b+'/saves/save.srm','wb').write(srm)
    open(d+'/s.txt','w').write(script)
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SNESRECOMP_DUMP_DIR=d+'/dump',**(env or {}))
    e.pop('DISPLAY',None)
    t=time.time()
    try:
        r=subprocess.run([b+'/'+os.path.basename(EXE),'--no-launcher','--rom',ROM,'--script',d+'/s.txt'],cwd=b,env=e,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout,text=True,errors='replace'); rc,out=r.returncode,r.stdout
    except subprocess.TimeoutExpired as x: rc,out='TIMEOUT',(x.stdout or b'').decode(errors='replace') if isinstance(x.stdout,bytes) else (x.stdout or '')
    open(d+'/log.txt','w').write(out); return rc,out,time.time()-t,d
def png(path,a):
    h,w,_=a.shape; raw=b''.join(b'\0'+a[y].tobytes() for y in range(h))
    c=lambda t,b:struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw,6))+c(b'IEND',b''))
def pfb(d,tag):
    a=np.fromfile(f'{d}/dump/{tag}.fb.bgrx',np.uint8); h=a.size//1024
    return a.reshape(h,256,4)[:,:,2::-1]
def rfb(e):
    w,h,p=e.rgb(); a=np.frombuffer(p,np.uint8).reshape(h,w,3); return a
def sheet(rows,path,scale=1):
    H_=[max(x.shape[0] for x in r) for r in rows]; W=max(sum(x.shape[1]+4 for x in r) for r in rows)
    o=np.full((sum(H_)+4*len(rows),W,3),90,np.uint8); y=0
    for r,h in zip(rows,H_):
        x=0
        for im in r: o[y:y+im.shape[0],x:x+im.shape[1]]=im; x+=im.shape[1]+4
        y+=h+4
    if scale!=1: o=o[::int(1/scale),::int(1/scale)] if scale<1 else o.repeat(scale,0).repeat(scale,1)
    png(path,np.ascontiguousarray(o))
_old=port
def port(name,script,timeout=100,env=None,files=None,srm=None):
    d=f'{H}/runs/{name}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(d+'/dump'); os.makedirs(b+'/saves')
    shutil.copy(EXE,b); os.symlink(H+'/soulblazerecomp/build/assets',b+'/assets'); shutil.copytree(H+'/soulblazerecomp/build/mods',b+'/mods')
    for k,v in (files or {}).items():
        os.makedirs(os.path.dirname(b+'/'+k),exist_ok=True); open(b+'/'+k,'wb').write(v if isinstance(v,bytes) else v.encode())
    open(d+'/s.txt','w').write(script)
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SNESRECOMP_DUMP_DIR=d+'/dump',**{k:v.replace('@',d) for k,v in (env or {}).items()}); e.pop('DISPLAY',None)
    t=time.time(); lg=open(d+'/log.txt','w')
    try: rc=subprocess.run(['nice','-n',os.environ.get('NICE','19'),b+'/'+os.path.basename(EXE),'--no-launcher','--rom',ROM,'--script',d+'/s.txt'],cwd=b,env=e,stdout=lg,stderr=subprocess.STDOUT,timeout=timeout).returncode
    except subprocess.TimeoutExpired: rc='TIMEOUT'
    lg.close(); return rc,open(d+'/log.txt',errors='replace').read(),time.time()-t,d
