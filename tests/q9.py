# Soul Blazer: save, answer No. Before the change: stuck for ever. Now: title screen, then the saved game loads.
from start import *
import port as pp
from q6 import seq
pp.EXE=sys.argv[1] if len(sys.argv)>1 else H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'; tag=sys.argv[2] if len(sys.argv)>2 else 'new'
CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
T0=7400; ev=[(f,x,n) for f,x,n in new_game_inputs() if f<T0-60]+[(T0+f,x,n) for f,x,n in seq(655)]
SH=[T0+f for f in (640,960,1040,1150,1300,1500,1800,2200,2600,3000)]
A=sorted([(f,0,x,n) for f,x,n in ev]+[(f,1,None,0) for f in SH]); o=['turbo on'];c=0
for f,k,x,n in A:
    if f>c: o.append(f'wait {f-c}'); c=f
    if k: o.append(f'dump s{f-T0}')
    else: o.append(f'press {x} {n}'); c=f+n+1
o.append('wait 5'); o.append('quit' if tag!='kill' else 'wait 100000')
rc,out,t,d=pp.port('q9'+tag,'\n'.join(o)+'\n',env={'SNESRECOMP_DSP_LOG':'1','SB_REST_LOG':'1'},files={'config.ini':CFG},timeout=60 if tag!='kill' else 45); print(tag,'exit',rc,'%.0fs'%t)
im=[]
for f in SH:
    p=f'{d}/dump/s{f-T0}.wram.bin'
    if os.path.exists(p): m=np.fromfile(p,np.uint8); im.append(pfb(d,f's{f-T0}').copy()); print(f-T0,'map',int(m[0x314]),int(m[0x316]),end=' | ')
print(); sheet([im[i:i+5] for i in range(0,len(im),5)],W+f'q9{tag}.png')
print([l for l in out.splitlines() if 'rest]' in l or 'reset' in l or 'SRAM' in l][:6]); sv=glob.glob(d+'/app/saves/*'); print([(os.path.basename(x),os.path.getsize(x),sum(1 for b in open(x,'rb').read() if b not in(0,255))) for x in sv])
