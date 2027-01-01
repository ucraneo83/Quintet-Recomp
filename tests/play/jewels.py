"""Illusion of Gaia: every one of the 50 Red Jewels, picked up on our version. usage: T=3000 run.sh jewels.py [port|emu] [number ...]
Where they are is read from the player's own ROM: 21 in chests, 16 in hidden spots (one shared routine; its place stands in the list of a scene's objects), 8 with
a routine of their own, 3 from a freed labourer in the mine, 2 from Snake Panic. For each the player starts at the saved places of iogplay.py that are nearest by
doors, walks there, takes it; passed when the count (given to the jeweller + in the bag) goes up and, for a hidden one, its flag is set. A picture of each."""
import sys,glob,shutil,collections
ALONG='along' in sys.argv; KIND=sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in('port','emu') else 'port'; ONLY={int(a) for a in sys.argv[1:] if a.isdigit()}; sys.argv=['iogplay.py']
import iogplay as G0
from play import *
from iogtab import R as ROM, chests
from iog import IOG, WARP, Fail, need
SRC=f'{H}/play/run/g_full_port/st/'; OUT=f'{H}/play/run/jewels_{KIND}'; os.makedirs(OUT,exist_ok=True); DONE=OUT+'/done.json'
w=lambda a:ROM[a]|ROM[a+1]<<8
PTR=[w(0xc8000+2*i) for i in range(0x100)]
def scene_of(o): m=max((p for p in PTR if p<=(o&0xffff)),default=None); return next((i for i,p in enumerate(PTR) if p==m),None)
def objects(routine):          # places of a routine in the scenes' lists
    o=-1; L=[]
    while True:
        o=ROM.find(bytes([routine&255,routine>>8&255,routine>>16]),o+1,0xd0000) if o>=0 else ROM.find(bytes([routine&255,routine>>8&255,routine>>16]),0xc8000,0xd0000)
        if o<0: return L
        L.append((scene_of(o),(ROM[o-3],ROM[o-2]),ROM[o-1]))
# the last entry: its flag, 'c' among the chests' ($0A40), 's' among the story's ($0A00)
J=[('chest',sc,(x,y),('c',n)) for sc,L in chests().items() for x,y,it,n in L if it==1]+[('hidden',sc,t,('c',0x80+(p>>1))) for sc,t,p in objects(0x80c66f)]
for r,f in ((0x84836f,0xd7),(0x84c1b2,0xd8),(0x85963e,0xe0),(0x85b6c0,0xe1),(0x85b852,None),(0x87df04,0xe5),(0x889366,0xe6)):
    for sc,t,_ in objects(r)[:1]: J.append(('person',sc,t,f and ('s',f)))
