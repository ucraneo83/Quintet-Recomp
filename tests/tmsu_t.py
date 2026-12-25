# Terranigma with a music pack whose tracks are tones (300 Hz + 15 Hz * track number): which track sounds when?
# usage: tmsu.py <tag> <program> <maps> [nopack] ; env PLAY=1 presses the attack button to hear sound effects
import sys,os,struct,glob,shutil,subprocess,re,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tour2 import *
tag=sys.argv[1]; exe=os.path.expanduser(sys.argv[2]); maps=[int(x,16) for x in sys.argv[3].split(',')]; pack='nopack' not in sys.argv[4:]
bd=H+'/tnrecomp/build-rc'; d=f'{H}/runs/tmsu_{tag}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(b+'/saves'); os.makedirs(d+'/dump')
for x in ('assets','mods'): shutil.copytree(f'{bd}/{x}',f'{b}/{x}')
shutil.copy(exe,b+'/TerranigmaSNESRecomp'); open(b+'/config.ini','w').write(open(H+'/runs/boot_tn/app/config.ini').read())
t=np.arange(44100)/44100
if pack:
    os.makedirs(b+'/msu1')
    for n in range(1,59):
        if os.environ.get('MISSING') and str(n) in os.environ['MISSING'].split(','): continue
        s=(np.sin(2*np.pi*(300+15*n)*t)*(0 if os.environ.get('SILENT') else 12000)).astype('<i2'); open(f'{b}/msu1/terranigma_msu1-{n}.pcm','wb').write(b'MSU1'+struct.pack('<I',0)+np.repeat(s,2).tobytes())
open(b+'/msu1/tracks.txt','w').write('# test\n4 20 once\n')
PL={p[0]:p for p in places('tn')}; ev,b0=intro('tn'); ev=list(ev)+[(b0,'savestate','1')]; tt=b0+60; extra=os.environ.get('PLAY')
if os.environ.get('STATE'): shutil.copy(os.environ['STATE'],b+'/saves/save9.sav'); ev+=[(b0+20,'loadstate','9'),(b0+50,'dump','st')]; tt+=420
for m in maps:
    ev+=[(tt-8,'loadstate','1')]+warp('tn',tt,PL[m])
    if extra: ev+=[(tt+200+40*i,'press','b',4) for i in range(5)]
    ev+=[(tt+400,'dump','m%x'%m)]; tt+=460
def mk(E,c):
    o=[]
    for x in E:
        assert x[0]>=c,(x,c); o.append(f'wait {x[0]-c}')
        if x[1]=='poke': o.append(f'poke {x[2]:x} {x[3]}'); c=x[0]+2
        elif x[1]=='press': o.append(f'press {x[2]} {x[3]}'); c=x[0]+x[3]+1
        elif x[1] in ('savestate','loadstate'): o.append(f'{x[1]} {x[2]}'); c=x[0]+2
        else: o.append(f'{x[1]} {x[2]}'); c=x[0]
    return '\n'.join(o)+'\n',c
ev.sort(key=lambda x:x[0]); a1,c=mk([(700,'turbo','on')]+[x for x in ev if x[0]<b0]+[(b0-1,'turbo','off')],0); a2,c=mk([x for x in ev if x[0]>=b0],c); scr=a1+a2+'wait 60\nquit\n'
open(d+'/s.txt','w').write(scr); e=dict(os.environ); e.pop('DISPLAY',None); e.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',SDL_AUDIODRIVER='disk',SDL_DISKAUDIOFILE=d+'/audio.raw',SNESRECOMP_DUMP_DIR=d+'/dump',HOME=d)
try: rc=subprocess.run([b+'/TerranigmaSNESRecomp','--no-launcher','--rom',H+'/roms/tn_eu.sfc','--script',d+'/s.txt'],cwd=b,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=560).returncode
except subprocess.TimeoutExpired: rc='TIMEOUT'
a=np.fromfile(d+'/audio.raw','<i2')[::2].astype(float); n=8000; S=[]
for k in range(len(a)//n):
    w=a[k*n:(k+1)*n]; f=np.abs(np.fft.rfft(w*np.hanning(n))); p=int(f[70:320].argmax())+70; loud=int(np.sqrt((w**2).mean())); pure=f[p-2:p+3].sum()/max(f.sum(),1)
    S.append('--' if loud<150 else '%d'%round((p*4-300)/15) if pure>.8 else '%d+fx'%round((p*4-300)/15) if pure>.3 else 'game')
runs=[]
for x in S:
    if runs and runs[-1][0]==x: runs[-1][1]+=1
    else: runs.append([x,1])
L=[l for l in open(d+'/log.txt',errors='replace').read().splitlines() if '[msu1]' in l or '[MSU-1]' in l]
W=lambda m,a:int(m[a])|int(m[a+1])<<8
LD=[int(np.sqrt((a[k*n:(k+1)*n]**2).mean())) for k in range(len(a)//n)]; np.save(d+'/loud.npy',np.array(LD))
print(tag,'exit',rc,'| sound in quarter seconds:',' '.join(f'{x}x{c}' for x,c in runs if c>1))
print('  maps reached:',[(os.path.basename(q)[1:-9],'%x'%W(np.fromfile(q,np.uint8),0x47e)) for q in sorted(glob.glob(d+'/dump/m*.wram.bin'),key=os.path.getmtime)])
print('  log:',[re.sub(r'\[msu1\] ','',l) for l in L][:40])
for f in glob.glob(b+'/msu1/*.pcm'): os.remove(f)
