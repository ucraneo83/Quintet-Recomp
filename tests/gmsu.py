# Illusion of Gaia with a music pack whose tracks are tones (300 Hz + 15 Hz * track number): which track sounds when?
import sys,os,struct,glob,shutil,subprocess,re,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tour2 import *
tag=sys.argv[1]; exe=os.path.expanduser(sys.argv[2]); scenes=[int(x,16) for x in sys.argv[3].split(',')]; pack=len(sys.argv)<5 or sys.argv[4]!='nopack'
bd=H+'/babel/build-rc'; d=f'{H}/runs/gmsu_{tag}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(b+'/saves'); os.makedirs(d+'/dump')
for x in ('assets','mods','i18n'): shutil.copytree(f'{bd}/{x}',f'{b}/{x}')
shutil.copy(exe,b+'/babel-recomp'); open(b+'/config.ini','w').write(open(H+'/runs/boot_iog/app/config.ini').read())
t=np.arange(44100)/44100
if pack:
    os.makedirs(b+'/msu1')
    for n in range(1,64): s=(np.sin(2*np.pi*(300+15*n)*t)*12000).astype('<i2'); open(f'{b}/msu1/iog_msu1-{n}.pcm','wb').write(b'MSU1'+struct.pack('<I',0)+np.repeat(s,2).tobytes())
    # switch the feature on in the mod state file (first run writes it)
    st=b+'/mods/preloaded/state.toml'; s0=open(st).read() if os.path.exists(st) else 'format_version = 1\n\n[[package]]\nid = "iog.enhancements"\nversion = "1.0.0"\n'
    if re.search(r'package_id = "iog.enhancements"\nid = "msu1"\nenabled = \w+',s0): s0=re.sub(r'(package_id = "iog.enhancements"\nid = "msu1"\nenabled = )\w+',r'\1true',s0)
    else: s0+='\n[[feature]]\npackage_id = "iog.enhancements"\nid = "msu1"\nenabled = true\n'
    open(st,'w').write(s0)
PL={p[0]:p for p in places('iog')}; ev,b0=intro('iog'); ev=[x for x in ev]; tt=b0+200
ev.append((b0+100,'savestate','1'))
for s in scenes: ev+=[(tt-8,'loadstate','1')]+warp('iog',tt,PL[s])+[(tt+330,'dump','s%x'%s)]; tt+=420
# title and intro in real time would take long: turbo to the end of the intro, then real time
def mk(E,c):
    o=[]
    for x in E:
        assert x[0]>=c,(x,c); o.append(f'wait {x[0]-c}')
        if x[1]=='poke': o.append(f'poke {x[2]:x} {x[3]}'); c=x[0]+2
        elif x[1]=='press': o.append(f'press {x[2]} {x[3]}'); c=x[0]+x[3]+1
        elif x[1] in ('savestate','loadstate'): o.append(f'{x[1]} {x[2]}'); c=x[0]+2
        else: o.append(f'{x[1]} {x[2]}'); c=x[0]
    return '\n'.join(o)+'\n',c
ev.sort(key=lambda x:x[0]); a1,c=mk([(620,'turbo','on')]+[x for x in ev if x[0]<b0]+[(b0,'turbo','off')],0); a2,c=mk([x for x in ev if x[0]>=b0],c); scr=a1+a2+'wait 120\nquit\n'
open(d+'/s.txt','w').write(scr); e=dict(os.environ); e.pop('DISPLAY',None); e.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',SDL_AUDIODRIVER='disk',SDL_DISKAUDIOFILE=d+'/audio.raw',SNESRECOMP_DUMP_DIR=d+'/dump',HOME=d)
try: rc=subprocess.run([b+'/babel-recomp','--no-launcher','--rom',H+'/roms/iog_us.sfc','--script',d+'/s.txt'],cwd=b,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=560).returncode
except subprocess.TimeoutExpired: rc='TIMEOUT'
a=np.fromfile(d+'/audio.raw','<i2')[::2].astype(float); n=8000; S=[]
for k in range(len(a)//n):
    w=a[k*n:(k+1)*n]; f=np.abs(np.fft.rfft(w*np.hanning(n))); p=int(f[70:400].argmax())+70; loud=int(np.sqrt((w**2).mean())); S.append('--' if loud<150 else '%d'%round((p*4-300)/15) if f[p-2:p+3].sum()/max(f.sum(),1)>.5 else 'game')
runs=[]
for x in S:
    if runs and runs[-1][0]==x: runs[-1][1]+=1
    else: runs.append([x,1])
L=[l for f in glob.glob(b+'/logs/*.log')+[d+'/log.txt'] for l in open(f,errors='replace').read().splitlines() if '[msu1]' in l or '[MSU-1]' in l]
print(tag,'exit',rc,'| sound in quarter seconds:',' '.join(f'{x}x{c}' for x,c in runs if c>1)); print('  log:',L[:3],'...'); [print('   ',l) for l in L if 'track' in l or 'stop' in l][:0]
W=lambda m,a:int(m[a]); print('  scenes reached:',[(os.path.basename(q)[:-9],'%02x'%np.fromfile(q,np.uint8)[0x644],'music id %02x'%np.fromfile(q,np.uint8)[0x6f2]) for q in sorted(glob.glob(d+'/dump/s*.wram.bin'),key=os.path.getmtime)])
print('  tracks started:',[re.sub(r'.*song (\w+) -> track (\d+).*',r'\1>\2',l) for l in L if '-> track' in l][:30],'| stops',sum(1 for l in L if 'stop track' in l))
for f in glob.glob(b+'/msu1/*.pcm'): os.remove(f)
