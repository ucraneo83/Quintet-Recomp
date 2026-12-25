# test copy: send a sound command while a map's music plays, then trigger sound effects; loudness per quarter second
import sys,os,struct,glob,shutil,subprocess,re,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tour2 import *
tag=sys.argv[1]; cmds=sys.argv[2]; m=int(sys.argv[3],16) if len(sys.argv)>3 else 0x244
bd=H+'/tnrecomp/build-rc'; d=f'{H}/runs/apux_{tag}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(b+'/saves'); os.makedirs(d+'/dump')
for x in ('assets','mods'): shutil.copytree(f'{bd}/{x}',f'{b}/{x}')
shutil.copy(H+'/tntest/b/TerranigmaSNESRecomp',b+'/TerranigmaSNESRecomp'); open(b+'/config.ini','w').write(open(H+'/runs/boot_tn/app/config.ini').read())
PL={p[0]:p for p in places('tn')}; ev,b0=intro('tn'); ev=list(ev); tt=b0+60
ev+=warp('tn',tt,PL[m]); T=tt+420   # command time
ev+=[(T+200+97*i,'poke',0x4b6,'%02x00'%(1+i%24)) for i in range(8)]
def mk(E,c):
    o=[]
    for x in E:
        assert x[0]>=c,(x,c); o.append(f'wait {x[0]-c}')
        if x[1]=='poke': o.append(f'poke {x[2]:x} {x[3]}'); c=x[0]+2
        elif x[1]=='press': o.append(f'press {x[2]} {x[3]}'); c=x[0]+x[3]+1
        else: o.append(f'{x[1]} {x[2]}'); c=x[0]
    return '\n'.join(o)+'\n',c
ev.sort(key=lambda x:x[0]); a1,c=mk([(700,'turbo','on')]+[x for x in ev if x[0]<b0]+[(b0-1,'turbo','off')],0); a2,c=mk([x for x in ev if x[0]>=b0],c); scr=a1+a2+'wait 200\nquit\n'
open(d+'/s.txt','w').write(scr); e=dict(os.environ); e.pop('DISPLAY',None)
test=','.join('%d:%s'%(T+int(x.split('@')[1]) if '@' in x else T,x.split('@')[0]) for x in cmds.split(',')) if cmds!='none' else ''
e.update(SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software',SDL_AUDIODRIVER='disk',SDL_DISKAUDIOFILE=d+'/audio.raw',SNESRECOMP_DUMP_DIR=d+'/dump',HOME=d,TERRA_APU_TEST=test,SNESRECOMP_DSP_LOG='1')
try: rc=subprocess.run([b+'/TerranigmaSNESRecomp','--no-launcher','--rom',H+'/roms/tn_eu.sfc','--script',d+'/s.txt'],cwd=b,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=300).returncode
except subprocess.TimeoutExpired: rc='TIMEOUT'
a=np.fromfile(d+'/audio.raw','<i2')[::2].astype(float); n=8000; LD=[int(np.sqrt((a[k*n:(k+1)*n]**2).mean())) for k in range(len(a)//n)]
L=open(d+'/log.txt',errors='replace').read().splitlines(); K=[]
for l in L:
    f=l.split()
    if len(f)>4 and f[0]=='[pl]' and f[1] in ('SE','SD') and f[4]=='4C':
        try:
            if int(f[2],16): K.append(int(f[3])/1024000)
        except ValueError: pass
end=K[-1] if K else 0
print(tag,cmds,'exit',rc,[l for l in L if 'apu-test' in l][:3]); print('   loudness, last 30 s:',LD[-120:][::2]); print('   notes started per second, last 30 s:',[sum(1 for k in K if end-30+s<=k<end-29+s) for s in range(30)])
