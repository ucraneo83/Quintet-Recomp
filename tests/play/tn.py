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
    while R[o]!=0xff and len(L)<60:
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
    open_={0,1,4,8,11,13}          # kinds of ground he can walk on; more are learnt by walking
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
    def kind(s,x,y): c=s.cell(x,y); return 63 if c==0xffff else c>>10&31
    def free(s,x,y): return s.kind(x,y) in s.open_ and (x,y) not in s.wall.get(s.map,())
    def objects(s):
        L=[]; a=0x1000; seen=set()
        for a in range(0x1040,0x2000,0x40):
            pc=s.w(a+0xa); b=s.w(a+0xc)&0xff
            if s.w(a+0x2a) or s.w(a+0x2c): L.append(dict(a=a,x=s.w(a),y=s.w(a+2),t=((s.w(a))>>4,(s.w(a+2)-1)>>4),f=s.w(a+4),g=s.w(a+6),pc=b<<16|pc,h=s.w(a+0x26)))
        return L
    def grid(s,x0=0,y0=0,x1=None,y1=None):
        W,H_=s.size; me=s.pos; O={o['t'] for o in s.objects() if not o['f']&0x8000 or 1}; E={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) for a in range(w) for b in range(h)}
        for y in range(y0,min(y1 or H_,H_)):
            print('%3d '%y+''.join('@' if (x,y)==me else '>' if (x,y) in E else 'o' if (x,y) in O and s.free(x,y) else '.' if s.kind(x,y)==0 else '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[min(s.kind(x,y),61)] for x in range(x0,min(x1 or W,W))))
    def path(s,dst,near=False,block=()):
        me=s.pos; goal={dst} if not near else {(dst[0]+a,dst[1]+b) for a,b in D.values()}; bad=s.bad.get(s.map,{}); E={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) for a in range(w) for b in range(h)}-goal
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
    def go(s,dst,near=False,lim=900):
        for _ in range(lim):
            m=s.map
            if s.pos==dst: return 'ok'
            w=s.path(dst,near)
            if w is None: return 'noway'
            if not w: return 'ok'
            if s.step(w[0]) is None: s.p.run('',90); return 'map'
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
        if s.map!=m: s.p.run('',120); s.log('exit %x -> %x'%(m,s.map),s.pos); return True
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
        if t: s.log('   "%s"'%t)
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
        X={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) for a in range(w) for b in range(h)}; me=s.pos
        for d in ('up','left','right','down'):
            if any((me[0]+D[d][0]*k,me[1]+D[d][1]*k) in X for k in (1,2)): continue
            q=s.px; m=s.map; s.p.run(d,5)
            if s.map!=m or s.px!=q: return False
        return True
    def folk(s):
        """who can be spoken to: not marks on doormats, not his own shadow"""
        X={(x+a,y+b) for x,y,w,h,*_ in exits(s.map) for a in range(w) for b in range(h)}
        return [o for o in s.objects() if not o['f']&0xc400 and o['pc'] not in(0x84a917,) and o['t'] not in X and s.reach_near(o['t'])]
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
        s.log('   (%s)'%c); s.p.run('a',4)
        for _ in range(20):
            s.p.run('',4)
            if s.caption().rstrip('»~')!=c.rstrip('»~'): break
        return True
    def story(s,until=None,lim=20000):
        """watch a scene and turn its pages until the hero obeys again"""
        t=s.p.f; q=0
        while s.p.f-t<lim:
            if until and until(): return True
            if s.boxed(): s.page(); q=0; continue
            if s.voice(): q=0; continue
            s.p.run('',10); q+=1
            if q>=6 and not until and not s.busy(): return True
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
            m=s.map; s.seen.add(m); n=s.fight(lim=6000); s.story()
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
