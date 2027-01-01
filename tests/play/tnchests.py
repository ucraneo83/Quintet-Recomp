"""Terranigma: the chests of the game's own list that the recorded playthrough left closed, opened on our version. usage: T=3000 run.sh tnchests.py [number ...] | list
For each the player starts at the saved places of tnplay.py that are nearest by doors, walks there (fighting, opening what lies on the way) and opens it; passed when
its mark (from $0760 on) is set. Kept in run/tn_chests.json, so a run that was cut short goes on."""
import sys,glob,shutil,json,time,collections
ARG=sys.argv[1:]; sys.argv=['tnplay.py']
import tnplay as G0
from play import *
from tn import *
import tn
SRC=f'{H}/play/run/t_full_port/st/'; OUT=f'{H}/play/run/tn_chests'; os.makedirs(OUT,exist_ok=True); DONE=OUT+'/done.json'
TAB={}
for m in range(0x500): TAB.setdefault(rw(0x19d859+2*m),[]).append(m)
K=[(ms[0],)+c for a,ms in sorted(TAB.items()) if 0xe106<=a<=0xe4ff for c in tn.chestlist(ms[0])]          # map, x, y, contents, number
WORLD={0,1,2,3,4,5,6,7,8,9}
if __name__=='__main__':
    p=Play('tn','tnchests_run',god=True); s=G0.s=TN(p); G0.p=p; os.makedirs(p.d+'/st',exist_ok=True); p.run('',60)
    LEG=[os.path.basename(f)[:-5] for f in sorted(glob.glob(SRC+'leg_*.json'),key=os.path.getmtime)]
    bit=lambda n:bool(p.ram[0x760+(n>>3)]>>(n&7)&1)
    def take(n):
        for x in ('.sav','.json'): shutil.copy(SRC+n+x,p.d+'/st/x'+x)
        p.load('x'); s.bad={}; s.wall={}; s.WEB.clear(); s.pushed.clear(); s.seen=set(); p.run('',10)
    IDX=OUT+'/where.json'
    if not os.path.exists(IDX):
        W={}
        for n in LEG: take(n); W[n]=(s.map,s.pos,[c[4] for c in K if bit(c[4])])
        json.dump(W,open(IDX,'w'))
    W=json.load(open(IDX)); end=set(W[LEG[-1]][2]); done=json.load(open(DONE)) if os.path.exists(DONE) else {}
    def hops(a,b):
        V={a:None}; q=collections.deque([a])
        while q:
            m=q.popleft()
            if m==b: break
            if m in WORLD and m!=a: continue          # not over the map of the world
            for e in exits(m):
                if e[4]>0 and e[4] not in V: V[e[4]]=m; q.append(e[4])
        if b not in V: return None
        L=[]; m=b
        while m!=a: L.append(m); m=V[m]
        return L[::-1]
    left=[c for c in K if c[4] not in end and str(c[4]) not in done]
    if 'list' in ARG: print({n[4:]:'%x'%W[n][0] for n in LEG})
    for c in left:
        m,x,y,k,n=c
        if ARG and 'list' not in ARG and str(n) not in ARG: continue
        C=sorted((len(h),-LEG.index(l),l,h) for l in LEG if W[l][0] not in WORLD and (h:=hops(W[l][0],m)) is not None and n not in W[l][2])[:12]
        C=[C[i] for i in range(len(C)) if i==0 or C[i][0]<=C[0][0]+1][:4]; what='%d gems'%(k&0x7fff) if k&0x8000 else 'item %x'%k
        if 'list' in ARG: print('%3d map %x (%d,%d) %s:'%(n,m,x,y,what),[(l[4:],[hex(z)[2:] for z in h]) for _,_,l,h in C][:3]); continue
        why='no saved place near'
        for d,_,l,h in C:
            if d>7: break
            take(l); t0=time.time(); f0=p.f; why='?'
            try:
                s.story()
                for z in h:
                    if s.map==z: continue
                    for _ in range(3):
                        s.fight(lim=3000); s.loot()
                        if s.leave(to=z) is True: break
                        s.story()
                    if s.map!=z: break
                    s.story()
                if s.map!=m: s.dungeon(lambda:s.map==m or bit(n),skip=WORLD,T=60)
                if not bit(n): s.fight(lim=4000); s.loot()
                if not bit(n): s.dungeon(lambda:bit(n),skip=WORLD,T=70)
                why='ok' if bit(n) else 'not opened, now in %x at %s'%(s.map,s.pos)
            except Exception as e: why=repr(e)[:90]
            if bit(n): why='ok'; break
        p.png(OUT+'/%03d_%x.png'%(n,m),scale=2)
        if why=='ok': done[str(n)]=l; json.dump(done,open(DONE,'w'))
        print('%3d map %x (%d,%d) %s: %s'%(n,m,x,y,what,'opened, from '+l[4:] if why=='ok' else 'NOT YET: '+why),flush=True)
    print(len(end)+len(done),'of',len(K),'opened'); p.quit()
