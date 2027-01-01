# run.py <variant>: opens every launcher page at several sizes and scales, lists what the detector saw
import os,subprocess,sys,re,shutil
from concurrent.futures import ThreadPoolExecutor
V=sys.argv[1]; H=os.path.expanduser('~/quintet/clipchk'); A='/tmp/quintet-work'
G=dict(soulblazerecomp=('SoulBlazerSNESRecomp','sb'),babel=('GaiaSNESRecomp','iog'),tnrecomp=('TerranigmaSNESRecomp','tn'))
VIEWS=['dashboard','settings','controller','assist_tools','credits','mods']
SZ=[('def','',''),('deck','1280x800',''),('small','1024x640',''),('s133','','1.333'),('s150','','1.5'),('s133deck','1280x800','1.333')]
def one(a):
    x,(n,sz,sc)=a; exe,z=G[x]; b=f'{H}/{V}/{x}'; d=f'{H}/{V}/run_{x}_{n}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); subprocess.run(f'cp -r {b}/assets {b}/mods {b}/{exe} {d}/; cp -r {b}/i18n {d}/ 2>/dev/null',shell=True)
    open(d+'/rom.cfg','w').write(f'{A}/ziproms/{z}.zip\n'); s=(f'size:{sz};' if sz else '')+'wait:30;'+''.join(f'view:{v};wait:30;shot:{d}/{v}.png;' for v in VIEWS)+'quit'
    e=dict(os.environ,HOME=d,SDL_AUDIODRIVER='dummy',SDL_VIDEODRIVER='x11',LNG_SCRIPT=s,LNG_TEST_HIDDEN='1'); 
    if sc: e['LNG_FORCE_SCALE']=sc
    try: r=subprocess.run(['./'+exe,'--launcher'],cwd=d,env=e,capture_output=True,text=True,errors='replace',timeout=120); t=r.stderr
    except subprocess.TimeoutExpired as q: t=(q.stderr or b'').decode(errors='replace')+'\nTIMEOUT'
    open(d+'/log.txt','w').write(t); cur=0; F=[]
    for l in t.splitlines():
        if '[dbg] shot' in l: cur+=1
        if l.startswith('[clip]'):
            m=re.match(r'\[clip\] (\S+) win=(.*?) text=(.*) have=(\S+) need=(\S+)',l); F.append((VIEWS[min(cur,5)],m[1],m[3],m[4],m[5],m[2][-24:]))
    return x,n,cur,F,'TIMEOUT' in t
jobs=[(x,s) for x in G for s in SZ]
with ThreadPoolExecutor(2) as p: R=list(p.map(one,jobs if len(sys.argv)<3 else [j for j in jobs if j[0]==sys.argv[2]]))
D={}
for x,n,cur,F,to in R:
    if cur!=6 or to: print('INCOMPLETE',x,n,'pages',cur,'timeout' if to else '')
    for v,k,t,h,q,w in F: D.setdefault((x,v,k,t),{})[n]=f'{h}/{q}'
print(len(D),'findings')
for k,s in sorted(D.items()): print(*k,'|',s)
