# Soul Blazer with a synthetic music pack (a 1 kHz tone for every song number): what comes out of the speakers?
import sys,os,struct,shutil,subprocess,numpy as np
H=os.path.expanduser('~/quintet'); B=H+'/soulblazerecomp/build-rc'
t=np.arange(44100)/44100; s=(np.sin(2*np.pi*1000*t)*12000).astype('<i2'); pcm=b'MSU1'+struct.pack('<I',0)+np.repeat(s,2).tobytes()
def one(name,pack):
    d=f'{H}/runs/msut_{name}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(b+'/saves'); shutil.copy(B+'/SoulBlazerSNESRecomp',b); shutil.copytree(B+'/assets',b+'/assets'); shutil.copytree(B+'/mods',b+'/mods')
    if pack:
        os.makedirs(b+'/msu1'); open(b+'/msu1/tone.pcm','wb').write(pcm)
        for n in range(256): os.symlink('tone.pcm',f'{b}/msu1/sb_msu1-{n}.pcm')
    open(d+'/s.txt','w').write('wait 1500\nquit\n'); e=dict(os.environ); e.pop('DISPLAY',None); e.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',SDL_AUDIODRIVER='disk',SDL_DISKAUDIOFILE=d+'/audio.raw')
    p=subprocess.Popen([b+'/SoulBlazerSNESRecomp','--no-launcher','--rom',H+'/roms/sb_us.sfc','--script',d+'/s.txt'],cwd=b,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT); return name,d,p
J=[one('nopack',0),one('pack',1)]
for name,d,p in J:
    try: rc=p.wait(100)
    except subprocess.TimeoutExpired: p.kill(); rc='TIMEOUT'
    a=np.fromfile(d+'/audio.raw','<i2') if os.path.exists(d+'/audio.raw') else np.zeros(2,'<i2'); a=a[::2].astype(float); n=32000; R=[]
    for k in range(3,len(a)//n):
        w=a[k*n:(k+1)*n]; f=np.abs(np.fft.rfft(w*np.hanning(n))); R.append((int(np.sqrt((w**2).mean())),round(float(f[990:1011].sum()/max(f.sum(),1)),2)))
    print(name,'exit',rc,'seconds',len(a)//n,'| per second (loudness, share of the 1 kHz tone):',R[:22],[l for l in open(d+'/log.txt',errors='replace').read().splitlines() if 'MSU' in l or 'audio device' in l][:4],flush=True)
