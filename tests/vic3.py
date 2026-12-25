# the finished port: defeat of each boss from a normal start. usage: exe state tag
from start import *
import port as pp, collections
from boss_lib import B,le
from concurrent.futures import ThreadPoolExecutor
MAIN={'Solid Arm':0x940,'Statues':None,'Ghost ship':0xd00,'Poseidon':0xa80,'Tin Doll':0xa00,'Demon Bird':0x940,'Deathtoll':0x880}
STATUES=[0x880,0xa00,0xa40,0xa80,0xac0,0xb00,0xb40]
CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
def go(j):
    exe,sav,tag,nm,end=j; pp.EXE=exe; n,s,x,y=B[nm]; o=['turbo on','wait 16','loadstate 1','wait 20','poke 1b88 28002800','poke 37c '+le(x)+le(y)+'00','wait 3','poke 318 %02x%02x'%(s,n),'wait 420']
    for a in (STATUES if MAIN[nm] is None else [MAIN[nm]]): o+=[f'poke {a+0x36:x} 00',f'poke {a+0x25:x} 00',f'poke {a+0x18:x} 10aa',f'poke {a+0x14:x} 0000',f'poke {a+0x16:x} 0004']
    c=0
    for t in range(500,end,40):
        o+=[f'wait {t-c}','press b 4']; c=t+5
        if t%400==100: o+=['poke 1b88 28002800']
        if t%200==100: o.append(f'dump v{t:05d}')
    o+=['quit']; rc,out,t,d=pp.port(f'v{tag}_{nm.replace(" ","")}','\n'.join(o)+'\n',env={'SNESRECOMP_DSP_LOG':'1'},files={'saves/save1.sav':open(sav,'rb').read(),'config.ini':CFG},timeout=400)
    K=[];z=0
    for l in out.splitlines():
        f=l.split()
        if len(f)>4 and f[0]=='[pl]' and f[1] in('SE','SD'):
            try: z=int(f[3])/1024000
            except ValueError: continue
            if f[1]=='SE' and f[4]=='4C' and int(f[2],16): K.append(z)
    first=z-(end+420)/60.0988; M=[]
    for p in sorted(glob.glob(d+'/dump/v*.wram.bin')):
        m=np.fromfile(p,np.uint8); q=(int(m[0x314]),int(m[0x316]),'song %02x'%m[0x2a])
        if not M or M[-1][1]!=q: M.append((int(os.path.basename(p)[1:6]),q))
    return f'{tag} {nm}: exit {rc} {t:.0f}s | scenes {M} | notes per 2 s from the defeat {[sum(1 for x in K if first+7+s<=x<first+9+s) for s in range(0,int(end/60),2)][:40]}'
if __name__=='__main__':
    exe,sav,tag=sys.argv[1:4]; L=sys.argv[4].split(',') if len(sys.argv)>4 else list(B); end=int(sys.argv[5]) if len(sys.argv)>5 else 1600
    # the program path is a module global: same path for all jobs of one call
    for r in ThreadPoolExecutor(4).map(go,[(os.path.expanduser(exe),os.path.expanduser(sav),tag,nm,end) for nm in L]): print(r,flush=True)
