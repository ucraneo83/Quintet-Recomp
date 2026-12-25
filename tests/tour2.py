from g import *
def le(v): return '%02x%02x'%(v&255,v>>8&255)
T=500
Y0=40 if os.environ.get('WIDE')=='1' else 0; X0=8 if os.environ.get('WIDE')=='1' else 0
def places(g):
    if g=='iog':
        J=json.load(open(H+'/runs/iog_doors.json')); o=[]
        for s in sorted(map(int,J)):
            if s in(0xfa,0xfb,0xfc,0xff): continue
            c=[d for d in J[str(s)] if d[0] and d[1]] or J[str(s)]; o.append((s,)+tuple(c[0]))
        return o
    J=json.load(open(H+'/runs/tn_doors.json')); o=[]
    for m in sorted(map(int,J)):
        if m in(1,4,7,0x22,0x23,0x24,0x25): continue
        o.append((m,)+tuple(J[str(m)][0]))
    sub=int(os.environ.get('SUB','1')); return o[::sub] if sub>0 else [x for i,x in enumerate(o) if i%-sub]
def intro(g):
    if g=='tn': return [(700,'press','start',5),(900,'press','start',5),(1100,'press','start',5)]+[(f,'press','a' if (f//36)%4 else 'start',5) for f in range(1300,1900,36)]+[(f,'press','a',5) for f in range(1910,3800,36)],4000
    if g=='iog': return [(1100,'press','start',5)]+[(f,'press','a',5) for f in range(1240,3500,40)],3700
def warp(g,t,p):
    if g=='iog':
        s,X,Y,d,b=p; return [(t,'poke',0xaca,'2800'),(t+3,'poke',0xace,'2800'),(t+6,'poke',0x64a,'0404'+le(X)+le(Y)+'%02x00'%d+le(b)+'0000'),(t+9,'poke',0x642,'%02x00'%s)]
    m,X,Y,ls,k=p; return [(t,'poke',0x65d,'1c00'),(t+3,'poke',0x484,'0000'),(t+6,'poke',0x490,'%02x00'%((ls>>4) or (ls&15))+le(X)+le(Y)),(t+9,'poke',0x47c,le(m))]
def cur(g,m): return int(m[0x644]) if g=='iog' else int(m[0x47e])|int(m[0x47f])<<8
def script(ev):
    o=[];c=0
    for e in ev:
        assert e[0]>=c,(e,c); o.append(f'wait {e[0]-c}')
        if e[1]=='poke': o.append(f'poke {e[2]:x} {e[3]}'); c=e[0]+2
        elif e[1]=='press': o.append(f'press {e[2]} {e[3]}'); c=e[0]+e[3]+1
        elif e[1]=='loadstate': o.append('loadstate 1'); c=e[0]+2
        else: o.append(f'{e[1]} {e[2]}'); c=e[0]
    return '\n'.join(o)+'\n'
def build(g,M):
    ev,b=intro(g); ev=list(ev)+[(b,'savestate','1')]; b+=4
    for j,p in enumerate(M):
        t=b+j*T; ev+=[(t,'loadstate','1')]+warp(g,t+8,p)+[(t+160,'dump',f'{p[0]:03x}a'),(t+162,'press','right',40),(t+205,'press','down+b',30),(t+238,'dump',f'{p[0]:03x}b'),(t+240,'press','left+b',28),(t+270,'press','up',22),(t+296,'dump',f'{p[0]:03x}c')]
    return ev,b+len(M)*T
def e_save(e):
    p=f'/tmp/st_{os.getpid()}'; e.save_state(p); return p
def e_load(e,p): e.load_state(p)
def compare(g,ev,end,d,rng=8,save=True):
    e=emu(g); P={x[0]:x for x in ev if x[1]=='poke'}; I={}
    for x in ev:
        if x[1]=='press':
            for f in range(x[0],x[0]+x[3]): I[f]={BUTTONS[b] for b in x[2].split('+')}
    near={}; SV={x[0] for x in ev if x[1]=='savestate'}; LD={x[0] for x in ev if x[1]=='loadstate'}
    for x in ev:
        if x[1]=='dump':
            for j in range(-rng,rng+1): near.setdefault(x[0]+j,[]).append((x[0],x[2]))
    best={};pt={}
    for f in range(end+rng+2):
        for q,t in near.get(f,[]):
            if t not in pt and os.path.exists(f'{d}/dump/{t}.wram.bin'): pt={k:v for k,v in list(pt.items())[-2:]}; pt[t]=(wr(d,t),pfb(d,t).copy())
            if t in pt:
                w,a=pt[t]; m=np.frombuffer(e.wram(),np.uint8); im=rfb(e)[:224]; a=a[:224]; dm=int((m!=w).sum()); px=float((np.abs((a[Y0:,X0:256-X0]&0xf8).astype(int)-(im[Y0:,X0:256-X0]&0xf8)).max(2)>8).mean()*100)
                b=best.setdefault(t,dict(tag=t,mem=1<<30,px=1e9))
                if dm<b['mem']: b.update(mem=dm,moff=f-q,maps=[cur(g,w),cur(g,m)])
                if px<b['px']:
                    b.update(px=px,poff=f-q)
                    if save: np.savez_compressed(f'{H}/runs/{g}_{t}.npz',a=a,b=im)
        if f in SV: st=e_save(e)
        if f in LD: e_load(e,st)
        if f in P: e.poke(P[f][2],bytes.fromhex(P[f][3]))
        e.held=I.get(f,set()); e.run()
    return list(best.values())
if __name__=='__main__':
    g,k,K=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); M=places(g)[k::K]; ev,end=build(g,M)
    fl={}; WIDE=os.environ.get('WIDE')=='1'
    if g=='iog' and not WIDE: fl={'config.ini':open(H+'/runs/boot_iog/app/config.ini').read().replace('Widescreen = 1','Widescreen = 0')}
    if WIDE: fl={'config.ini':open(f'{H}/runs/boot_{g}/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800'+('\nWidescreen = 1' if g=='iog' else ''))}
    rc,o,t,d=run(g,f'{g}t{k}','turbo on\n'+script(ev)+'quit\n',files=fl,nomods=g=='tn' and not WIDE,timeout=560); R=compare(g,ev,end,d)
    json.dump(dict(rc=rc,t=t,n=end,want=[x[2] for x in ev if x[1]=='dump'],places=M,res=R),open(f'{H}/runs/{g}_part{k}.json','w')); print(g,k,'exit',rc,'%.0fs'%t,end,'frames',flush=True)
