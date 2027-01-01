# Gaia: the Trip Diary menu, port in widescreen against the emulator
from g import *
import re
def ppm(p):
    b=open(p,'rb').read(); m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s',b); return np.frombuffer(b[m.end():],np.uint8).reshape(int(m[2]),int(m[1]),3)
SH=[1200,1240,1290,1340,1400,1500]
def keys(): return [(1100,'start',5),(1260,'down',5),(1300,'down',5)]
if __name__=='__main__':
    if len(sys.argv)>1: G["iog"]=(sys.argv[1],'GaiaSNESRecomp','iog_us.sfc')
    A=sorted([(f,0,b,n) for f,b,n in keys()]+[(f,1,'',0) for f in SH]); o=['turbo on'];c=0
    for f,k,b,n in A:
        if f>c: o.append(f'wait {f-c}'); c=f
        if k: o.append(f'dump s{f}')
        else: o.append(f'press {b} {n}'); c=f+n+1
    b0=H+'/runs/gmcfg'; cfg=None
    rc,out,t,d=run('iog','gm1','\n'.join(o)+'\nquit\n',timeout=80,files={'config.ini':open(H+'/runs/gm1cfg.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump','IOG_WS_LOG':'1'})
    print('exit',rc,'%.0fs'%t); print(open(d+'/app/config.ini').read()[:100] if os.path.exists(d+'/app/config.ini') else 'no config', sorted(os.listdir(d+'/dump'))[:8], len(os.listdir(d+'/dump')))
    R=[r.split(',') for r in open(d+'/dump/presents.csv').read().split('\n')[1:] if r]; P=sorted(glob.glob(d+'/dump/*.ppm')); fr=[int(r[1]) for r in R]
    e=emu('iog'); h={}
    for f,b,n in keys():
        for k in range(f,f+n): h.setdefault(k,set()).add(BUTTONS[b])
    ref={}
    for f in range(max(SH)+2):
        e.held=h.get(f,set()); e.run()
        if f in SH: ref[f]=rfb(e).copy(); m=np.frombuffer(e.wram(),np.uint8).copy(); w=wr(d,f's{f}'); print(f,'map port/emu',w[0x644],m[0x644],'mem diff',int((w!=m).sum()),'cam',w[0x68a]|int(w[0x68b])<<8)
    rows=[]
    for f in SH:
        i=max(k for k in range(len(fr)) if fr[k]<=f); a=ppm(P[i]); rows.append([a,ref[f]])
    print('port size',rows[0][0].shape); sheet([sum(rows[i:i+2],[]) for i in range(0,6,2)],OUT+'gm1.png')
    L=[l for l in out.splitlines() if l.startswith('[iog_ws]')]; 
    prev=None
    for i,l in enumerate(L):
        if l!=prev and (i<5 or True): print(i,l) if i>1150 else None; prev=l
    v=np.fromfile(d+'/dump/s1400.vram.bin',np.uint8) if os.path.exists(d+'/dump/s1400.vram.bin') else None; print(sorted(x for x in os.listdir(d+'/dump') if '1400' in x))
    m=wr(d,'s1400'); pass