J.sort(key=lambda j:j[1])
if __name__=='__main__':
    LEG=[os.path.basename(f)[:-5] for f in sorted(glob.glob(SRC+'leg_*.json'),key=os.path.getmtime)]
    p=(Emu if KIND=='emu' else Play)('iog','jewels_'+KIND+'_run',god=True); s=G0.s=IOG(p); G0.p=p; p.run('',60); os.makedirs(p.d+'/st',exist_ok=True)
    s.inner=set(range(0xcc))|s.inner          # stairs inside the houses are in no table: try every narrow way up, as in the dungeons
    count=lambda:(p.b(0xab0)>>4)*10+(p.b(0xab0)&15)+sum(v==1 for v in p.ram[0xab4:0xac4])+p.b(0xb56)
    def take(n):
        for x in ('.sav','.json'): shutil.copy(SRC+n+x,p.d+'/st/x'+x)
        p.load('x'); s.looted=set(); s.used={}; s.bad.clear(); p.run('',10)
    WHERE={}          # where each saved place is, and which jewels it has already
    bit=lambda q:q is not None and bool(p.b((0xa40 if q[0]=='c' else 0xa00)+(q[1]>>3))>>(q[1]&7)&1)
    for n in LEG: take(n); WHERE[n]=(s.scene,{j[3] for j in J if bit(j[3])},count())
    def hops(a,b):          # doors from scene a to scene b
        D={a:0}; q=collections.deque([a]); via={}
        while q:
            m=q.popleft()
            if m==b: break
            for i,e in enumerate(WARP.get(m,[])):
                if e[4] not in D and e[4]!=0xe6: D[e[4]]=D[m]+1; via[e[4]]=(m,i); q.append(e[4])
        if b not in D: return None
        L=[]; m=b
        while m!=a: L.append(via[m][1]); m=via[m][0]
        return L[::-1]
    def got(j,c):
        return count()>c and (j[3] is None or bit(j[3]))
    def dark():          # a Dark Space draws him in: round it
        return {(a['t'][0]+x,a['t'][1]+y) for a in s.actors() if a['pc'] in(0x88d6ec,0x88d715) for x in(-1,0,1) for y in(-1,0,1)}
    def pick(j,c):
        kind,sc,(x,y),f=j
        if kind=='chest': s.loot(); return got(j,c)
        if kind=='person':
            s.chat(rounds=2,until=lambda:got(j,c)); return got(j,c)
        for t in ((x,y),(x,y-1),(x,y+1)):
            for q,d in (((t[0],t[1]+1),'up'),((t[0]-1,t[1]),'right'),((t[0]+1,t[1]),'left'),((t[0],t[1]-1),'down'),(t,'up')):
                if s.path(q,block=dark()) is None or s.go(q,block=dark())!='ok': continue
                s.bump(q,d)
                if got(j,c): return True
        return False
    done=json.load(open(DONE)) if os.path.exists(DONE) else {}
    if ALONG:          # the recorded playthrough once more; where the player comes past a missing one and can get to it, he takes it, then goes on as recorded
        KEY=lambda j:'%s %02x %d,%d'%(j[0],j[1],*j[2]); tried=collections.Counter()
        for a,b in zip(LEG,LEG[1:]):
            A=json.load(open(SRC+a+'.json'))['hist']; B=json.load(open(SRC+b+'.json'))['hist']; n=len(A)
            if B[:n-1]!=A[:-1]: print(b,'does not follow',a,flush=True); continue
            todo=[x[:] for x in B[n-1:]]
            if todo and todo[0][0]==A[-1][0]!='poke': todo[0][1]-=A[-1][1]
            take(a); last=-9999; was=None; f0=p.f
            p.load('x')          # exactly as it was saved
            for x in todo:
                if x[0]=='poke': p.poke(x[1],bytes.fromhex(x[2])); continue
                m,k=x
                while k>0:
                    q=min(k,60); p.run(m,q); k-=q; sc=s.scene
                    if sc!=was: was=sc; last=-9999
                    M=[j for j in J if j[1]==sc and not done.get(KEY(j)) and tried[KEY(j)]<12]
                    if not M or p.f-last<400 or s.boxed() or p.w(0x9aa)==0: continue
                    last=p.f; p.save('by')
                    for j in M:
                        t=j[2]; near=[q for q in ((t[0],t[1]+1),(t[0]-1,t[1]),(t[0]+1,t[1]),(t[0],t[1]+2),(t[0],t[1]),(t[0]-1,t[1]-1),(t[0]+1,t[1]-1),(t[0]-1,t[1]+1)) if s.path(q,block=dark()) is not None]
                        if not near and j[0]!='person': continue
                        tried[KEY(j)]+=1; c=count(); f=p.f
                        try:
                            class Long(Exception): pass
                            def clock(q):
                                if q.f-f>12000: raise Long
                            p.watch=clock; s.looted=set(); s.settle(); s.story(); ok=s.scene==sc and pick(j,c)
                        except Exception as e: ok=False
                        p.watch=None
                        if ok: done[KEY(j)]='on the way, '+b; json.dump(done,open(DONE,'w')); p.png(OUT+'/way_%s_%02x.png'%(j[0],sc),scale=2); print('   TAKEN',KEY(j),'on the way through',b,flush=True)
                        p.load('by')
            here=(s.scene,s.pos); take(b); print(b,p.f-f0,'in step' if here==(s.scene,s.pos) else 'elsewhere',flush=True)
        print(len(done),'of',len(J),'| still missing:',[KEY(j) for j in J if not done.get(KEY(j))]); p.quit(); sys.exit()
    for k,j in enumerate(J,1):
        key='%s %02x %d,%d'%(j[0],j[1],*j[2]); n=next((n for n in LEG if j[3] in WHERE[n][1]),None)
        if n and not done.get(key): done[key]='playthrough, '+n; json.dump(done,open(DONE,'w')); print('%2d %-24s taken in the recorded playthrough, %s'%(k,key,n),flush=True)
        if ONLY and k not in ONLY or not ONLY and done.get(key): continue
        C=sorted((len(h),abs(LEG.index(n)),n) for n in LEG if (h:=hops(WHERE[n][0],j[1])) is not None and (j[3] is None or j[3] not in WHERE[n][1]))[:5]; why='no saved place near'
        for d,_,n in C:
            if d>5: break
            take(n); c=count(); t0=p.f; why='?'
            try:
                class Long(Exception): pass
                def clock(q):
                    if q.f-t0>30000: raise Long
                p.watch=clock; s.settle(); s.story()
                for i in hops(s.scene,j[1]) or []:
                    if s.leave(k=i) is not True: break
                    s.story()
                if s.scene!=j[1]: s.route(j[1])
                need(s.scene==j[1],'way to the scene')
                if pick(j,c): why='ok'
                else: s.roam(lambda:s.scene==j[1] and pick(j,c),clear=False,n=24); why='ok' if got(j,c) else 'there, but nothing found at '+str(s.pos)
            except (Exception,) as e: why=type(e).__name__+' '+str(e)[:60]
            p.watch=None
            if why=='ok': break
        try: p.png(OUT+'/%02d_%s_%02x.png'%(k,j[0],j[1]),scale=2)
        except Exception: pass
        if why=='ok': done[key]=n; json.dump(done,open(DONE,'w'))
        print('%2d %-24s flag %s %s'%(k,key,j[3],'taken, from '+n if why=='ok' else 'NOT YET: '+why),flush=True)
    print(len(done),'of',len(J),'taken (and 3 in the mine, 2 in Snake Panic)'); p.quit()
