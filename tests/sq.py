# the rescue scene in the port at 1280x800: black squares over the whole width?
from boss_lib import *
from tour import setini
from wide2 import ppm
import port as pp
def go(exe,tag,ini=None):
    pp.EXE=exe; e=Retro(CORE,ROM,H+'/runs/s9x'); e.run(3); e.load_state(H+'/runs/lair1.st'); e.run(); m=bytes(e.wram()); st=m[0x1b00:0x1c80].hex()
    CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read()
    o=['turbo on','wait 16','loadstate 1','wait 6']+[f'poke {0x1b00+i:x} {st[2*i:2*i+64]}' for i in range(0,0x180,32)]+['wait 4']
    log=json.load(open(H+'/runs/clr12.json')); f=0; T=[]                      # the recorded fight, frame by frame
    def at(k,x): T.append((k,x))
    at(10,'poke 37c '+le(25*16)+le(58*16)+'00'); at(13,'poke 318 0102'); at(213,'poke dee 0101')
    for k in range(5,len(log),40): at(k,'poke 1b88 28002800')
    i=0
    while i<len(log):
        j=i
        while j<len(log) and log[j]==log[i]: j+=1
        if log[i]: at(i,('press',log[i],j-i))
        i=j
    T.sort(key=lambda z:(z[0],isinstance(z[1],tuple))); c=0
    for k,x in T:
        if k>c: o.append(f'wait {k-c}'); c=k
        if isinstance(x,tuple): o.append(f'press {x[1]} {x[2]}'); c+=x[2]
        else: o.append(x); c+=int(os.environ.get('PC','0'))
    o+=[f'wait {max(1,len(log)-c)}','dump y',f'press left {os.environ.get("LF","5")}','wait 3','turbo off','press up 60','wait 230','dump z','quit']
    rc,out,t,d=pp.port('sq'+tag,'\n'.join(o)+'\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':ini or setini(0,3)},timeout=80,env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'})
    P=sorted(glob.glob(d+'/dump/*.ppm')); A=[ppm(p).copy() for p in P[-340:]]; W0=[tuple(int(x) for x in (lambda m:(m[0x314],m[0x316]))(np.fromfile(d+'/dump/z.wram.bin',np.uint8)))]
    print(tag,'exit',rc,'%.0fs'%t,'pictures',len(A),'maps',sorted(set(W0)), {a.shape[1] for a in A}); return A,W0,d
def black(a,x0,x1): return float((a[:,x0:x1].max(2)<8).mean())
def report(tag,A):
    R=[]
    for i,a in enumerate(A):
        w=a.shape[1]; l=(w-256)//2; c,b1,b2=black(a,l,l+256),black(a,0,l),black(a,l+256,w); R.append((i,round(c,2),round(b1,2),round(b2,2)))
    S=[r for r in R if .15<r[1]<.99]; print(tag,'squares seen in',len(S),'pictures (picture, black in the middle, left, right):',S[::3][:14]); return [r[0] for r in S]
if __name__=='__main__':
    rows=[]
    for x in sys.argv[1:]:
        exe,tag=x.split('='); A,_,d=go(os.path.expanduser(exe),tag); s=report(tag,A); pick=(s[::max(1,len(s)//5)] or list(range(0,len(A),15)))[:5]; rows.append([A[i] for i in pick])
    sheet(rows,W+'sq.png')
