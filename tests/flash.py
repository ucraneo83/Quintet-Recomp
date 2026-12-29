# reduced flashing: off = the published build picture for picture; on = no flash left, calm pictures untouched
# python3 flash.py scan [frames]      where do the games flash? (published build)
# python3 flash.py test [frames]      published / new off / new on / new maximum on the same input
import os,sys,csv,shutil
from qt import H,G,run,seed
OLD=H+'/rc22bin'; N=int(sys.argv[2]) if len(sys.argv)>2 else 5000          # OLD: the published programs before the option existed
def go(g,tag,old=0,flash=None,script=None,files=None):
    bd,ex,_=G[g]; log=f'{H}/runs/flash_{g}_{tag}.csv'; f=dict(files or {}); cur=f'{H}/{bd}/build-rc/{ex}'
    if flash is not None: f['sb_menu.ini' if g=='sb' else 'menu.ini']='flash=%d\nflashmax=%d\n'%(flash>0,flash>1)
    env={'SNESRECOMP_PRESENT_LOG':log}
    if old: env['OLDEXE']=f'{OLD}/{ex}'
    if os.path.exists(log): os.remove(log)
    rc,d,o=run(g,'fl_'+tag,script or (longrun() if g=='iog' else SCENE.get(g)) or f'turbo on\nwait {N}\nquit\n',files=f,env=env,gl=0,timeout=170)
    return [(int(r['frame']),r['crc32'],float(r['luma'])) for r in csv.DictReader(open(log)) if int(r['frame'])>50] if os.path.exists(log) else []          # (the first second is loading)
def rate(R):          # the most opposite steps of 10 % within one second; WCAG 2.3.1: more than three pairs are dangerous
    T=flashes(R); return max((sum(0<=y-x<60 for y in T) for x in T),default=0)
def flashes(R):          # pairs of opposite steps of 10 % of the range within a second (WCAG 2.3.1 counts such pairs)
    L=[l for _,_,l in R]; F=[f for f,_,_ in R]; T=[]; ext=[(0,L[0])]; d=0
    for i in range(1,len(L)):
        s=(L[i]>L[i-1])-(L[i]<L[i-1])
        if s and d and s!=d: ext.append((i-1,L[i-1]))
        if s: d=s
    for a,b,c in zip(ext,ext[1:],ext[2:]):
        if abs(b[1]-a[1])>=25.5 and abs(c[1]-b[1])>=25.5 and c[0]-a[0]<=60: T.append(F[b[0]])
    return T
# scenes with flashes: turbo leaves pictures out in two of the games, so only the way there runs fast
SCENE={'sb':'turbo on\nwait 600\nturbo off\nwait 900\nquit\n','tn':'turbo on\nwait 3350\nturbo off\nwait 1300\nquit\n'}
def longrun(): return open('/tmp/quintet-work/win/run/iog.txt').read()
def stretch(A,B):          # the longest run of pictures the filter changed: in ordinary play a scene change must be over quickly
    n=m=0
    for a,b in zip(A,B): n=n+1 if a[1]!=b[1] else 0; m=max(m,n)
    return m
step=lambda R:max((abs(b[2]-a[2]) for a,b in zip(R,R[1:])),default=0)
def strobe(g,w=0):          # a flicker over the whole screen made on purpose: black and white into the colours the game sends to the screen, then calm
    a={'iog':0x10a00,'sb':0x10000,'tn':0x10600}[g]
    P=lambda v:''.join(f'poke {a+k*126:x} {(v*32)[:252]}\n' for k in range(2))+(f'wait {w}\n' if w else '')
    return dict(files=seed(g),script='wait 40\nloadstate 2\nwait 40\n'+(P('0000')+P('9c73'))*(12 if w else 25)+'wait 120\nquit\n')          # (loading a state starts the filter anew, so states cannot make the flicker)
def spot(g,name,n):          # a position from the complete run on our version (tests/play), nobody touches a button
    d={'iog':'g_full_port','sb':'full_port'}[g]; b=open(f'{H}/play/run/{d}/st/leg_{name}.sav','rb').read(); k=1 if g=='iog' else 2
    return dict(files={f'saves/save{k}.sav':b},script=f'wait 30\nloadstate 2\n'+('turbo on\n' if g=='iog' else '')+f'wait {n}\nquit\n')
if __name__=='__main__':
    bad=0
    if sys.argv[1]=='spots':
        for x in sys.argv[3].split(','): g,nm=x.split(':'); R=go(g,'old',old=1,**spot(g,nm,N)); print(x,len(R),'pictures, flashes at',flashes(R)[:12],len(flashes(R)),'largest step %.0f'%step(R) if R else '','steps over 12:',[b[0] for a,b in zip(R,R[1:]) if abs(b[2]-a[2])>12][:12],flush=True)
        sys.exit()
    for g in (sys.argv[3].split(',') if len(sys.argv)>3 else G):
        if sys.argv[1]=='scan': R=go(g,'old',old=1); print(g,len(R),'pictures, flashes at',flashes(R)[:30],'largest step %.0f'%step(R),flush=True); continue
        Z=strobe(g,N) if sys.argv[1]=='strobe' else {}; A={t:go(g,t,**k,**Z) for t,k in (('old',dict(old=1)),('off',{}),('on',dict(flash=1)),('max',dict(flash=2)))}
        same=[x[:2] for x in A['old']]==[x[:2] for x in A['off']] and len(A['old'])>100
        for t in A: ch=sum(a[1]!=b[1] for a,b in zip(A['off'],A[t])); print(g,t,len(A[t]),'pictures, changed',ch,'| flashes',len(flashes(A[t])),'most in a second',rate(A[t]),'| largest step %.0f'%step(A[t]),flush=True)
        if sys.argv[1]=='test':          # ordinary play, no flicker in it
            m=stretch(A['off'],A['on']); ok=same and m<=20; bad+=not ok; print(g,'off = published:',same,'| longest stretch changed: standard',m,'maximum',stretch(A['off'],A['max']),'ok' if ok else 'BAD',flush=True); continue
        calm=[a[1]==b[1] for a,b in zip(A['off'],A['on'])][-60:]
        ok=same and rate(A['old'])>3 and rate(A['on'])<=3 and not flashes(A['max']) and all(calm); bad+=not ok; print(g,'off = published:',same,'| flicker there without it:',rate(A['old'])>3,'| gone with it:',rate(A['on'])<=3,'| calm pictures untouched:',all(calm),flush=True)
    sys.exit(bad)
