# from a state in the shrine: save, No, then listen to what the sound program plays. go(exe,tag,extra presses,end)
import collections
from start import *
import port as pp
from q6 import seq
SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read(); CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
def go(exe,tag,ev,end,env=None,files=None,shots=()):
    pp.EXE=exe; o=['turbo on','wait 16','loadstate 1'];c=0
    for f,k,x,n in sorted([(f,0,x,n) for f,x,n in ev]+[(f,1,'s%d'%f,0) for f in shots]):
        if f>c: o.append(f'wait {f-c}'); c=f
        if k: o.append('dump '+x)
        else: o.append(f'press {x} {n}'); c=f+n+1
    o+=[f'wait {end-c}','dump z','quit']; rc,out,t,d=pp.port('q15'+tag,'\n'.join(o)+'\n',env={'SNESRECOMP_DSP_LOG':'1',**(env or {})},files={'saves/save1.sav':SAV,'config.ini':CFG,**(files or {})},timeout=100)
    K=[];e=0;b=None
    for l in out.splitlines():
        f=l.split()
        if len(f)>4 and f[0]=='[pl]' and f[1] in('SE','SD'):
            try: e=int(f[3])/1024000
            except ValueError: continue
            if b is None and e>5: b=e
            if f[1]=='SE' and f[4]=='4C' and int(f[2],16): K.append(e)
    m=np.fromfile(d+'/dump/z.wram.bin',np.uint8) if os.path.exists(d+'/dump/z.wram.bin') else None
    s0=K[0] if K else 0; end_=e; first=end_-end/60.0988
    print(tag,'exit',rc,'%.0fs'%t,'| notes per second:',[sum(1 for x in K if first+s<=x<first+s+1) for s in range(int(end/60.0988))],'| map',(int(m[0x314]),int(m[0x316])) if m is not None else None,'| resets',out.count('console reset'),flush=True); return out,d
if __name__=='__main__':
    X=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'; O=H+'/old/sb_new6'
    from concurrent.futures import ThreadPoolExecutor
    J=[(O,'old',seq(655),2400),(X,'new',seq(655),2400),(X,'btn',seq(655)+[(1700,'start',5)],2300),(X,'long',seq(655),3300)]
    list(ThreadPoolExecutor(4).map(lambda j:go(*j),J))
