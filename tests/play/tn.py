# plays Terranigma: reads the map and the objects from memory, walks, talks, fights. The same player drives the emulator and the port
from play import *
D={'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}; REV={'up':'down','down':'up','left':'right','right':'left'}
class Fail(Exception): pass
def need(c,what):
    if not c: raise Fail(what)
R=open(f'{H}/roms/tn_eu.sfc','rb').read(); rw=lambda o:R[o]|R[o+1]<<8
def exits(m):
    q=rw(0x18000+2*m); o=0x10000+q; L=[]
    if q<0x8000: return L
    while R[o]!=0xff and len(L)<250:
        t=rw(o+4)
        if t>=0x8000:          # depends on how far the story is: a list, the last one without a condition
            q=0x10000+t; t=-1
            for _ in range(12):
                if rw(q)==0xffff: break
                t=rw(q+2)&0x7fff
                if rw(q)==0: break
                q+=10
        L.append((R[o],R[o+1],R[o+2],R[o+3],t,rw(o+8),rw(o+10))); o+=12
    return L
class TN:
    open_={0,1,4,8,9,11,13,14}          # kinds of ground he can walk on; more are learnt by walking
    def __init__(s,p): s.p=p; s.bad={}; s.echo=False; s.wall={}
    def log(s,*a): print('   ',*a,flush=True) if s.echo else None
    def w(s,a): return int(s.p.ram[a])|int(s.p.ram[a+1])<<8
    map=property(lambda s:s.w(0x47e))
    px=property(lambda s:(s.w(0x952),s.w(0x954)))
    pos=property(lambda s:((s.w(0x952)+8)>>4,(s.w(0x954)+8)>>4))
    size=property(lambda s:(s.w(0x826)>>4,max(s.w(0x828),s.w(0x804)&0xfff,s.w(0x87a)&0xfff)>>4))
    def cell(s,x,y):
        W,H_=s.size
        if not(0<=x<W and 0<=y<H_): return 0xffff
        return s.w(s.w(0x832)+(y*W+x)*2)
    _gk=None; _gr=()
    def kind(s,x,y):
        """what the ground is like; the whole room is read once per picture (cell by cell it took minutes in a big room)"""
        k=(id(s.p),s.p.f,s.p.loads)
        if s._gk!=k:
            W,H_=s.size; a=s.w(0x832); g=np.array(s.p.ram[a:a+W*H_*2]).view(np.uint16).reshape(H_,W); s._gr=np.where(g==0xffff,63,g>>10&31).tolist(); s._gk=k
        g=s._gr; return g[y][x] if 0<=y<len(g) and 0<=x<len(g[0]) else 63
    swim=False          # True: he wears the Giant Leaves
    ROPES=set(range(0x115,0x11c))          # kind 9 is a tightrope there, elsewhere poisoned mire
    def free(s,x,y): return (s.kind(x,y) in s.open_ and (s.kind(x,y)!=9 or s.swim or s.map in s.ROPES) or s.kind(x,y)==12 and (x,y) in s.stairs()) and (x,y) not in s.wall.get(s.map,())
    def stairs(s):          # kind 12 is a staircase right at an exit, otherwise deep water
        m=s.map
        if getattr(s,'_st',(None,))[0]!=m: s._st=(m,{(x+a,y+b) for x,y,w,h,*_ in exits(m) for a in range(w) for b in range(-3,h+3)})
        return s._st[1]
    def objects(s):
        L=[]; a=0x1000; seen=set()
        for a in range(0x1040,0x2000,0x40):
            pc=s.w(a+0xa); b=s.w(a+0xc)&0xff
            if s.w(a+0x2a) or s.w(a+0x2c): L.append(dict(a=a,x=s.w(a),y=s.w(a+2),t=((s.w(a))>>4,(s.w(a+2)-1)>>4),f=s.w(a+4),g=s.w(a+6),pc=b<<16|pc,h=s.w(a+0x26)))
        return L
    def grid(s,x0=0,y0=0,x1=None,y1=None):
        W,H_=s.size; me=s.pos; O={o['t'] for o in s.objects() if not o['f']&0x8000 or 1}; E={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)}
        for y in range(y0,min(y1 or H_,H_)):
            print('%3d '%y+''.join('@' if (x,y)==me else '>' if (x,y) in E else 'o' if (x,y) in O and s.free(x,y) else '.' if s.kind(x,y)==0 else '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[min(s.kind(x,y),61)] for x in range(x0,min(x1 or W,W))))
    def path(s,dst,near=False,block=()):
        me=s.pos; goal={dst} if not near else {(dst[0]+a,dst[1]+b) for a,b in D.values()}; bad=s.bad.get(s.map,{}); E={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)}-goal
        P={me:None}; q=[me]
        for c in q:
            if c in goal:
                L=[]
                while P[c]: d,c0=P[c]; L.append(d); c=c0
                return L[::-1]
            for d,(a,b) in D.items():
                t=(c[0]+a,c[1]+b)
                if t in P or t in block or t in E or bad.get((c,d),0)>2 or not(s.free(*t) or t in goal and not near): continue
                P[t]=(d,c); q.append(t)
        return None
    def reach(s):
        me=s.pos; P={me}; q=[me]
        for c in q:
            for a,b in D.values():
                t=(c[0]+a,c[1]+b)
                if t not in P and s.free(*t): P.add(t); q.append(t)
        return P
    def step(s,d):
        """one tile; None: another map"""
        p=s.p; m=s.map; a=s.pos; t=(a[0]+D[d][0],a[1]+D[d][1]); i=0 if D[d][0] else 1; j=1-i; want=t[j]*16; k='left' if j==0 else 'up'; still=0; last=s.px
        for _ in range(14):
            e=s.px[j]-want
            if abs(e)<=1: break
            p.run(k if e>0 else REV[k],1)
            if s.map!=m: return None
        for _ in range(40):
            p.run(d,1)
            if s.map!=m: return None
            if s.pos==t and abs(s.px[i]-t[i]*16)<=2: return True
            still=still+1 if s.px==last else 0; last=s.px
            if still>8: break
        if s.pos!=t: b=s.bad.setdefault(m,{}); b[a,d]=b.get((a,d),0)+1
        return s.pos==t
    RUSH={0x151:'down right'}          # rooms where somebody leaps at him in the doorway: keep running as he comes in
    def go(s,dst,near=False,lim=400):
        V={}
        for _ in range(lim):
            m=s.map
            if s.pos==dst: return 'ok'
            w=s.path(dst,near)
            if w is None: return 'noway'
            if not w: return 'ok'
            v=(s.pos,w[0]); V[v]=V.get(v,0)+1
            if V[v]>3: s.bad.setdefault(m,{})[v]=9; V[v]=0; continue          # going in circles, as between two jumps over one hole
            if s.step(w[0]) is None: s.p.run(s.RUSH.get(s.map,''),190 if s.map in s.RUSH else 90); return 'map'
        return 'stuck'
    def leave(s,k=None,to=None):
        m=s.map; best=None
        for i,(x,y,w,h,t,*_) in enumerate(exits(m)):
            if k is not None and i!=k or to is not None and t!=to: continue
            for q in ((x+a,y+b) for a in range(w) for b in range(h)):
                L=s.path(q)
                if L is not None and (best is None or len(L)<best[0]): best=(len(L),q)
        if best is None:          # a closed door: stand before it, open it with A
            for i,(x,y,w,h,t,*_) in enumerate(exits(m)):
                if k is not None and i!=k or to is not None and t!=to: continue
                for q in ((x+a,y+b) for a in range(w) for b in range(h)):
                    for d,(a,b) in D.items():
                        for n in (1,2):
                            z=(q[0]-a*n,q[1]-b*n)
                            if s.path(z) is None: continue
                            s.go(z); s.p.run(d,6); s.p.run('',4); s.p.run('a',5); s.p.run('',50)
                            if s.boxed(): s.text(); return 'closed'
                            for _ in range(12):
                                s.p.run(d,10)
                                if s.map!=m: break
                            if s.map!=m: s.p.run('',120); s.log('door %x -> %x'%(m,s.map),s.pos); return True
            return 'noway'
        q=best[1]; X={(x+a,y+b) for x,y,w,h,*_ in exits(m) for a in range(w) for b in range(h)}
        for n in range(3):
            r=s.go(q)
            if s.map!=m: break
            if s.pos!=q:          # a closed door: from the tile before it, A
                for d,(a,b) in D.items():
                    if (s.pos[0]+a,s.pos[1]+b)==q or (s.pos[0]+2*a,s.pos[1]+2*b)==q:
                        s.p.run(d,6); s.p.run('',4); s.p.run('a',5); s.p.run('',50)
                        if s.boxed(): s.text(); s.story(); return 'closed'
                        for _ in range(12):
                            s.p.run(d,10)
                            if s.map!=m: break
                        break
                s.bad.pop(m,None)
            else:
                for d in sorted(D,key=lambda d:((q[0]+D[d][0],q[1]+D[d][1]) not in X,s.free(q[0]+D[d][0],q[1]+D[d][1]))):
                    if s.map!=m: break
                    z=s.px; s.p.run(d,24); s.p.run('',4)
                    if s.map==m and s.px!=z: s.go(q)
            if s.map!=m: break
        if s.map!=m: s.p.run(s.RUSH.get(s.map,''),190 if s.map in s.RUSH and r!='map' else 120); s.log('exit %x -> %x'%(m,s.map),s.pos); return True
        return r
    # -- text boxes: letters are drawn 12 pixels wide into the third layer; the script knows them by their shape
    FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tnfont.json'); font=None; new={}
    def boxed(s):
        m=np.asarray(s.p.vram[0x6800:0x7000])&0x3ff; q=np.nonzero(m==0x10)[0]
        for i in q:
            i=int(i)
            if i+1<0x800 and m[i+1]==0x11 and i+32<0x800 and m[i+32]==0x13: return divmod(i,32)
        return None
    def _px(s,t):
        a=0x7000+t*8; v=np.asarray(s.p.vram[a:a+8]).astype(np.int32)[:,None]; k=np.arange(8)[None,:]
        return ((v>>(7-k)&1)|((v>>(15-k)&1)<<1)).astype(np.uint8)
    def words(s):
        if s.font is None: TN.font=json.load(open(s.FONT,encoding='utf-8')) if os.path.exists(s.FONT) else {}
        b=s.boxed()
        if not b: return ''
        y0,x0=b; m=np.asarray(s.p.vram[0x6800:0x7000]).reshape(-1,32)&0x3ff; w=1
        while x0+w<32 and m[y0,x0+w]!=0x12: w+=1
        L=[]; y=y0+1
        while y+1<64 and m[y,x0]==0x13:
            a=np.vstack([np.hstack([s._px(int(t)) for t in m[y+k,x0+1:x0+w]]) for k in (0,1)]); o=''
            for i in range(a.shape[1]//12):
                g=a[:,i*12:i*12+12]
                if not (g==1).any(): o+=' '; continue
                h=''.join('%03x'%int(''.join('1' if v==1 else '0' for v in q),2) for q in g); c=s.font.get(h)
                if c is None: s.new.setdefault(h,1); c='~'
                o+=c
            L.append(o.rstrip()); y+=2
        return ' / '.join(x for x in L if x)
    def page(s):
        """wait until the page is complete, turn it; returns what it said"""
        t=None; same=0
        for _ in range(60):
            s.p.run('',6); w=s.words()
            if not s.boxed(): break
            same=same+1 if w==t else 0; t=w
            if same>=3: break
        if t and '~' in t and s.hints: s.learn(); t=s.words()
        if t: s.log('   "%s"'%t); s.p.look()
        s.p.run('a',4)
        for _ in range(20):
            s.p.run('',4)
            if not s.boxed() or s.words()!=t: break
        return t or ''
    def text(s,n=60):
        o=[]
        while s.boxed() and n: o.append(s.page()); n-=1
        return o
    # -- people
    def busy(s):
        """does the hero obey? (tries a few steps)"""
        for d in ('left','right','up','down'):
            q=s.px; m=s.map; s.p.run(d,3)
            if s.map!=m: return False
            if s.px!=q: return False
        return True
    def story(s,until=None,lim=20000):
        """watch a scene and turn its pages until the hero obeys again"""
        t=s.p.f; q=0
        while s.p.f-t<lim:
            if until and until(): return True
            if s.boxed(): s.page(); q=0; continue
            s.p.run('',10); q+=1
            if q>=6 and not until and not s.busy(): return True
        return False
    def people(s): return [o for o in s.objects() if o['h']==0 and o['t'] in s.reach_near(o['t']) ]
    def reach_near(s,t):
        Rr=s.reach(); return {t} if any((t[0]+a,t[1]+b) in Rr for a,b in list(D.values())+[(0,2),(0,-2),(2,0),(-2,0)]) else set()
    def talk(s,a):
        """speak to the object at address a, wherever it walks"""
        for _ in range(6):
            o=next((o for o in s.objects() if o['a']==a),None)
            if o is None: return False
            x,y=o['t']; c=[]
            for d,(i,j) in D.items():
                for k in (1,2):
                    q=(x-i*k,y-j*k)
                    if k==2 and s.free(x-i,y-j): continue
                    if any(X<=q[0]<X+w and Y<=q[1]<Y+h for X,Y,w,h,*_ in exits(s.map)): continue
                    L=s.path(q)
                    if L is not None: c.append((len(L)+k,q,d))
            if not c: return False
            _,q,d=min(c); r=s.go(q,lim=len(s.path(q) or [])+6)
            if r=='map': return False
            s.p.run(d,4); s.p.run('',4); s.p.run('a',4)
            for _ in range(12):
                s.p.run('',5)
                if s.boxed(): return s.text() or True
        return False
    def chat(s,until=None):
        m=s.map; seen=set(); n=0
        while s.map==m and not(until and until()):
            c=[o for o in s.objects() if o['a'] not in seen and not o['f']&0x8000 and not o['f']&0x0400 and s.reach_near(o['t'])]
            if not c: break
            me=s.pos; o=min(c,key=lambda o:abs(o['t'][0]-me[0])+abs(o['t'][1]-me[1])); seen.add(o['a']); w=s.talk(o['a'])
            if w: n+=1; s.story()
        return n
    def shapes(s):
        """the letters of the open page as (shape, line, column)"""
        y0,x0=s.boxed(); m=np.asarray(s.p.vram[0x6800:0x7000]).reshape(-1,32)&0x3ff; w=1; L=[]
        while x0+w<32 and m[y0,x0+w]!=0x12: w+=1
        y=y0+1; n=0
        while y+1<64 and m[y,x0]==0x13:
            a=np.vstack([np.hstack([s._px(int(t)) for t in m[y+k,x0+1:x0+w]]) for k in (0,1)])
            for i in range(a.shape[1]//12):
                g=a[:,i*12:i*12+12]
                if (g==1).any(): L.append((''.join('%03x'%int(''.join('1' if v==1 else '0' for v in q),2) for q in g),n,i))
            y+=2; n+=1
        return L
    hints=()
    def learn(s):
        """fill gaps in the alphabet from solved pages (hints: pages with the lines divided by ' / ')"""
        w=s.words()
        if '~' not in w: return
        for h in s.hints:
            if len(h)==len(w) and all(a==b or a=='~' for a,b in zip(w,h)):
                T=h.split(' / ')
                for g,n,i in s.shapes():
                    if g not in s.font and n<len(T) and i<len(T[n]): s.font[g]=T[n][i]
                json.dump(s.font,open(s.FONT,'w',encoding='utf-8'),ensure_ascii=False,indent=0); return
    def tour(s,home,skip=(),T=45,until=None):
        """into every house from the map home, speaking to everybody"""
        import time; t0=time.time(); seen=set(skip)
        while time.time()-t0<T and not(until and until()):
            if s.map!=home:
                if s.leave(to=home) is not True: s.log('no way back from %x'%s.map,s.pos); return seen
                s.story()
            c=[(len(L),e[4]) for e in exits(home) if e[4]>0 and e[4] not in seen for L in [s.path((e[0],e[1]))] if L is not None]
            if not c: break
            m=min(c)[1]; seen.add(m); r=s.leave(to=m); s.story()
            if s.map==home: s.log('not into %x:'%m,r); continue
            s.log('== in %x'%s.map); s.chat(until=until); s.story()
        return seen
    def explore(s,skip=(),T=45,until=None,talk=True):
        """through all rooms that hang together, nearest unvisited exit first, speaking to everybody; skip: maps not to enter"""
        import time; t0=time.time(); done=set(); G={}; no={}
        while time.time()-t0<T and not(until and until()):
            m=s.map
            if m not in done:
                done.add(m); s.log('== in %x'%m,s.pos)
                G[m]={e[4] for e in exits(m) if e[4]>0 and e[4] not in skip}
                if talk: s.chat(until=until); s.story()
                if s.map!=m: continue
            G[m]={e[4] for e in exits(m) if e[4]>0 and e[4] not in skip and no.get((m,e[4]),0)<2}
            Q=[(m,None)]; P={m:None}; goal=None          # next room on the way to one not yet seen
            for c,_ in Q:
                if c not in done: goal=c; break
                for t in sorted(G.get(c,())):
                    if t not in P: P[t]=c; Q.append((t,c))
            if goal is None: s.log('all seen',[hex(x) for x in done]); return True
            while P[goal]!=m: goal=P[goal]
            r=s.leave(to=goal)
            if s.map==m: no[m,goal]=no.get((m,goal),0)+1; s.log('no way %x -> %x'%(m,goal),r,s.pos)
            s.story()
        return False
    def talk(s,a,n=70):
        """follow the object at address a until it is within reach, then speak to it"""
        m=s.map; hit=0
        for _ in range(n):
            o=next((o for o in s.objects() if o['a']==a),None)
            if o is None or s.map!=m: return False
            hx,hy=s.w(0x1000),s.w(0x1002); dx,dy=o['x']-hx,o['y']-hy
            if abs(dx)<=22 and abs(dy)<=22 and min(abs(dx),abs(dy))<=10:
                d=('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up'); s.p.run(d,3); s.p.run('',2); s.p.run('a',4); hit+=1
                for _ in range(8):
                    s.p.run('',4)
                    if s.boxed(): return s.text() or True
                if hit>4: return False
                continue
            x,y=o['t']; X=exits(m); c=[]
            for i,j in list(D.values()):
                for k in (1,2,3):          # 2, 3: over a counter
                    q=(x+i*k,y+j*k)
                    if k>1 and s.free(x+i,y+j): break
                    if any(u<=q[0]<u+w and v<=q[1]<v+h for u,v,w,h,*_ in X): continue
                    L=s.path(q)
                    if L is not None: c.append((len(L)+3*k,L,(-i,-j),k)); break
            if not c: return False
            _,L,(i,j),k=min(c,key=lambda z:z[0])
            if L: s.step(L[0]); continue
            d=next(d for d,v in D.items() if v==(i,j)); s.p.run(d,4); s.p.run('',2); s.p.run('a',4); hit+=1
            for _ in range(8):
                s.p.run('',4)
                if s.boxed(): return s.text() or True
            if hit>4: return False
        return False
    def busy(s):
        """does the hero not obey? (tries a few steps, never towards an exit)"""
        X={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)}; me=s.pos
        for d in ('up','left','right','down'):
            if any((me[0]+D[d][0]*k,me[1]+D[d][1]*k) in X for k in (1,2)): continue
            q=s.px; m=s.map; s.p.run(d,5)
            if s.map!=m or s.px!=q: return False
        return True
    def folk(s):
        """who can be spoken to: not marks on doormats, not his own shadow"""
        X={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)}
        return [o for o in s.objects() if not o['f']&0x8400 and not(o['f']&0x4000 and not o['f']&0x1000) and o['pc'] not in(0x84a917,) and o['t'] not in X and s.reach_near(o['t'])]
    def chat(s,until=None):
        m=s.map; seen=set(); n=0
        while s.map==m and not(until and until()):
            c=[o for o in s.folk() if o['a'] not in seen]
            if not c: break
            me=s.pos; o=min(c,key=lambda o:abs(o['t'][0]-me[0])+abs(o['t'][1]-me[1])); seen.add(o['a']); w=s.talk(o['a'])
            if w: n+=1; s.story()
        return n
    def caption(s):
        """text without a frame, drawn straight onto the picture"""
        if s.font is None: TN.font=json.load(open(s.FONT,encoding='utf-8')) if os.path.exists(s.FONT) else {}
        m=np.asarray(s.p.vram[0x6800:0x6c00]).reshape(-1,32)&0x3ff; L=[]; y=0
        while y<31:
            X=[x for x in range(31) if m[y,x]>=0x60 and m[y+1,x]==m[y,x]+1]
            if len(X)<3: y+=1; continue
            x0=X[0]; a=np.vstack([np.hstack([s._px(int(t)) for t in m[y+k,x0:32]]) for k in (0,1)]); o=''
            for i in range(a.shape[1]//12):
                g=a[:,i*12:i*12+12]
                if not (g==1).any(): o+=' '; continue
                h=''.join('%03x'%int(''.join('1' if v==1 else '0' for v in q),2) for q in g); o+=s.font.get(h,'~')
            L.append(o.rstrip()); y+=2
        return ' / '.join(L)
    def voice(s):
        """turn the pages of a text without a frame, if one is waiting"""
        c=s.caption()
        if len(c)<4: return False
        for _ in range(40):
            s.p.run('',8); d=s.caption()
            if d.rstrip('»~')==c.rstrip('»~'): break
            c=d
        s.log('   (%s)'%c); s.p.look(); s.p.run('a',4)
        for _ in range(20):
            s.p.run('',4)
            if s.caption().rstrip('»~')!=c.rstrip('»~'): break
        return True
    def story(s,until=None,lim=20000):
        """watch a scene and turn its pages until the hero obeys again"""
        t=s.p.f; q=0; got=False
        while s.p.f-t<lim:
            if until and until(): return True
            if s.boxed(): s.page(); q=0; got=True; continue
            if s.voice(): q=0; got=True; continue
            s.p.run('',10); q+=1
            if q>=6 and not until and not s.busy():
                if not got: return True
                got=False; q=-9          # after a text once more, later: a pause between two parts of a scene looks the same (Lon's tale of his brother)
        return False
    # -- the world map (one large picture; walked by waypoints in pixels)
    def sail(s,pts,lim=2500):
        """over the world map along waypoints"""
        m=s.map
        for x,y in pts:
            t=s.p.f; still=0
            while s.p.f-t<lim:
                a=s.px; dx,dy=x-a[0],y-a[1]
                if s.map!=m: s.p.run('',120); s.story(); return True
                if abs(dx)<6 and abs(dy)<6: break
                k=[]
                if abs(dx)>4: k.append('right' if dx>0 else 'left')
                if abs(dy)>4: k.append('down' if dy>0 else 'up')
                s.p.run(' '.join(k),4)
                still=still+1 if s.px==a else 0
                if still>20: s.log('stuck at',a,'on the way to',(x,y)); return False
        return True
    # -- fighting
    def foes(s): return [o for o in s.objects() if o['f']&0x200 and not o['f']&0x8000]
    def near(s,o):
        """step towards an object along a free way; True when it is within the spear's reach"""
        hx,hy=s.w(0x1000),s.w(0x1002); dx,dy=o['x']-hx,o['y']-hy
        if (abs(dx)<=38 and abs(dy)<=10) or (abs(dy)<=38 and abs(dx)<=10): return True
        x,y=o['t']; c=[]
        for i,j in D.values():
            for k in (1,2):
                q=(x+i*k,y+j*k)
                if not s.free(*q): break
                L=s.path(q)
                if L is not None: c.append((len(L)+k,L))
        if not c: return None
        L=min(c,key=lambda z:z[0])[1]
        if L: s.step(L[0])
        else: s.p.run(('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up'),4)
        return False
    hp=property(lambda s:s.w(0x65d))
    def heal(s):
        # test aid: the hero does not die. Everything else is played
        if s.p.god: return
        m=s.w(s.MHP)
        if 0<m<1000 and s.hp<m: s.p.poke(0x65d,[m&255,m>>8])
    MHP=0x65f
    def hit(s,o):
        """one thrust at an object within reach"""
        hx,hy=s.w(0x1000),s.w(0x1002); dx,dy=o['x']-hx,o['y']-hy; d=('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up')
        s.p.run(d,2); s.p.run('a',3); s.p.run('',11)
    MHP=0x69c
    def objects(s):
        """the living objects: the game chains them (+2C before, +2E after)"""
        A=[]; 
        for k in (0x2c,0x2e):
            a=s.w(0x1000+k); n=0
            while 0x1000<a<0x2000 and a not in A and n<70: A.append(a); a=s.w(a+k); n+=1
        return [dict(a=a,x=s.w(a),y=s.w(a+2),t=(s.w(a)>>4,(s.w(a+2)-1)>>4),f=s.w(a+4),g=s.w(a+6),pc=(s.w(a+0xc)&0xff)<<16|s.w(a+0xa),h=s.w(a+0x26)) for a in sorted(A)]
    def fight(s,lim=9000,only=None):
        """beat what can be reached; returns how many are left"""
        t=s.p.f; m=s.map; tired={}
        while s.p.f-t<lim and s.map==m:
            s.heal()
            if s.boxed(): s.text(); continue
            F=[o for o in s.foes() if tired.get(o['a'],0)<40 and (only is None or only(o))]
            if not F: break
            hx,hy=s.w(0x1000),s.w(0x1002); done=False
            for o in sorted(F,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy))[:4]:
                r=s.near(o)
                if r is None: continue
                done=True
                if r: s.hit(o); tired[o['a']]=tired.get(o['a'],0)+1
                break
            if not done: s.p.run('',10); tired={**tired,**{o['a']:tired.get(o['a'],0)+1 for o in F}}
        return len(s.foes())
    def chests(s): return [o for o in s.objects() if o['pc'] in s.CHEST]
    CHEST=set()
    seen=set()
    def dungeon(s,stop=lambda:False,skip=(),T=45):
        """fight through a dungeon: clear the room, then on to a room not yet seen, else by the least used exit, until stop()"""
        import time; t0=time.time(); used={}; shut={}
        while time.time()-t0<T:
            if stop(): return True
            m=s.map; s.seen.add(m); n=s.fight(lim=9000); s.story(); s.loot(); s.guardners(); s.statues(); s.switches(); s.blocks() and (s.fight(lim=9000),s.switches()); s.doors()
            if s.map!=m: continue
            c=[]
            for i,(x,y,w,h,t,*_) in enumerate(exits(m)):
                if t in skip: continue
                L=[s.path((x+a,y+b)) for a in range(w) for b in range(h)]; L=[len(z) for z in L if z is not None]
                c.append(((used.get((m,i),0)>0)+(t in s.seen)*.5,used.get((m,i),0)+(0 if L else 1),min(L) if L else 999,i,t))
            if not c: s.log('no exit',hex(m)); return False
            _,u,l,i,t=min(c); used[m,i]=used.get((m,i),0)+1; r=s.leave(k=i); s.log('%x: %d left, exit %d to %x: %s'%(m,n,i,t,r),s.pos,s.hp)
            if s.map==m:          # a gate that is still rising
                s.p.run('',240); s.bad.pop(m,None); s.story(); shut[i]=shut.get(i,0)+1
                if shut[i]<3: s.log('patrol',s.patrol(),'souls',s.souls()); s.p.run('',200); s.story()
                if shut[i]>3: s.log('shut:',hex(m),i); return False
            s.story()
        return stop()
    def patrol(s,stop=lambda:False,gap=8):
        """over the whole floor, fighting whatever wakes up"""
        m=s.map; left=[q for q in s.reach() if q[0]%gap==gap//2 and q[1]%gap==gap//2]; n=0
        while left and s.map==m and not stop():
            me=s.pos; q=min(left,key=lambda q:abs(q[0]-me[0])+abs(q[1]-me[1])); left.remove(q)
            for _ in range(80):
                s.heal(); F=[o for o in s.foes() if abs(o['x']-s.w(0x1000))<130 and abs(o['y']-s.w(0x1002))<110]
                if F: a=len(F); s.fight(lim=1500); n+=1
                L=s.path(q)
                if not L or s.map!=m: break
                for d in L[:5]:
                    if s.step(d) is None: return n
        return n
    def souls(s):
        """speak to the freed souls of the towers"""
        n=0; m=s.map
        for o in [o for o in s.objects() if o['pc'] in s.SOUL]:
            x,y=o['t']; q=min(((len(L),z) for z in ((x,y+1),(x,y),(x,y-1),(x-1,y),(x+1,y),(x,y+2)) for L in [s.path(z)] if L is not None),default=None)
            if q is None: continue
            s.go(q[1]); hit=False
            for _ in range(6):
                o2=next((z for z in s.objects() if z['a']==o['a']),None)
                if o2 is None: break
                dx,dy=o2['x']-s.w(0x1000),o2['y']-s.w(0x1002); d=('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up')
                s.p.run(d,5); s.p.run('',3); s.p.run('a',5); s.p.run('',40)
                if s.boxed() or len(s.caption())>4: s.story(); n+=1; break
        return n
    SOUL={0x90f8bb}
    def dungeon(s,stop=lambda:False,skip=(),T=45):
        """fight through a dungeon: clear the room, then by an exit not yet used, else by the least used one, until stop(). At a shut gate: patrol until it opens"""
        import time; t0=time.time(); used={}; F0=s.p.f
        while time.time()-t0<T and s.p.f-F0<250000:
            if stop(): return True
            if s.auto and getattr(s,'_am',None)!=s.map: s._am=s.map; s.p.save(s.auto)          # so that a long exploration can be taken up again
            s.aside(); m=s.map; s.seen.add(m); n=s.fight(lim=9000); s.story(); s.loot(); s.guardners(); s.statues(); s.switches(); s.blocks() and (s.fight(lim=9000),s.switches()); s.doors(); (s.pods()+s.fish()+s.rocks()+s.crush()) and s.loot(); (m,'chat') in s.pushed or s.map!=m or (s.pushed.add((m,'chat')),s.chat())
            if s.map!=m: continue
            c=[]
            for i,(x,y,w,h,t,*_) in enumerate(exits(m)):
                if t in skip or w*h>200: continue
                L=[s.path((x+a,y+b)) for a in range(w) for b in range(h)]; L=[len(z) for z in L if z is not None]
                if L: c.append((used.get((m,i),0),t in s.seen,min(L),i,t))
            if not c or min(z[0] for z in c)>0:          # the bold chance: down into the abyss
                for i,(x,y,w,h,t,*_) in enumerate(exits(m)):
                    if w*h>200 and t not in skip and used.get((m,i),0)<4:
                        used[m,i]=used.get((m,i),0)+1
                        if s.plunge(i) is True: s.story(); break
                if s.map!=m: continue
            if not c: s.log('no exit',hex(m),s.pos); s.patrol(); s.souls(); s.story(); used[m]=used.get(m,0)+1; 
            if not c and used[m]>3: return False
            if not c: continue
            u,_,l,i,t=min(c); r=s.leave(k=i) if exits(m)[i][2]*exits(m)[i][3]<20 else s.plunge(i)
            for g in (8,6,5,4):
                if s.map!=m: break
                a=s.patrol(gap=g); s.p.run('',120); b=s.souls(); s.story(); s.p.run('',200); s.bad.pop(m,None); r=s.leave(k=i); s.log('gate %x: %d fights, %d souls'%(m,a,b),r)
            used[m,i]=used.get((m,i),0)+(1 if s.map!=m else 3); s.log('%x: exit %d to %x: %s'%(m,i,t,r),s.pos,'hp',s.hp)
            if s.map!=m:
                for j,e in enumerate(exits(s.map)):
                    if e[4]==m and abs(e[0]-s.pos[0])+abs(e[1]-s.pos[1])<6: used[s.map,j]=used.get((s.map,j),0)+1
            s.story()
        return stop()
    def trek(s,goal,lim=60000,wall=None,cell=16):
        """over the world map to a place (px) without knowing the ground: plan, walk, note what blocks, plan again. Entrances on the way are avoided. -> the way walked"""
        import heapq
        m=s.map; wall=set() if wall is None else wall; t0=s.p.f; way=[s.px]; gx,gy=goal[0]//cell,goal[1]//cell; N=1024//cell; slid={}
        hot=set(); warm=set(); a=s.px
        for e in exits(m):
            if e[0]*16-8<=goal[0]<=(e[0]+e[2])*16+8 and e[1]*16-8<=goal[1]<=(e[1]+e[3])*16+8: continue
            z=lambda r:{(x,y) for x in range((e[0]*16-r)//cell,((e[0]+e[2])*16+r-1)//cell+1) for y in range((e[1]*16-r)//cell,((e[1]+e[3])*16+r-1)//cell+1)}
            hot|=z(2); warm|=z(14)
        import time; T0=time.time()
        G=(np.asarray(s.p.vram[:0x4000]).astype(np.uint16)&0xff).reshape(128,128); K=lambda q:int(G[q[1]*cell//8%128,q[0]*cell//8%128])<<8|int(G[(q[1]*cell//8+1)%128,(q[0]*cell//8+1)%128])
        good,evil=s.SOIL.setdefault(m,(set(),{})); again=0
        for u,v in wall: evil[K(v)]=evil.get(K(v),0)+1
        def soil(q):
            k=K(q); return 0 if k in good else 25 if evil.get(k,0)>1 else 2
        while s.p.f-t0<lim and time.time()-T0<s.TREK:
            c=(s.px[0]//cell,s.px[1]//cell); good.add(K(c))
            if abs(c[0]-gx)<=1 and abs(c[1]-gy)<=1: return way
            Q=[(0,0,c,None)]; came={}; n=0
            while Q:
                f,g,q,b=heapq.heappop(Q)
                if q in came: continue
                came[q]=b
                if q==(gx,gy): break
                for d in D.values():
                    r=((q[0]+d[0])%N,(q[1]+d[1])%N)
                    if r in came or r in hot or (q,r) in wall: continue
                    h=sum(min(abs(u-v),N-abs(u-v)) for u,v in zip(r,(gx,gy)))
                    near_=sum(((r[0]+i,r[1]+j),r) in wall or (r,(r[0]+i,r[1]+j)) in wall for i,j in D.values())
                    n+=1; near_+=20*(r in warm)+3*soil(r); heapq.heappush(Q,(g+1+near_*.3+h,g+1+near_*.3,r,q))
            if (gx,gy) not in came:
                again=again+1
                if again>4: s.log('no way over the map to',goal,'from',s.px); return None
                wall.clear(); slid.clear(); continue          # some of the notes must be wrong: once more from scratch
            L=[(gx,gy)]
            while came[L[-1]] is not None: L.append(came[L[-1]])
            for q in L[::-1][1:]:
                o=(s.px[0]//cell,s.px[1]//cell)
                if o==q: continue
                d=((q[0]-o[0]+N//2)%N-N//2,(q[1]-o[1]+N//2)%N-N//2)
                if d not in D.values(): break
                b=next(k for k,v in D.items() if v==d); still=0; e=s.px
                while (s.px[0]//cell,s.px[1]//cell)==o and still<8:
                    s.p.run(b,3); still=still+1 if s.px==e else 0; e=s.px
                    if s.map!=m: s.p.run('',120); s.story(); return way
                if (s.px[0]//cell,s.px[1]//cell)!=q:
                    slid[o,q]=slid.get((o,q),0)+(3 if still>=8 else 1)
                    if slid[o,q]>=3: wall|={(o,q)}; evil[K(q)]=evil.get(K(q),0)+1
                    break
                way.append(s.px); good.add(K(q))
        s.log('trek: out of time at',s.px); return None
    def fight(s,lim=12000,only=None):
        """beat what can be reached; returns how many are left"""
        t=s.p.f; m=s.map; tired={}
        while s.p.f-t<lim and s.map==m:
            s.heal()
            if s.boxed(): s.text(); continue
            F=[o for o in s.foes() if tired.get(o['a'],0)<90 and (only is None or only(o))]
            if not F: break
            hx,hy=s.w(0x1000),s.w(0x1002); done=False
            for o in sorted(F,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy))[:4]:
                dx,dy=o['x']-hx,o['y']-hy
                if abs(dx)<100 and abs(dy)<100 and tired.get(o['a'],0)%8>3:          # one that hovers about: straight after it
                    if abs(dx)<40 and abs(dy)<40 and min(abs(dx),abs(dy))<14: s.hit(o)
                    else:
                        d=('right' if dx>0 else 'left') if abs(dx)>=14 and (abs(dx)<abs(dy) or abs(dy)<14) else ('down' if dy>0 else 'up'); s.p.run(d if s.inside(d) else '',6)
                    tired[o['a']]=tired.get(o['a'],0)+.5; done=True; break
                r=s.near(o)
                if r is None: continue
                done=True
                if r: s.hit(o); tired[o['a']]=tired.get(o['a'],0)+1
                else: tired[o['a']]=tired.get(o['a'],0)+.1
                break
            if not done: s.p.run('',10); tired={**tired,**{o['a']:tired.get(o['a'],0)+3 for o in F}}
        return len(s.foes())
    STATUE={0x909847:('right',-2),0x9098b6:('left',1),0x90992a:('left',2),0x909994:('right',-2)}
    def statues(s):
        """statues with a jewel that hold back a waterfall: push for a second"""
        n=0
        for o in s.objects():
            if o['pc'] in s.STATUE:
                d,k=s.STATUE[o['pc']]; q=(o['t'][0]+k,o['t'][1])
                if s.go(q)=='ok': s.p.run(d,110); s.p.run('',200); s.story(); n+=1; s.log('statue pushed at',o['t'])
        return n
    SWITCH={0x9099cb,0x9099f5,0x909a1f,0x909a49,0x909a73,0x909a9d}
    def switches(s):
        """floor switches not yet stepped on"""
        n=0
        for o in s.objects():
            if o['pc'] in s.SWITCH and s.map!=0x110:          # (110: levers of the planks, see planks())
                x,y=o['t']
                for q in ((x,y+1),(x,y+2),(x,y)):
                    if s.go(q)!='ok': continue
                    s.p.run('up',30); s.p.run('',6); s.p.run('a',5); s.p.run('',120); s.story(); n+=1; s.log('switch',o['t'],hex(o['pc']),any(z['pc']==o['pc'] for z in s.objects()) and 'not moved' or 'thrown'); break
        return n
    BLOCK={0x90fa1d}
    PUSH={(0x14f,(8,10)):'left'}
    def blocks(s):
        """blocks in the way: push one when ground not yet reachable lies behind it"""
        n=0
        for _ in range(6):
            R_=s.reach(); c=None
            for o in s.objects():
                if o['pc'] not in s.BLOCK or (s.map,o['t']) in s.pushed: continue
                x,y=o['t']
                for d,(a,b) in D.items():
                    for q in ((x-a,y-b),(x-2*a,y-2*b)):
                        z=[(x+a*k,y+b*k) for k in (1,2,3)]
                        if q in R_ and z[0] not in R_ and s.free(*z[0]) or q in R_ and z[1] not in R_ and s.free(*z[1]): c=c or (o['t'],q,d)
            for (m,t),d in s.PUSH.items():          # those that must go although the ground behind can be reached another way
                q=(t[0]-D[d][0],t[1]-D[d][1])
                if m==s.map and (m,t) not in s.pushed and any(o['t']==t and o['pc'] in s.BLOCK for o in s.objects()) and s.path(q) is not None: c=(t,q,d)
            if not c: return n
            t,q,d=c; s.pushed.add((s.map,t)); a=s.go(q); s.p.run(d,110); s.p.run('',60); s.story(); n+=1; s.log('block pushed at',t,d,a,s.pos,'now',len(s.reach()),'tiles')
        return n
    pushed=set()
    # -- abysses: jumps over two tiles, and rafts that slide into the middle
    RAFT={0x909f0c:-64,0x909f33:64,0x909f27:0,0x909f4e:0,0x909f1b:0}
    def rafts(s):
        """tile -> place of the raft (px) once it has come"""
        A=[o for o in s.objects() if o['pc']>>8==0x909f and o['pc']&0xff<0x5f]
        if not A: return {}
        T={}; c=[o['x']+s.RAFT[o['pc']] for o in A if o['pc'] in s.RAFT]
        for o in A:
            x=o['x']+s.RAFT[o['pc']] if o['pc'] in s.RAFT else max(set(c),key=c.count) if c else o['x']
            T[x>>4,o['y']>>4]=(o['a'],x)
        return T
    _path0=path; _step0=step
    def ways(s):
        """a function: tile -> the steps from it, with jumps and rafts"""
        rf=s.rafts(); hole=lambda t:s.kind(*t)==10 and t not in rf
        fr=lambda t:s.free(*t) or t in rf
        def f(c):
            for d,(a,b) in D.items():
                t=(c[0]+a,c[1]+b)
                if fr(t): yield d,t
                elif hole(t) and c not in rf:
                    for n in (2,3):
                        z=(c[0]+a*n,c[1]+b*n)
                        if s.free(*z) and s.free(c[0]-a,c[1]-b) and (n==3 or s.free(z[0]+a,z[1]+b)): yield 'J'+d,(z[0]+a*(3-n),z[1]+b*(3-n)); break
                        if not hole(z): break
        return f
    def reach(s):
        me=s.pos; P={me}; q=[me]; f=s.ways()
        for c in q:
            for d,t in f(c):
                if t not in P: P.add(t); q.append(t)
        return P
    def path(s,dst,near=False,block=()):
        L=s._path0(dst,near,block)
        if L is not None: return L
        me=s.pos; goal={dst} if not near else {(dst[0]+a,dst[1]+b) for a,b in D.values()}; bad=s.bad.get(s.map,{}); E={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)}-goal
        P={me:None}; q=[me]; f=s.ways()
        for c in q:
            if c in goal:
                L=[]
                while P[c]: d,c0=P[c]; L.append(d); c=c0
                return L[::-1]
            y=list(f(c))+([(d,(c[0]+a,c[1]+b)) for d,(a,b) in D.items() if (c[0]+a,c[1]+b) in goal] if not near else [])
            for d,t in y:
                if t in P or t in block or t in E or bad.get((c,d),0)>2: continue
                P[t]=(d,c); q.append(t)
        return None
    def step(s,d):
        if d[0]!='J':
            a=s.pos; t=(a[0]+D[d][0],a[1]+D[d][1]); rf=s.rafts() if s.kind(*t)==10 else {}
            if t in rf:          # wait for the raft
                for _ in range(80):
                    x=s.w(rf[t][0])
                    if abs(x-t[0]*16)<=6: break
                    s.p.run('',4)
                else: b=s.bad.setdefault(s.map,{}); b[a,d]=b.get((a,d),0)+1; return False
            return s._step0(d)
        d=d[1:]; m=s.map; a=s.pos; i=0 if D[d][0] else 1; v=D[d][i]; j=1-i
        for _ in range(12):          # in the middle of the tile, across
            e=s.px[j]-a[j]*16
            if abs(e)<=1: break
            s.p.run(('left' if j==0 else 'up') if e>0 else ('right' if j==0 else 'down'),1)
        for _ in range(30):
            if (s.px[i]-a[i]*16)*v>=(14 if d=='down' else 3): break
            s.p.run(d,1)
        s.p.run(d+' b',5); y=s.px[i]
        for _ in range(60):
            s.p.run(d,1)
            if s.map!=m: return None
            if (s.px[i]-a[i]*16)*v>=46: break
        s.p.run('',26)
        ok=(s.pos[i]-a[i])*v>=2
        if not ok: b=s.bad.setdefault(m,{}); b[a,'J'+d]=b.get((a,'J'+d),0)+1.5; s.p.run('',60)
        return ok
    def tree(s):
        """every way from here, once per place and moment"""
        bad=s.bad.get(s.map,{}); key=(s.map,s.pos,s.p.f,sum(bad.values()),s.calm)
        if getattr(s,'_tr',(None,))[0]==key: return s._tr[1]
        me=s.pos; E={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)}
        P={me:None}; q=[me]; f=s.ways()
        for c in q:
            for d,t in f(c):
                if t in P or t in E or bad.get((c,d),0)>2: continue
                P[t]=(d,c); q.append(t)
        s._tr=(key,P); return P
    def path(s,dst,near=False,block=()):
        if block: return s._path0(dst,near,block)
        P=s.tree(); goal=[dst] if not near else [(dst[0]+a,dst[1]+b) for a,b in D.values()]; best=None; bad=s.bad.get(s.map,{})
        def back(c):
            L=[]
            while P[c]: d,c0=P[c]; L.append(d); c=c0
            return L[::-1]
        for g in goal:
            if g in P: L=back(g)
            elif near: continue
            else:
                C=[(back((g[0]-a,g[1]-b)),d) for d,(a,b) in D.items() if (g[0]-a,g[1]-b) in P and bad.get(((g[0]-a,g[1]-b),d),0)<=2]
                if not C: continue
                L,d=min(C,key=lambda z:len(z[0])); L=L+[d]
            if best is None or len(L)<len(best): best=L
        return best
    CHESTS={0x84dd7e}
    def loot(s):
        """open every chest within reach"""
        n=0
        for o in s.objects():
            if o['pc'] in s.CHESTS and (s.map,o['t']) not in s.pushed:
                q=(o['t'][0],o['t'][1]+1); m=s.map
                if s.path(q) is None or s.go(q)!='ok' or s.map!=m: continue
                s.p.run('up',6); s.p.run('',4); s.p.run('a',5); s.p.run('',60); s.story(); s.p.run('',60); s.story(); n+=1; s.pushed.add((s.map,o['t'])); s.log('chest',o['t'],hex(s.map))
        W,H_=s.size; m=s.map
        for x,y in s.boxes():
            if (m,(x,y)) in s.pushed: continue
            for q,d in (((x,y+1),'up'),((x-1,y),'right'),((x+1,y),'left'),((x,y-1),'down')):
                if s.path(q) is None or s.go(q)!='ok' or s.map!=m: continue
                s.p.run(d,6); s.p.run('',4); s.p.run('a',5); s.p.run('',60); s.story(); s.p.run('',60); s.story(); n+=1; s.pushed.add((m,(x,y))); s.log('box',(x,y),'%x'%m); break
        return n
    _ways1=ways
    def ground(s): W,H_=s.size; a=s.w(0x832); return bytes(s.p.ram[a:a+W*H_*2])
    calm=False          # True: no jumps over an abyss
    def ways(s):
        """a function: tile -> the steps from it; worked out again only when the ground has changed"""
        key=(s.map,s.ground(),tuple(sorted(s.rafts())),len(s.wall.get(s.map,())),s.calm,s.swim,s.CLAWS,len(s.open_))
        if getattr(s,'_wy',(None,))[0]!=key: s._wy=(key,{})
        M=s._wy[1]; f=s._ways1()
        def h(c):
            r=M.get(c)
            if r is None: r=M[c]=[z for z in f(c) if not(s.calm and z[0][0]=='J')]
            return r
        return h
    def planks(s,sw,goal,mark=0x90f940):
        """planks that a switch each sets going and stops again: stop them where they make a bridge. sw: the column to stand in; goal: the lower edges (px), in the order of the switches from above"""
        for k,o in enumerate(sorted((o for o in s.objects() if o['pc']==mark and abs(o['t'][0]-sw)<=1),key=lambda o:o['y'])):
            P=lambda:sorted([o for o in s.objects() if 0x909d00<=o['pc']<0x909e40],key=lambda o:o['x']); a=P()[k]['a']; y=lambda:s.w(a+2)
            if y()==goal[k]: continue
            s.go((sw,o['t'][1])); s.p.run('right' if o['t'][0]>sw else 'left',6); s.p.run('',4); s.p.run('a',5); s.p.run('',6)
            for n in range(12):
                for _ in range(900):
                    if abs(y()-goal[k])<=3: break
                    s.p.run('',1)
                s.p.run('a',5); s.p.run('',30)
                if y()==goal[k]: break
                s.p.run('a',5); s.p.run('',6+n)
            s.log('plank',k,'at',y(),'wanted',goal[k])
            if y()!=goal[k]: return False
        return True
    _fight2=fight
    def fight(s,lim=12000,only=None):
        s.calm=True
        try: return s._fight2(lim,only)
        finally: s.calm=False
    def guardners(s):
        """gargoyles hidden in the wall that suck him in: the jumping thrust from below"""
        m=s.map; n=0; G=lambda:[o for o in s.objects() if 0x998e00<=o['pc']<0x998ee0]
        for _ in range(4):
            c=[o for o in G() if s.path((o['x']>>4,(o['y']>>4)+1)) is not None]
            if not c or s.map!=m: return n
            x,y=c[0]['x'],c[0]['y']; q=(x>>4,(y>>4)+1)
            for k in range(24):
                s.heal()
                if s.map!=m or not any(o['x']==x and o['y']==y for o in G()): break
                if s.go(q)!='ok': break
                s.p.run('up',2); s.p.run('b',8); s.p.run('up a',5); s.p.run('',40)
            n+=1; s.log('Guardner',(x>>4,y>>4),'hits',k,'left',len(G()),hex(s.map))
        return n
    def foes(s): return [o for o in s.objects() if o['f']&0x200 and not o['f']&0x8000 and o['pc']>>8!=0x90f9]          # (90f9: spears out of the wall)
    def doors(s):
        """go up to doors that open by themselves"""
        m=s.map
        for i,(x,y,w,h,t,*_) in enumerate(exits(m)):
            if w*h>200 or t<0 or s.near_door.get((m,i),0)>2 or any(s.path((x+a,y+b)) is not None for a in range(w) for b in range(h)): continue
            c=[(k,q) for k in (1,2,3) for a in range(w) for q in ((x+a,y+h-1+k),(x+a,y-k)) if s.free(*q) and s.path(q) is not None]
            if not c: continue
            s.near_door[m,i]=s.near_door.get((m,i),0)+1; s.go(min(c)[1]); s.p.run('',90); s.story(); s.log('up to the door',i,'%x'%t,s.pos,any(s.path((x+a,y+b)) is not None for a in range(w) for b in range(h)))
    near_door={}
    SWITCH=SWITCH|{0x90f940}
    TREK=1e9
    def plunge(s,k):
        """jump down into the abyss that is exit k"""
        x,y,w,h,*_=exits(s.map)[k]; m=s.map; P=s.tree(); b=None
        def far(c):
            n=0
            while P[c]: c=P[c][1]; n+=1
            return n
        for q in P:
            for d,(i,j) in D.items():
                z=[(q[0]+i*n,q[1]+j*n) for n in (1,2,3)]; k_=[s.kind(*c) for c in z]
                if x<=z[1][0]<x+w and y<=z[1][1]<y+h and k_[1]==10 and (k_[0]==10 or k_[2]==10 and s.free(*z[0])): b=min(b or (999,),(far(q),q,d))
        if not b:          # no room south of it: in along the lower edge from the side, then up
            for q,d in (((x,y+h-1),'right'),((x+w-1,y+h-1),'left')):
                if w*h>200 or s.path(q) is None or s.go(q)!='ok': continue
                s.p.run(d,16)
                for _ in range(12):
                    s.p.run('up',10)
                    if s.map!=m: break
                s.p.run('',120)
                if s.map!=m: s.log('jumped down from %x at %s into %x'%(m,q,s.map),s.pos); return True
            return 'noway'
        if s.go(b[1])!='ok': return 'noway'
        for _ in range(12):
            s.p.run(b[2],10)
            if s.map!=m: break
        s.p.run('',30); y1=s.px[1]+64
        if s.map==0x117:          # a Guardner waits right above the landing place: down, as soon as he obeys, until out of its reach
            for _ in range(40):
                if s.map!=0x117 or s.px[1]>=y1: break
                s.p.run('down',10)
        else: s.p.run('',90)
        if s.map!=m: s.log('jumped down from %x at %s into %x'%(m,b[1],s.map),s.pos); return True
        return False
    def pit(s,k):
        """over the low fence into a pit that is exit k"""
        x,y,w,h,*_=exits(s.map)[k]; m=s.map
        for n in range(3):
            if n: s.bad.pop(m,None)
            c=[(len(L),q,d) for q,d in ((q,d) for j in range(h) for q,d in (((x-1,y+j),'right'),((x+w,y+j),'left'))) if (L:=s.path(q)) is not None and s.free(q[0]+D[d][0]*2,q[1])]
            if not c: return 'noway'
            _,q,d=min(c)
            if s.go(q)!='ok': continue
            s.p.run(d,6); s.p.run(d+' b',5); s.p.run(d,26); s.p.run('',20)
            for b in ('down',''): s.p.run(b,60)
            s.p.run('',120)
            if s.map!=m: s.story(); s.log('into pit %d of %x -> %x'%(k,m,s.map),s.pos); return True
        return False
    _tree1=tree
    def tree(s):
        P=s._tree1()
        if len(P)<12 and s.bad.get(s.map):          # he was held fast somewhere: the notes about blocked steps are wrong
            s.bad.pop(s.map); P=s._tree1()
        return P
    _step2=step
    def step(s,d):
        a=s.pos
        if s.map in s.ROPES and d in('left','right') and s.kind(a[0]+D[d][0],a[1])==9:          # a tightrope: get on a little higher, then across in one go
            m=s.map
            if s.kind(*a)!=9:
                for _ in range(12):
                    e=s.px[1]-(a[1]*16-5)
                    if abs(e)<=1: break
                    s.p.run('up' if e>0 else 'down',1)
            x=a[0]
            while s.kind(x+D[d][0],a[1])==9: x+=D[d][0]
            x+=D[d][0]; t0=s.p.f; q=s.px; still=0
            while s.p.f-t0<400:
                s.p.run(d,2)
                if s.map!=m: return None
                if (s.pos[0]-x)*D[d][0]>=0: s.p.run('',4); return True
                still=still+1 if s.px==q else 0; q=s.px
                if still>10: break
            s.p.run('',40); b=s.bad.setdefault(m,{}); b[a,d]=b.get((a,d),0)+.7; return False
        return s._step2(d)
    def boxes(s):
        """closed chests: cells of the map with the top bit set"""
        W,H_=s.size; g=np.frombuffer(s.ground(),dtype=np.uint16).reshape(H_,W); return [(int(x),int(y)) for y,x in np.argwhere(g>=0x8000)]
    def boxes(s):
        """what lies about in this room: sparkles (cells of the map with the top bit set) and the chests of the game's own list"""
        W,H_=s.size; g=np.frombuffer(s.ground(),dtype=np.uint16).reshape(H_,W); L=[(int(x),int(y)) for y,x in np.argwhere(g>=0x8000)]; return (L if len(L)<9 else [])+[c[:2] for c in chestlist(s.map)]
    def visit(s,house,T=1e9):
        """from the map he is on into a house and through its rooms, speaking to everybody; back out again"""
        import time; t0=time.time(); m=s.map
        if s.leave(to=house) is not True: return False
        s.story(); seen={m}; way=[m]
        while time.time()-t0<T:
            r=s.map
            if r==m: return True
            if r not in seen: seen.add(r); s.log('-- room %x'%r,s.pos,[o['t'] for o in s.folk()]); s.chat(); s.story()
            if s.map!=r: continue
            c=[e[4] for e in exits(r) if e[4]>=0 and e[4] not in seen and e[4]>3]
            for t in c:
                if s.leave(to=t) is True: s.story(); way.append(r); break
                seen.add(t)
            else:
                b=way.pop() if way else m
                if s.leave(to=b) is not True: return False
                s.story()
        return False
    _page1=page
    def page(s,*a,**k):
        w=str(s.words())
        if 'quantity' in w or 'brim' in w:          # a shop: out with B
            for _ in range(8):
                s.p.run('b',5); s.p.run('',40)
                if not s.boxed(): break
            s.log('(shop)'); return True
        return s._page1(*a,**k)
    def earth(s):          # the map of the surface as it lies in the game's own file
        if not hasattr(TN,'_earth'): import os; r=open(os.path.expanduser('~/quintet/roms/tn_eu.sfc'),'rb').read(); TN._earth=np.frombuffer(r[0x190000:0x198000]+r[0x1b8000:0x1c0000],np.uint8).reshape(256,256)          # the north, the south
        return TN._earth
    def trek(s,goal,lim=60000,wall=None,cell=16):
        """over the world map to a place (px) without knowing the ground: plan, walk, learn where each key really leads (blocked, or sliding off sideways), plan again. Entrances on the way are avoided. wall: a dict that keeps what was learnt. -> the way walked"""
        import heapq,time
        T0=time.time(); m=s.map; act=wall if isinstance(wall,dict) else {}; t0=s.p.f; N=(4096 if m==2 else 1024)//cell; way=[s.px]; gx,gy=goal[0]//cell,goal[1]//cell; hot=set(); warm=set()
        for e in exits(m):
            if e[0]*16-8<=goal[0]<=(e[0]+e[2])*16+8 and e[1]*16-8<=goal[1]<=(e[1]+e[3])*16+8: continue
            z=lambda r:{(x%N,y%N) for x in range((e[0]*16-r)//cell,((e[0]+e[2])*16+r-1)//cell+1) for y in range((e[1]*16-r)//cell,((e[1]+e[3])*16+r-1)//cell+1)}
            hot|=z(14 if cell<16 else 2); warm|=z(30 if cell<16 else 14)
        G=(np.asarray(s.p.vram[:0x4000]).astype(np.uint16)&0xff).reshape(128,128); K=lambda q:int(G[q[1]*cell//8%128,q[0]*cell//8%128])<<8|int(G[(q[1]*cell//8+1)%128,(q[0]*cell//8+1)%128])
        if m==2: B=s.earth(); K=lambda q:int(B[q[1]*cell//16%256,q[0]*cell//16%256])*4+(q[1]*cell//8%2*2+q[0]*cell//8%2 if cell<16 else 0)          # the surface: 256 x 256 cells of 16 pixels, one byte each
        good,evil=s.SOIL.setdefault(m,(set(),{})); at=lambda:(s.px[0]//cell%N,s.px[1]//cell%N); tries={}; again=0
        soil=lambda q:0 if K(q) in good else 12 if evil.get(K(q),0)>1 else 1.5
        dist=lambda r:sum(min(abs(u-v),N-abs(u-v)) for u,v in zip(r,(gx,gy)))
        while s.p.f-t0<lim and time.time()-T0<s.TREK:
            c=at(); good.add(K(c))
            if dist(c)<=1 and abs(s.px[0]-goal[0])<14 and abs(s.px[1]-goal[1])<22:
                if any((e[0]*16+8,e[1]*16+8)==tuple(goal) for e in exits(m)):          # an entrance, and he stands beside it: step in
                    for b in ('down','left','right','up')*2:
                        if s.map!=m: break
                        s.p.run(b,14)
                    if s.map!=m: s.p.run('',120); s.story()
                return way
            Q=[(dist(c),0,c,None)]; came={}; end=None
            while Q:
                f,g,q,b=heapq.heappop(Q)
                if q in came: continue
                came[q]=b
                if q==(gx,gy): end=q; break
                for b_,d in D.items():
                    r=act.get((q,b_),0)
                    if r is None: continue
                    if r==0: r=((q[0]+d[0])%N,(q[1]+d[1])%N); g1=g+1+soil(r)
                    else: g1=g+1
                    if r in came or r in hot: continue
                    heapq.heappush(Q,(g1+20*(r in warm)+dist(r),g1+20*(r in warm),r,(q,b_)))
            if end is None:
                again+=1
                if again>6: s.log('no way over the map to',goal,'from',s.px); return None
                for k in [k for k,v in act.items() if v is None or abs(k[0][0]-c[0])+abs(k[0][1]-c[1])<6]: act.pop(k)
                for b in D: s.p.run(b,5)
                continue
            L=[]; q=end
            while came[q] is not None: L.append((came[q],q)); q=came[q][0]
            if not L: s.p.run('up',4); s.p.run('down' if s.px[1]<goal[1] else 'up',6); s.p.run('right' if s.px[0]<goal[0] else 'left',6); continue
            for (o,b),q in L[::-1]:
                if at()!=o: break
                e=s.px; still=0
                while at()==o and still<7:
                    s.p.run(b,3); still=still+1 if s.px==e else 0; e=s.px
                    if s.map!=m: s.p.run('',120); s.story(); return way
                r=at(); way.append(s.px)
                if r==o:
                    k=(o,b); tries[k]=tries.get(k,0)+1
                    if tries[k]>1 or True: act[k]=None; z=((o[0]+D[b][0])%N,(o[1]+D[b][1])%N); evil[K(z)]=evil.get(K(z),0)+1
                    break
                good.add(K(r)); act[o,b]=r
                if r!=q: break
        s.log('trek: out of time at',s.px); return None
    def shove(s,q,d,to,n=40):
        """push a boulder: from tile q in direction d until he himself has come to row (or column) to"""
        if s.go(q)!='ok': s.log('shove: cannot get to',q); return False
        ax=0 if d in('left','right') else 1; v=D[d][ax]
        for _ in range(n):
            if (s.pos[ax]-to)*v>=0: break
            s.p.run(d,16)
        s.p.run('',30); s.bad.pop(s.map,None); s.log('shoved',d,'from',q,'now',s.pos); return (s.pos[ax]-to)*v>=0
    ANSWER={"let's go":'down','~ way':'down down'}          # questions where the first answer is not the right one
    _page3=page
    def page(s,*a,**k):
        w=None
        for _ in range(40):          # until the page is complete
            z=str(s.words()); s.p.run('',6)
            if z==w: break
            w=z
        for q,b in s.ANSWER.items():
            if q in (w or '') and s.boxed():
                for x in b.split(): s.p.run(x,4); s.p.run('',14)
                s.log('answer',repr(w)); break
        return s._page3(*a,**k)
    auto=None
    FISH=(0x98bb00,0x98be00)
    def fish(s,lim=6000):
        """fish in the mire: from the bank, when they leap. Where they are beaten the mire dries up"""
        m=s.map; F=lambda:[o for o in s.objects() if s.FISH[0]<=o['pc']<s.FISH[1]]; n=len(F()); T=s.p.f; k=0
        if not n: return 0
        P=s.reach(); b=None          # the place on the bank nearest to one of them
        for o in F():
            for q in P:
                d=abs(q[0]-o['t'][0])+abs(q[1]-o['t'][1]); b=min(b or (999,),(d,q))
        if not b or b[0]>9: return 0
        s.go(b[1])
        while s.p.f-T<lim and s.map==m and F():
            k+=1; s.heal(); hx,hy=s.px[0]+8,s.px[1]+16; v=[o for o in F() if o['f']&0x200 and not o['f']&0x8000]
            if not v: s.p.run('',8); continue
            o=min(v,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy)); dx,dy=o['x']-hx,o['y']-hy
            if abs(dx)<44 and abs(dy)<14 or abs(dy)<48 and abs(dx)<14: s.hit(o)
            else:
                d=('right' if dx>0 else 'left') if abs(dx)>12 and (k%3 or abs(dy)<14) else ('down' if dy>0 else 'up'); t=(s.pos[0]+D[d][0],s.pos[1]+D[d][1]); s.p.run(d if s.free(*t) else '',5)
            if s.boxed(): s.text()
        s.p.run('',240); s.story(); s.bad.pop(m,None); s.log('fish %x: %d, now %d'%(m,n,len(F())),s.pos); return n-len(F())
    _step4=step
    def step(s,d):
        s.heal(); return s._step4(d)
    def pods(s,lim=14):
        """plant pods that spit seeds and block the way: lift them while they are closed, and throw them behind. A lift that failed is tried again, first from another side"""
        m=s.map; n=0; tried={}
        for _ in range(lim):
            c=[]
            for o in s.objects():
                if not 0x97c1e0<=o['pc']<0x97c2a0 or (m,o['a'],o['t']) in s.pushed: continue
                x,y=o['t']
                for d,(a,b) in D.items():
                    q=(x-a,y-b); L=s.path(q)
                    if L is not None and s.free(q[0]-a,q[1]-b): c.append((tried.get((o['a'],o['t'],d),0),len(L),o['a'],o['t'],q,d))
            if not c: return n
            k,_,a,t,q,d=min(c); tried[a,t,d]=k+1
            if sum(v for z,v in tried.items() if z[:2]==(a,t))>=4: s.pushed.add((m,a,t))
            if s.go(q)!='ok': continue
            for _ in range(80):          # closed?
                s.heal()
                if s.w(a+0xa)==0xc23b or s.kind(*t)==6: break
                s.p.run('',6)
            s.p.run(d,26); s.p.run('',4); s.p.run('a',6); s.p.run('',50); s.p.run(REV[d],10); s.p.run('',4); s.p.run('a',6); s.p.run('',50); s.bad.pop(m,None)
            g=not any(o['a']==a and o['t']==t and 0x97c1e0<=o['pc']<0x97c2a0 for o in s.objects()); n+=g; s.log('pod',t,'%x'%m,'thrown away' if g else 'still there from '+d)
        return n
    def label(s):
        """a name in the box: centred, so not on the usual 12-pixel grid. Tries every shift and takes the one that can be read"""
        s.words()          # (loads the alphabet)
        b=s.boxed()
        if not b: return ''
        y0,x0=b; m=np.asarray(s.p.vram[0x6800:0x7000]).reshape(-1,32)&0x3ff; w=1
        while x0+w<32 and m[y0,x0+w]!=0x12: w+=1
        a=np.vstack([np.hstack([s._px(int(t)) for t in m[y0+1+k,x0+1:x0+w]]) for k in (0,1)]); best=None
        for z in range(12):
            o=''
            for i in range((a.shape[1]-z)//12):
                g=a[:,z+i*12:z+i*12+12]
                o+=' ' if not (g==1).any() else s.font.get(''.join('%03x'%int(''.join('1' if v==1 else '0' for v in q),2) for q in g),'~')
            r=(o.count('~'),z,o.strip()); best=min(best or r,r)
        return best[2]
    def tapb(s,b,w=60): s.p.run(b,5); s.p.run('',w)
    def box(s,room,what,act='aa'):
        """in the box (SELECT): into a room (Weapon, Armor, Item), to the thing called so, and act on it"""
        s.tapb('select',220); seen=[]
        for _ in range(4):          # the door with that name
            s.tapb('b',90); L=[]
            for x in ('left','left','right','right','right'):
                L.append(s.label())
                if L[-1].startswith(room): break
                s.tapb(x)
            else: break          # no such door: he is in that room
            s.tapb('a',220); break
        for b in ('down '+'left '*8+'right '*8+'down '+'left '*8+'down '+'right '*8+'down '+'left '*8+'right '*5 if room=='Item' else 'down left left left left down left down left down right right right right right right right up right up left up left left left left' if room=='Weapon' else 'down down right right right down down left left left left left up up right down right right up left left').split():
            s.tapb(b,40); n=s.label(); seen.append(n)
            if what.lower() in n.lower():
                for c in act: s.tapb(c,90)
                s.tapb('b',90); s.tapb('select',220); s.log('box:',n); return True
        s.log('box: not found',what,seen); s.tapb('b',90); s.tapb('select',220); return False
    _box0=box
    def box(s,room,what,act='aa'):
        """... once more if the box did not open (a blow or a text came first): close what is open, wait, try again"""
        for k in range(4):
            if s._box0(room,what,act): return True
            for i in range(8):
                if not s.boxed(): break
                s.tapb('b' if i%3 else 'select',120)
            s.p.run('',90+60*k)
        return False
    def aside(s,n=4):
        """a few steps away from the doorway, so that nothing pushes him back through it"""
        E=[(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)]; f=lambda q:min((abs(q[0]-x)+abs(q[1]-y) for x,y in E),default=99)
        if f(s.pos)>=n: return
        P=s.tree(); c=[]
        for q in P:
            if f(q)>=n:
                k=0; z=q
                while P[z]: z=P[z][1]; k+=1
                c.append((k,q))
        if c and min(c)[0]<20: s.go(min(c)[1])
    def inside(s,d):
        """does a step in direction d keep him in the room?"""
        E={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)}; x,y=s.pos; a,b=D[d]
        return not any((x+a*n,y+b*n) in E for n in (1,2))
    _foes1=foes
    def foes(s):
        """what can be fought: no seeds or shots, and nothing that stands in a doorway"""
        E=getattr(s,'_ex',(None,))
        if E[0]!=s.map: s._ex=E=(s.map,[(x+a,y+b) for x,y,w,h,*_ in exits(s.map) if w*h<200 for a in range(w) for b in range(h)])
        return [o for o in s._foes1() if not 0x97c200<=o['pc']<0x97c300 and not any(abs(o['t'][0]-x)+abs(o['t'][1]-y)<4 for x,y in E[1])]
    _step5=step
    def step(s,d):
        m=s.map; a=s.pos; r=s._step5(d)
        if r is False and d in D and s.map==m and s.pos==a and s.bad.get(m,{}).get((a,d),0)==2:          # a ledge? jump
            t=(a[0]+D[d][0],a[1]+D[d][1]); u=(a[0]+2*D[d][0],a[1]+2*D[d][1])
            if s.free(*t) and s.free(*u) and s.inside(d):
                s.p.run(d,8); s.p.run(d+' b',6); s.p.run(d,34); s.p.run('',14)
                if s.map!=m: return None
                if s.pos!=a: s.bad[m][a,d]=0; return True
        return r
    def boss(s,lo,hi,frames=30000,end=None,T=1e9,prefer=()):
        """thrust at whatever of it (code from lo to hi) is nearest, until nothing of it is left"""
        import time; T0=time.time(); m=s.map; t=s.p.f; gone=0; n=0; z0=None
        while s.p.f-t<frames and time.time()-T0<T and s.map==m and not(end and end()):
            s.heal(); n+=1
            if s.boxed(): s.text(); continue
            F=[o for o in s.objects() if o['f']&0x200 and not o['f']&0x8000 and (lo<=o['pc']<hi or o['pc']>>8==0x85e1)]
            if not F:
                gone+=1; s.p.run('',12); s.voice()
                if gone>40: return True
                continue
            gone=0; hx,hy=s.px[0]+8,s.px[1]+16; o=min([o for o in F if any(a<=o['pc']<b for a,b in prefer)] or F,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy)); dx,dy=o['x']-hx,o['y']-hy
            z=len(F)
            if s.echo and z!=z0 and n%7==0: s.log('boss parts',z,'at',(o['x'],o['y']),hex(o['pc']),'he',s.px,s.hp); z0=z
            if abs(dx)<44 and abs(dy)<14 or abs(dy)<46 and abs(dx)<14: s.hit(o)
            else:
                d=('right' if dx>0 else 'left') if abs(dx)>=12 and (abs(dx)<abs(dy) or abs(dy)<12) else ('down' if dy>0 else 'up'); q=s.px; s.p.run(d if s.inside(d) else '',5)
                if s.px==q: s.p.run({'up':'right','down':'left','left':'up','right':'down'}[d],8); s.p.run('a',3); s.p.run('',6)
        return s.map!=m or bool(end and end())
    got=set()          # what the texts said he obtained
    _page6=page
    def page(s,*a,**k):
        r=s._page6(*a,**k); w=str(r) if isinstance(r,str) else ''
        if 'obtained' in w: TN.got.add(w.split('obtained')[1].strip(' /!~.»'))
        return r
    ledges=True          # may he jump up and down the edges of rock steps (kind 3)?
    _ways7=ways
    def ways(s):
        f=s._ways7()
        if not s.ledges or s.calm: return f
        def h(c):
            r=list(f(c)); have={d[-5:] if d[0]!='J' else '' for d,_ in r}
            for d,(a,b) in D.items():
                t=(c[0]+a,c[1]+b)
                if s.kind(*t)==3:
                    for n in (2,3):
                        z=(c[0]+a*n,c[1]+b*n)
                        if s.free(*z): r.append(('L'+d,z)); break
                        if s.kind(*z)!=3: break
            return r
        return h
    _step7=step
    def step(s,d):
        if d[0]!='L': return s._step7(d)
        d=d[1:]; m=s.map; a=s.pos; i=0 if D[d][0] else 1; j=1-i; s.heal()
        for _ in range(12):
            e=s.px[j]-a[j]*16
            if abs(e)<=1: break
            s.p.run(('left' if j==0 else 'up') if e>0 else ('right' if j==0 else 'down'),1)
        s.p.run(d,8); s.p.run(d+' b',6); s.p.run(d,30); s.p.run('',16)
        if s.map!=m: return None
        ok=(s.pos[i]-a[i])*D[d][i]>=2
        if not ok: b=s.bad.setdefault(m,{}); b[a,'L'+d]=b.get((a,'L'+d),0)+1.5
        return ok
    ledges=False
    _foes8=foes
    def foes(s): return [o for o in s._foes8() if not 0x98cb50<=o['pc']<0x98cb90]          # (boulders that sleep)
    def rocks(s):
        """boulders that are monsters: walk against them to wake them, then beat them. A small stone in front is lifted first"""
        m=s.map; n=0
        for _ in range(6):
            c=[]
            for o in s.objects():
                if not 0x98cb50<=o['pc']<0x98cb90: continue
                x,y=o['t']
                for d,(a,b) in D.items():
                    for k in (1,2):
                        for w in (0,-1):          # a boulder is two tiles wide
                            q=(x-a*k+(w if b else 0),y-b*k)
                            L=s.path(q)
                            if L is not None and (m,o['a'],q) not in s.pushed: c.append((len(L),o['a'],q,d))
            if not c: return n
            _,a,q,d=min(c); s.pushed.add((m,a,q))
            if s.go(q)!='ok': continue
            z=(q[0]+D[d][0],q[1]+D[d][1])
            if s.kind(*z)==6: s.p.run(d,20); s.p.run('a',5); s.p.run('',60); s.p.run('a',5); s.p.run('',40)
            s.p.run(d,60); s.p.run('',60); s.text() if s.boxed() else 0
            if not any(o['a']==a and 0x98cb50<=o['pc']<0x98cb90 for o in s.objects()): s.boss(0x98cb90,0x98cf00,frames=2500); n+=1; s.bad.pop(m,None); s.log('rock monster at',q,'left',len([o for o in s.objects() if 0x98cb50<=o['pc']<0x98cf00]))
        return n
    def loaded(s):
        """wait until the ground of a new room is there (some are unpacked late)"""
        g=None; q=0
        for _ in range(60):
            h=s.ground(); n=np.count_nonzero(np.frombuffer(h,np.uint16)); q=q+1 if h==g and n*12>len(h)//2 else 0; g=h
            if q>=2: break
            s.p.run('',8)
        for _ in range(40):          # and until he stands in it (coming from the surface his place is still that of the world map)
            W,H_=s.size
            if s.map==2 or s.pos[0]<W and s.pos[1]<H_: return q>=2
            s.p.run('',8)
        return False
    _leave9=leave
    def leave(s,*a,**k):
        r=s._leave9(*a,**k)
        if r is True: s.loaded()
        return r
    _ways9=ways
    def ways(s):
        """... and running jumps over pits of three to five tiles, with a run-up of three"""
        f=s._ways9()
        if s.calm: return f
        rf=s.rafts(); hole=lambda t:s.kind(*t)==10 and t not in rf
        def h(c):
            r=list(f(c))
            for d,(a,b) in D.items():
                rim=s.kind(c[0]+a,c[1]+b)==4 and hole((c[0]+2*a,c[1]+2*b))
                if rim: r=[z for z in r if z[0]!=d]          # not onto the rim: there is no way back up from it
                if not (rim or hole((c[0]+a,c[1]+b))) or not all(s.free(c[0]-a*n,c[1]-b*n) for n in (1,2)): continue
                n=2 if rim else 1
                while n<7 and hole((c[0]+a*n,c[1]+b*n)): n+=1
                z=(c[0]+a*n,c[1]+b*n)
                if 3<=n<=6 and s.free(*z): r.append(('R'+d,(z[0]+a,z[1]+b) if s.free(z[0]+a,z[1]+b) else z))
            return r
        return h
    _step9=step
    def step(s,d):
        if d[0]!='R': return s._step9(d)
        d=d[1:]; m=s.map; a=s.pos; i=0 if D[d][0] else 1; v=D[d][i]; j=1-i; s.heal()
        for _ in range(12):
            e=s.px[j]-a[j]*16
            if abs(e)<=1: break
            s.p.run(('left' if j==0 else 'up') if e>0 else ('right' if j==0 else 'down'),1)
        for _ in range(60):          # three tiles back
            if (s.px[i]-a[i]*16)*v<=(-28 if s.kind(a[0]+D[d][0],a[1]+D[d][1])==4 else -44): break
            s.p.run(REV[d],1)
        s.p.run('',10); s.p.run(d,3); s.p.run('',3)
        for _ in range(60):          # a run-up, off at the edge
            s.p.run(d,1)
            if (s.px[i]-a[i]*16)*v>=(6 if s.kind(a[0]+D[d][0],a[1]+D[d][1])==4 else -10): break          # (off before the rim: he must be in the air there)
        s.p.run(d+' b',6); s.p.run(d,44); s.p.run('',30)
        if s.map!=m: return None
        if s.kind(*s.pos)==10: s.p.run('',150)          # too short: he falls and is put back at the edge
        ok=(s.pos[i]-a[i])*v>=3
        if not ok: b=s.bad.setdefault(m,{}); b[a,'R'+d]=b.get((a,'R'+d),0)+1.5; s.p.run('',40)
        return ok
    DARK={0x90aa14}
    _foes10=foes
    def foes(s): return [o for o in s._foes10() if o['pc'] not in s.DARK]
    def crush(s):
        """dark boulders: the Rock Spear breaks them"""
        if not any('RocSpear' in g for g in s.got) and not s.rocspear: return 0
        m=s.map; n=0
        for _ in range(12):
            c=[]
            for o in s.objects():
                if o['pc'] not in s.DARK or (m,o['a'],o['t']) in s.pushed: continue
                x,y=o['t']
                for d,(a,b) in D.items():
                    for k in (1,2):
                        for w in ((0,-1) if b else (0,)):
                            q=(x-a*k+(w if b else 0),y-b*k); L=s.path(q)
                            if L is not None: c.append((len(L),o['a'],(x,y),q,d))
            if not c: return n
            _,a,t,q,d=min(c); s.pushed.add((m,a,t))
            if s.go(q)!='ok': continue
            for _ in range(8):
                s.p.run(d,12); s.p.run('a',4); s.p.run('',24)
                if not any(o['a']==a and o['t']==t and o['pc'] in s.DARK for o in s.objects()): n+=1; break
            s.bad.pop(m,None); s.log('dark boulder',t,'%x'%m,'left',sum(o['pc'] in s.DARK for o in s.objects()))
        return n
    rocspear=False
    def dash(s,q,d,to,lim=200):
        """a run from tile q in direction d until he has come to column (or row) to"""
        if s.go(q)!='ok': return False
        i=0 if D[d][0] else 1; v=D[d][i]; m=s.map; s.heal(); s.p.run('',6); s.p.run(d,3); s.p.run('',3)
        for _ in range(lim):
            s.p.run(d,1)
            if s.map!=m or (s.pos[i]-to)*v>=0: break
        s.p.run('',8); return s.map==m and (s.pos[i]-to)*v>=0
    CLAWS=False          # True: with the Sharp Claws the rough walls (kind 15) can be climbed
    _free11=free
    def free(s,x,y): return s._free11(x,y) or s.CLAWS and s.kind(x,y)==15
    def hop(s,q,d):
        """jump up a rock step from tile q"""
        if s.go(q)!='ok': return False
        a=s.pos; s.p.run(d,8); s.p.run(d+' b',6); s.p.run(d,40); s.p.run('',20); s.bad.pop(s.map,None); i=0 if D[d][0] else 1; return (s.pos[i]-a[i])*D[d][i]>=2
    def storm(s,q,d,to,t,lim=20):
        """a Quaker shakes the bridges down: run at it from tile q as far as pixel to, strike out of the run, beat it before it can"""
        ax=0 if d in('left','right') else 1; v=D[d][ax]; m=s.map; Q=lambda:[o for o in s.objects() if 0x8e8800<=o['pc']<0x8e8c00 and o['t']==t]
        s.calm=True; g=s.go(q); s.calm=False
        if g!='ok': return False
        s.p.run('',5); s.p.run(d,3); s.p.run('',3)
        for _ in range(160):
            s.p.run(d,1)
            if (s.px[ax]-to)*v>=0 or s.map!=m: break
        s.p.run(d+' a',5); s.p.run('',16)
        for _ in range(lim):
            if not Q() or s.map!=m: break
            s.heal(); s.p.run(d,1); s.p.run('a',3); s.p.run('',7)
        s.p.run('',20); s.bad.pop(m,None); n=sum(o['pc']==0x90a909 for o in s.objects()); s.log('Quaker',t,'left',len(Q()),'bridges',n,s.pos); return s.map==m and not Q() and n>0
    _free12=free
    def free(s,x,y):
        if s.kind(x,y)!=4: return s._free12(x,y)
        for n in range(1,7):          # a rim: he slides down it. Free unless an abyss lies below
            q=s.kind(x,y+n)
            if q!=4: return q!=10 and s._free12(x,y)
        return s._free12(x,y)
    def travel(s,goal,skip=(),T=1e9,lim=60):
        """from room to room to the map goal: the reachable door whose room is nearest to it by the floor plan, doors already tried cost more"""
        import time; T0=time.time(); back={}
        for m in range(0x40,0x300):
            for e in exits(m):
                if e[4]>0 and e[4] not in skip: back.setdefault(e[4],set()).add(m)
        dist={goal:0}; q=[goal]
        for m in q:
            for n in back.get(m,()):
                if n not in dist and n not in skip: dist[n]=dist[m]+1; q.append(n)
        used={}
        for _ in range(lim):
            if s.map==goal: return True
            if time.time()-T0>T: break
            m=s.map; s.story(); s.fight(lim=900); s.bad.pop(m,None)
            if s.map!=m: continue
            s.crush(); s.rocks(); c=[]
            for i,(x,y,w,h,t,*_) in enumerate(exits(m)):
                if t in skip or w*h>200 or t not in dist: continue
                if any(s.path((x+a,y+b)) is not None for a in range(w) for b in range(h)): c.append((dist[t]+3*used.get((m,i),0),i,t))
            if not c: s.log('travel: nothing reachable in %x'%m,s.pos); s.patrol(gap=6); used[m]=used.get(m,0)+1
            if not c and used[m]>4: return False
            if not c: continue
            _,i,t=min(c); r=s.leave(k=i); s.story(); used[m,i]=used.get((m,i),0)+(1 if s.map!=m else 2); s.log('travel %x -> %x'%(m,s.map),r,s.pos)
        return s.map==goal
    _ways13=ways
    def ways(s):
        """... and along slanting corners (kind 3): pushing against one makes him slide past it"""
        f=s._ways13()
        def h(c):
            r=list(f(c))
            for d,(a,b) in D.items():
                if s.kind(c[0]+a,c[1]+b)!=3: continue
                for v in (1,-1):
                    z=(c[0]+a+(v if b else 0),c[1]+b+(v if a else 0))
                    if s.free(*z) and not s.free((z[0] if b else c[0]),(c[1] if b else z[1])) or s.free(*z): r.append((('S+' if v>0 else 'S-')+d,z))
            return r
        return h
    _step13=step
    def step(s,d):
        if d[0]!='S': return s._step13(d)
        v=1 if d[1]=='+' else -1; e=d[2:]; m=s.map; a=s.pos; s.heal(); q=s.px; still=0
        for _ in range(30):
            s.p.run(e,2)
            if s.map!=m: return None
            if s.pos!=a and (s.pos[0]!=a[0] and s.pos[1]!=a[1]): break
            still=still+1 if s.px==q else 0; q=s.px
            if still>6: break
        z=(a[0]+(D[e][0] or v),a[1]+(D[e][1] or v)); ok=s.pos==z
        if not ok: b=s.bad.setdefault(m,{}); b[a,d]=b.get((a,d),0)+1.5
        return ok
    FLOWER=(0x98beb0,0x98c0a1)
    def flower(s,lim=9000):
        """the flower of the Ra Tree: closed (+6 bit 5) a blow only throws it back; it opens to spit at one who stands in line with it"""
        m=s.map; T=s.p.f; F=lambda:[o for o in s.objects() if s.FLOWER[0]<=o['pc']<s.FLOWER[1] and o['pc']<0x98c00b and (one is None or o['a']==one)]; one=None; n=len(F()); q0=None
        if n: me=s.pos; one=min(F(),key=lambda o:abs(o['t'][0]-me[0])+abs(o['t'][1]-me[1]))['a']; n=1
        gone=0
        while s.p.f-T<lim and s.map==m and gone<12:
            if not F(): gone+=1; s.p.run('',5); continue
            gone=0; o=F()[0]; s.heal(); hx,hy=s.px[0]+8,s.px[1]+16; dx,dy=o['x']-hx,o['y']-hy
            if s.boxed(): s.text(); continue
            opened=not o['g']&0x20 and not o['f']&0x4000; near=abs(dx)<46 and abs(dy)<12 or abs(dy)<50 and abs(dx)<12; d=('right' if dx>0 else 'left') if abs(dx)>abs(dy) else ('down' if dy>0 else 'up')
            if opened and near: s.hit(o); continue
            if opened and min(abs(dx),abs(dy))<14 and max(abs(dx),abs(dy))<112:
                a=s.px; s.p.run(d,3)
                if s.px!=a: continue
            if min(abs(dx),abs(dy))<14 and 56<max(abs(dx),abs(dy))<100: s.p.run('',2); continue          # it opens for one who stands off
            Q=[q for q in s.reach() if q!=q0]
            if not Q: break
            def far(q): x,y=abs(q[0]*16+8-o['x']),abs(q[1]*16+16-o['y']); return min(x,y)*4+abs(max(x,y)-74)
            q=min(Q,key=far); s.go(q)
            if s.pos==q: s.p.run('',8); q0=None
            else: q0=q
        s.p.run('',120); s.story(); s.log('flower %x: %d, now %d'%(m,n,len(F())),s.pos); return n-len(F())
    _step12=step
    def step(s,d):
        v=1 if d=='down' else -1
        if d not in('down','up') or s.kind(*s.pos)==13 or s.kind(s.pos[0],s.pos[1]+v)!=13: return s._step12(d)
        x,y=s.pos; a=s.map          # onto a vine from above or below: he gets a grip only from a little beside it
        for k,far in (('left',-6),('right',6)):
            for _ in range(24):
                e=s.px[0]-x*16-far
                if abs(e)<=1: break
                s.p.run('left' if e>0 else 'right',1)
            for _ in range(5):
                s.p.run(d,6)
                if s.map!=a: return None
                if s.pos==(x,y+v): return True
        return s._step12(d) if s.pos==(x,y) else False
    def ledge_boss(s,lo,hi,box=(184,392,320,452),frames=60000,hp=0x1206a):
        """a boss on a ledge without a wall whose wind blows him off (a fall gives it all its health back): stay in the box of safe ground, strike what comes within reach"""
        m=s.map; T=s.p.f; x0,y0,x1,y1=box; gone=0; last=None
        while s.p.f-T<frames and s.map==m:
            s.heal(); x,y=s.px
            if s.boxed(): s.text(); continue
            h=s.w(hp)
            if h!=last: s.log('boss health',h,'he',(x,y),s.p.f-T) if last is None or h>last or h==0 else 0; last=h
            F=[o for o in s.objects() if o['f']&0x200 and not o['f']&0x8000 and (lo<=o['pc']<hi or o['pc']>>8==0x85e1)]
            gone=0 if F else gone+1
            if gone>60: return True
            d=('left' if x>x1 else 'right' if x<x0 else '')+' '+('up' if y>y1 else 'down' if y<y0 else '')
            if d.strip(): s.p.run(d.strip(),3); continue
            hx,hy=x+8,y+16; c=[o for o in F if abs(o['x']-hx)<46 and abs(o['y']-hy)<16 or abs(o['y']-hy)<50 and abs(o['x']-hx)<16]
            if c: s.hit(min(c,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy))); continue
            if not F: s.p.run('',4); continue
            o=min(F,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy)); dx,dy=o['x']-hx,o['y']-hy
            i=('right' if x<x1-8 else '') if dx>12 else ('left' if x>x0+8 else '') if dx<-12 else ''
            j=('down' if y<y1-8 else '') if dy>10 else ('up' if y>y0+8 else '') if dy<-10 else ''
            if not i and not j: i='right' if x<(x0+x1)//2-16 else 'left' if x>(x0+x1)//2+16 else ''
            s.p.run((i+' '+j).strip(),3)
        return s.map!=m
    _stepbush=step
    def step(s,d):
        """into a hole in the bushes (kind 13 from the side or from below): face it, A, then on"""
        x,y=s.pos; m=s.map; r=s._stepbush(d)
        if r is not False or d not in D or s.pos!=(x,y) or s.kind(x,y)==13 or s.kind(x+D[d][0],y+D[d][1])!=13: return r
        s.p.run(d,6); s.p.run('',3); s.p.run('a',8)
        for _ in range(20):
            s.p.run(d,4)
            if s.map!=m: return None
            if s.pos==(x+D[d][0],y+D[d][1]): s.bad.get(m,{}).pop(((x,y),d),None); return True
            if s.boxed(): s.text()
        return False
    def carriers(s):
        """monsters that carry something, most of all a soul (7F:1018+a script, 7F:101C+a its number)"""
        r=s.p.ram; return [o for o in s.objects() if int(r[0x1101a+o['a']]) and o['f']&0x200 and not s.flag(0x700+int(r[0x1101c+o['a']]))]
    def flag(s,n): return bool(int(s.p.ram[0x6c0+((n&0xfff)>>3)])>>(n&7)&1)
    WEB={}          # (room, part of it) -> {door: (room, part) it leads to, None: not tried, False: shut}
    def here(s):
        """the part of the room he can walk in, and the doors at it"""
        P=set(s.tree()); n=(s.map,min(P)); d=s.WEB.setdefault(n,{})
        for i,(x,y,w,h,*_) in enumerate(exits(s.map)):
            if any((x+a,y+b) in P for a in range(-1,w+1) for b in range(-1,h+1) if not(a in(-1,w) and b in(-1,h))): d.setdefault(i,None)
        return n,P
    def far(s,a,b,shun=()):
        """how many rooms from a to b, by the doors of the ROM"""
        Q=[(a,0)]; S={a}
        for m,n in Q:
            if m==b: return n
            for e in exits(m):
                if e[4]>3 and e[4] not in S and e[4] not in shun: S.add(e[4]); Q.append((e[4],n+1))
        return 9
    def seek(s,goal,to=None,shun=(2,),frames=200000,fight=2500,loot=False):
        """through a maze of rooms until goal(tiles he can reach here): by the known doors to the nearest one not yet tried; with to= (a room) those that lead nearer to it first"""
        T=s.p.f; shut={}; been=set(); used={}
        while s.p.f-T<frames:
            s.story()
            if fight: s.reap(); s.fight(lim=fight); s.story()
            n,P=s.here()
            been.add(n)
            if goal(P): return True
            if loot: s.loot(); s.story()
            Q=[(n,())]; seen={n}; way=None
            for c,w in Q:          # breadth first over what is known
                for k,z in s.WEB.get(c,{}).items():
                    if exits(c[0])[k][4] in shun or used.get((c,k),0)>4: continue
                    if z is None:
                        v=len(w)+(2.5*s.far(exits(c[0])[k][4],to,shun) if to else 0)
                        if way is None or v<cost: way,cost=w+(k,),v
                    elif z and z not in seen: seen.add(z); Q.append((z,w+(k,)))
                    if z and to and z[0]==to and z not in been and (way is None or cost>len(w)): way,cost=w+(k,),len(w)
            if not way: s.log('no door left untried; parts',len(seen),n); return False
            k=way[0]; m=s.map; s.bad.pop(m,None); r=s.leave(k=k)
            used[n,k]=used.get((n,k),0)+1
            if r is True or s.map!=m: s.aside(9); s.story(); z,_=s.here(); s.WEB[n][k]=z; s.log('%x door %d -> %x %s'%(m,k,s.map,s.pos),'steps to go',len(way)-1)
            else:
                shut[n,k]=shut.get((n,k),0)+1; s.log('%x door %d: %s'%(m,k,r))
                if shut[n,k]>1: s.WEB[n][k]=False
        return False
    def reap(s,lim=9000):
        """beat every monster in reach that carries a soul (or anything else) until it is gone; turtles and frogs take persistence"""
        n=0; m=s.map; no=set()
        while s.map==m:
            c=[o for o in s.carriers() if o['a'] not in no and s.reach_near(o['t'])]
            if not c: return n
            a=c[0]['a']; T=s.p.f; k=c[0]['t']; idle=0
            while s.map==m and s.p.f-T<lim and idle<30:
                o=next((o for o in s.carriers() if o['a']==a),None); s.heal()
                if o is None: [(s.heal(),s.p.run('',20)) for _ in range(10)]; s.story(); n+=1; s.log('soul at',k,'%x'%m,s.p.f-T); break
                if s.boxed(): s.text(); continue
                hx,hy=s.px[0]+8,s.px[1]+16; dx,dy=o['x']-hx,o['y']-hy
                if abs(dx)<44 and abs(dy)<16 or abs(dy)<48 and abs(dx)<16:
                    if o['g']&0x20: s.p.run('',2)
                    else: s.hit(o)
                    continue
                R=s.reach(); w=lambda q:abs(q[0]*16+8-o['x'])+abs(q[1]*16+16-o['y'])+(40 if abs(q[0]*16+8-o['x'])<14 and abs(q[1]*16+16-o['y'])<14 else 0)
                q=min(R,key=w)
                f=s.p.f
                if q!=s.pos: s.go(q)
                if q==s.pos or s.p.f==f: idle+=1; s.p.run('',4)          # behind a hedge: no nearer than this
                else: idle=0
            else: no.add(a)
        return n
    YETI=(0x8e9000,0x8e9500)          # they do nothing to one who leaves them alone
    _foesyeti=foes
    def foes(s): return [o for o in s._foesyeti() if not s.YETI[0]<=o['pc']<s.YETI[1]]
    SOIL={}
    TREK=1e9
def chestlist(m):
    """the chests of a map: (x, y, contents, number)"""
    a=0x190000+rw(0x19d859+2*m); L=[]
    while R[a]!=0xff and len(L)<16:
        x,y,k=int(R[a]),int(R[a+1]),int(R[a+2]); a+=3
        if k&0x80: a+=2
        L.append((x,y,rw(a),rw(a+2))); a+=4
    return L
