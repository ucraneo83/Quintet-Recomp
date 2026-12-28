# Illusion of Gaia: the player's knowledge of the game (addresses found in the user's ROM and in work RAM).
# Scene and flag numbers follow the public notes of GaiaLabs (github.com/Azarem/gaia-iog-baserom).
from play import *
from iogtab import warps,chests
A=os.environ.get('QUINTET_WORK','/tmp/quintet-work')+'/an/'       # pictures go here
WARP=warps(); CHEST=chests()
D={'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}
REV={'up':'down','down':'up','left':'right','right':'left'}
SOLID={0xe,0xf}
LEDGES={0x15,0x1a,0x1c,0x1d,0x32}|set(range(0x4c,0x55))
class Fail(Exception): pass
def need(c,what):
    if not c: raise Fail(what)
class IOG:
    ok='a'                       # A attacks, talks and confirms, B uses the chosen item (button type 1)
    def __init__(s,p): s.p=p; s.bad={}; s.stairs={}; s.log=lambda *a:print('   ',*a,flush=True)
    scene=property(lambda s:s.p.w(0x644)); px=property(lambda s:(s.p.sw(0x1014)-8,s.p.sw(0x1016)-16) if s.p.w(0x9aa)==0x1000 else (s.p.sw(0x9a2),s.p.sw(0x9a4)))          # the figure itself: on the raft 09A2 stands still
    pos=property(lambda s:(s.px[0]+8>>4,s.px[1]+8>>4))         # the tile he stands on; exactly on it when both are multiples of 16
    size=property(lambda s:(s.p.w(0x692)//16,s.p.w(0x696)//16))
    hp=property(lambda s:s.p.w(0xace)); mhp=property(lambda s:s.p.w(0xaca)); foes_left=property(lambda s:s.p.w(0xaec))
    def flag(s,n): return bool(s.p.b(0xa00+(n>>3))>>(n&7)&1)
    def items(s): return [int(v) for v in s.p.ram[0xab4:0xac4] if v]
    def col(s,x,y):
        w,h=s.size
        if not(0<=x<w and 0<=y<h): return 0xff
        return s.p.b(0x1c000+((((w//16)*(y>>4)+(x>>4))<<8|(y&15)<<4|(x&15))&0x3fff))
    doors=()
    def seedoors(s): s.doors={a['t'] for a in s.actors() if 0x80c600<=a['pc']<0x80c680}          # house doors open when he walks into them
    _rk=(None,())
    def rings(s):          # Mu's rings of light throw one back: tiles to keep off
        if s.scene not in(0x5f,0x60,0x61,0x62,0x64,0x65): return ()
        if s._rk[0]!=s.p.f: s._rk=(s.p.f,{(a['t'][0]+i,a['t'][1]+j) for a in s.actors() if a['pc']==0x869d6f for i in(-1,0,1) for j in(-1,0,1)})
        return s._rk[1]
    def free(s,x,y): c=s.col(x,y); return (not c&0xf0 and c not in SOLID or (x,y) in s.doors) and (x,y) not in s.rings()
    def grid(s,x0=0,y0=0,x1=None,y1=None):
        w,h=s.size; me=s.pos; ch=lambda c:'#' if c&0xf0==0xf0 and c&15==0 else '.' if c==0 else '%x'%(c&15)
        for y in range(y0,min(h,y1 or h)): print('%3d '%y+''.join('@' if (x,y)==me else ch(s.col(x,y)) for x in range(x0,min(w,x1 or w))))
    # -- actors: a list of records of $30 bytes, x at +14, y at +16
    def actors(s):
        o=[]          # t: the tile it stands on
        for a in range(0x1000,0x1fd0,0x30):
            if s.p.w(a+0x14) or s.p.w(a+0x16): o.append(dict(a=a,pc=s.p.w(a)|s.p.b(a+2)<<16,x=s.p.sw(a+0x14),y=s.p.sw(a+0x16),t=(s.p.sw(a+0x14)>>4,s.p.sw(a+0x16)-8>>4),f=s.p.w(a+0x10),g=s.p.w(a+0x12),hp=s.p.w(0x10026+a)))
        return o
    # -- text
    echo=False; said=''
    answers={'Condor~s Left Foot':2}
    def words(s):
        """what stands in the box, read from the letter tiles"""
        m=s.p.ram[0x10200:0x10a00].view(np.uint16).reshape(32,32)&0x3ff; o=[]
        for r in m[5:]:
            l=''
            for v in r:
                v=int(v); b,c=v&~0x1f,v&31
                l+=chr(97+c) if b==0x180 and c<15 else chr(112+c) if b==0x1a0 and c<11 else chr(65+c) if b==0x140 and c<15 else chr(80+c) if b==0x160 and c<11 else chr(48+c) if b==0x120 and c<10 else {0x1ac:' ',0x12a:'.',0x12b:',',0x12c:'!',0x12d:'?',0x12e:"'"}.get(v,'~' if 0x100<=v and not v&0x10 else ' ')
            if l.strip(' ~'): o.append(' '.join(l.split()))
        return ' / '.join(o)
    def boxed(s): return bool((s.p.ram[0x10340:0x10a00].view(np.uint16)&0x3ff==0x11).any())      # the frame of a text box in the game's text layer
    busy=property(lambda s:s.p.w(0x9aa)==0 or s.boxed())
    def text(s,lim=120,quiet=6):
        """press through what is said until play goes on; returns the number of presses"""
        p=s.p; n=q=0; first=None; again=0; shown={}
        while n<lim and q<quiet:
            if s.boxed():
                w=s.words(); again+=bool(q and w and w==first); first=first or w
                if again: p.tap(s.ok,4,2); [p.run(d,5) for d in ('down','left') if not s.boxed()]; n+=1; q=0; continue          # the press spoke to him anew: turn away
                if s.echo:
                    a=None
                    for _ in range(40):          # let the page fill
                        b=s.words()
                        if b==a: break
                        a=b; p.run('',10)
                    if b!=s.said and not(s.said and b.startswith(s.said[:12])): print('      "%s"'%b,flush=True)
                    s.said=b
                for k,v in s.answers.items():          # a question whose first answer will not do
                    if k in s.words():
                        p.run('',60)
                        if k in s.words(): [p.tap('down',5,16) for _ in range(v)]
                        break
                w=s.words(); shown[w]=shown.get(w,0)+1
                if shown[w]>6 and w: return n          # going in circles
                p.tap(s.ok,4,14); n+=1; q=0
            else: p.run('',10); q+=1
        return n
    def settle(s,lim=1500):
        """wait until the scene stands still"""
        p=s.p; t=p.f; last=None; same=0; p.run('',50)
        while p.f-t<lim and same<8:
            p.run('',6); k=(s.scene,s.px,p.w(0x642)); same=same+1 if k==last and p.w(0x9aa) and not s.boxed() else 0; last=k
            if s.boxed(): s.text()
    def obeys(s):
        """does the hero react to the pad?"""
        p=s.p; a=s.px
        for d in D:
            x,y=s.pos
            if s.free(x+D[d][0],y+D[d][1]) and (x+D[d][0],y+D[d][1]) not in s.exits():
                p.run(d,5)
                if s.px!=a: p.run('',2); return True
        return False
    def story(s,until=None,lim=20000,press=''):
        """watch a scene, turning its pages, until a condition holds or the hero obeys again"""
        p=s.p; t=p.f; seen={}
        while p.f-t<lim:
            if until and until(): return True
            if s.boxed():
                w=s.words(); seen[w]=seen.get(w,0)+1; s.text()
                if seen[w]>4 and w: return False          # somebody who will not let him go
                continue
            if not until and p.w(0x9aa) and s.obeys(): return True          # (tries a few steps)
            p.run(press,12); p.run('',8)
        return False
    def heal(s):
        # test aid: the hero does not die. Everything else is played
        if s.hp<s.mhp: s.p.poke(0xace,[s.mhp&255,s.mhp>>8])
    # -- walking
    def hop(s,x,y):
        """where a jump down from a ledge ends"""
        if s.scene not in LEDGES or s.col(x,y)&15!=8 or s.free(x,y+1): return None
        X=s.exits()
        for k in range(2,16):
            if s.free(x,y+k) or (x,y+k) in X: return (x,y+k)          # or off the edge into another scene
    def path(s,dst,near=False,block=()):
        s.seedoors(); me=s.pos; bad=s.bad.get(s.scene,{}); goal={dst} if not near else {(dst[0]+a,dst[1]+b) for a,b in D.values()}-s.stairs.get(s.scene,set())|({dst} if s.free(*dst) else set())
        import heapq; X=s.exits()
        prev={me:None}; cost={me:0}; q=[(0,0,me)]; n=0; done=set()
        while q:
            k,_,c=heapq.heappop(q)
            if c in done: continue
            done.add(c)
            if c in goal:
                o=[]
                while prev[c]: o.append(prev[c][1]); c=prev[c][0]
                return o[::-1]
            for d,(a,b) in D.items():
                t=(c[0]+a,c[1]+b)
                if d=='down': t=s.hop(*c) or t
                if t!=dst and d=='down' and t in X and t!=(c[0],c[1]+1): continue
                if t in done or t in block or t!=dst and (t in s.stairs.get(s.scene,()) and abs(t[0]-dst[0])+abs(t[1]-dst[1])>2 or t in X) or not(s.free(*t) or t==dst and not near) or bad.get((c,d),0)>2: continue
                u,v=s.col(*t)&15,s.col(*c)&15
                if d!='down' and 8 in(u,v) and s.scene in LEDGES: continue          # a ledge: only down
                e=k+1+(6 if u in(6,9) or v in(6,9) else 0)+(4000 if u==3 and d=='up' else 0)+(400 if u==5 and d in('right','up') or u==10 and d in('left','up') else 30 if u in(5,10) or v in(5,10) else 0)          # he slides on slopes, and steep ones need a run: better go round
                if e<cost.get(t,1e9): cost[t]=e; prev[t]=(c,d); n+=1; heapq.heappush(q,(e,n,t))
    def reach(s):
        me=s.pos; seen={me}; q=[me]; X=s.exits()
        for c in q:
            for a,b in D.values():
                t=(c[0]+a,c[1]+b)
                if b>0: t=s.hop(*c) or t
                if t not in seen and (s.free(*t) or b>0 and t in X): seen.add(t); q.append(t) if s.free(*t) else 0
        return seen
    leap=False
    def _leap(s,q):
        a=s.px; s.leap=s.leap or abs(a[0]-q[0])+abs(a[1]-q[1])>24; return s.leap
    def exits(s): return {(x+a,y+b) for x,y,w,h,*_ in WARP.get(s.scene,[]) for a in range(w) for b in range(h)}
    def nooks(s):
        """narrow ends in reach: mostly stairs and doorways"""
        R=s.reach(); f=lambda x,y:(x,y) in R
        return sorted((x,y) for x,y in R if not f(x-1,y) and not f(x+1,y) and f(x,y)and f(x,y+1)!=f(x,y-1))
    lastd='up'
    def step(s,d):
        s.lastd=d; a=s.pos; m=s.scene; x=s.px; r=s._step(d)
        if r is False and s.pos==a: b=s.bad.setdefault(m,{}); b[a,d]=b.get((a,d),0)+1
        return r
    def _step(s,d):
        """one tile. True: moved, False: stopped, None: another scene"""
        p=s.p; m=s.scene; a=s.pos; s.leap=False; t=(a[0]+D[d][0],a[1]+D[d][1]); i=0 if D[d][0] else 1; still=0; last=s.px
        # keep to the middle of the lane, or he catches on corners
        j=1-i; want=t[j]*16; k='left' if j==0 else 'up'
        for _ in range(12):
            e=s.px[j]-want
            if 0<=e<=1: break          # never past the edge: the tile above may be a door
            q=s.px; p.run(k if e>0 else REV[k],1)
            if s.scene!=m: return None
            if s._leap(q): return True
        for _ in range(40):
            q=s.px; p.run(d,1)
            if s._leap(q): return True
            if s.scene!=m or p.w(0x642)!=m and p.w(0x642): return None
            if s.pos==t and abs(s.px[i]-t[i]*16)<=2: return True
            still=still+1 if s.px==last else 0; last=s.px
            if still>10 or s.boxed(): break
        return s.pos==t
    def go(s,dst,near=False,lim=2500,block=(),fight=True):
        """walk to a tile. 'ok', 'map' (went through an exit), 'noway', 'stuck'"""
        tries={}; t0=s.p.f; waits=hits=0
        for _ in range(lim):
            s.heal()
            if s.p.f-t0>20000: break
            if s.boxed(): s.text()
            if s.pos==dst: return 'ok'
            if fight and hits<25 and s.hit(): hits+=1; continue
            hits=max(0,hits-1)
            w=s.path(dst,near,block)
            if w is None:
                if waits<8: waits+=1; s.bad.pop(s.scene,None); s.p.run('',40); continue          # somebody may be in the way
                return 'noway'
            if not w: return 'ok'
            c=s.pos; m=s.scene; k=(c,w[0]); tries[k]=tries.get(k,0)+1
            if tries[k]>8: s.bad.setdefault(m,{})[k]=9; continue
            r=s.step(w[0])
            if r is None: s.settle(); return 'map'
            if s.leap:          # stairs inside the scene
                s.settle(); s.stairs.setdefault(m,set()).add((c[0]+D[w[0]][0],c[1]+D[w[0]][1])); return 'warp'
        return 'stuck'
    def climb(s,t):
        """stairs that lead to another part of the same scene"""
        r=''; far=False; R=s.reach()          # what can be walked to here: outside it he has taken the stairs
        for k in range(8):
            if r=='noway': s.p.run('',150)          # somebody goes first
            elif s.pos==t or k: s.p.run('down',18)
            r=s.go(t); far=r=='warp' or s.pos not in R and abs(s.pos[0]-t[0])+abs(s.pos[1]-t[1])>3
            if far: break
            q=s.pos; s.p.run('up',10); s.p.run('',40); far=abs(s.pos[0]-q[0])+abs(s.pos[1]-q[1])>3
            if far: break
        s.settle(); s.stairs.setdefault(s.scene,set()).add(t); s.log('stairs',t,r,'->',s.pos); return far
    def unchain(s):
        """cut the chains of the labourers in reach and hear their thanks"""
        n=0
        for o in [a for a in s.actors() if a['pc'] in(0x8aa9eb,0x85d4ae)]:
            x,y=o['t']
            for q,d in (((x-1,y+2),'up'),((x-1,y+1),'up'),((x-2,y),'right'),((x-1,y),'right'),((x+1,y),'left'),((x+2,y),'left'),((x,y+2),'up'),((x-1,y-2),'down'),((x+1,y+2),'up')):
                if s.path(q) is None: continue
                s.go(q); s.p.run(d,3); s.swing(d); s.p.run('',30); s.text()
                if not any(a['a']==o['a'] and a['pc']==o['pc'] for a in s.actors()): n+=1; break
            s.talk((x,y)); s.story(); s.log('labourer at',(x,y),'items',['%02x'%i for i in s.items()])
        return n
    def psycho(s,at,d):
        """Will's Psycho Dash: turn, hold the attack button until he glows, let go"""
        r=s.go(at) if at else 'ok'; s.p.run(d,3); s.p.run('',6); s.p.run(s.ok,210); s.p.run('',140); s.settle(); return r
    SMASH={0x8a8910,0x8a88c2,0x84f3fd,0x85d769,0x8aaa19,0x85f8e2}          # statues and walls that only the Psycho Dash breaks
    def smash(s,lim=6):
        n=0
        if s.form or not s.p.b(0xaa2)&1: return 0
        for _ in range(lim):
            R=s.reach(); c=[]
            for o in s.actors():
                if o['pc'] in s.SMASH:
                    x,y=o['t']; c+=[(len(s.path((x-a*k,y-b*k)) or [0]*99),(x-a*k,y-b*k),d,o['t']) for d,(a,b) in D.items() for k in (2,) if (x-a*k,y-b*k) in R and (x-a,y-b) in R]
            if not c: break
            _,q,d,t=min(c); s.psycho(q,d); n+=1; s.log('smashed',t,s.col(*t)==0)
        return n
    def friar(s,at,d):
        """Freedan's Dark Friar: the same charge sends a ball of light to a far target"""
        return s.psycho(at,d)
    def knight(s,at,q,d,lim=9000):
        """the stone knights of the Sky Garden: a Psycho Dash (or the Dark Friar, through a wall) makes them throw their sword; three blows on the sword and they fall"""
        p=s.p; KN=lambda c:0x8ac160<=c<0x8ac1e8 or 0x8ac41a<=c<0x8ac470; SW=lambda c:0x8ac1e8<=c<0x8ac400 or 0x8ac471<=c<0x8ac520
        k=next((a['a'] for a in s.actors() if a['t']==at and KN(a['pc'])),None)
        if k is None: return True
        s.psycho(q,d); t0=p.f; st=lambda:next((a['pc'] for a in s.actors() if a['a']==k),0)
        while p.f-t0<lim and KN(st()):
            s.heal(); W=[a for a in s.actors() if SW(a['pc'])]
            if st() in(0x8ac161,0x8ac41a): s.psycho(q,d); continue
            if not W: p.run('',4); continue
            o=W[0]; hx,hy=s.px[0]+8,s.px[1]+16; dx,dy=o['x']-hx,o['y']-hy
            if (abs(s.pos[0]-q[0])>3 or abs(s.pos[1]-q[1])>2) and s.path(q) is not None: s.go(q,lim=60); continue          # not into a corner
            if abs(dx)<18 and abs(dy)<40: s.swing('up' if dy<0 else 'down')
            elif abs(dy)<18 and abs(dx)<40: s.swing('left' if dx<0 else 'right')
            else: p.run('',3)
        p.run('',120); ok=any(a['pc']==0x80e25c and a['t']==at for a in s.actors()); s.log('knight',at,'is stone' if ok else 'stands'); return ok          # stone can be drawn aside
    def dash(s,at,d,n=120,to=None):
        """run: the direction twice, then held. Up steep slopes, and over gaps (from a ramp, with a downhill start). at: one starting tile or several to try; to: did it work?"""
        L=[at] if at is None or isinstance(at[0],int) else list(at)
        for k in range(3):
            for q in L:
                r=s.go(q) if q else 'ok'
                if r!='ok': continue
                for _ in range(16):          # exactly on the tile
                    e=[s.px[0]-q[0]*16,s.px[1]-q[1]*16] if q else [0,0]
                    if e==[0,0]: break
                    s.p.run('left' if e[0]>0 else 'right' if e[0]<0 else 'up' if e[1]>0 else 'down',1)
                s.p.run('',24); s.p.run(d,3); s.p.run('',4); s.p.run(d,n); s.p.run('',60); s.settle()
                if to is None or to(): return True
        return False
    def vault(s,starts,d,done,line,n=170,end=None):
        """run down a slope and over the ramp at its end; past the line (a tile column) a few frames up or down, until the ramp is met. done(): did he land over there?"""
        ax=D[d]
        for q in starts if isinstance(starts[0],tuple) else [starts]:
            for st in (None,'up','down'):
                if s.go(q)!='ok': break
                s.p.run('',24); s.p.run(d,3); s.p.run('',4); u=0
                for i in range(n):
                    k=d; x=s.px[0]>>4
                    if end is not None and (x>=end if ax[0]>0 else x<=end): s.p.run(REV[d],1); continue          # brake: the other way
                    if st and u<3 and (x>line if ax[0]>0 else x<line): k+=' '+st; u+=1
                    s.p.run(k,1)
                s.p.run('',60); s.settle()
                if done(): s.log('leapt from',q,'to',s.pos); return True
        return False
    def face(s,t):
        x,y=s.pos; d='up' if t[1]<y else 'down' if t[1]>y else 'left' if t[0]<x else 'right'; s.p.run(d,3); s.p.run('',6); return d
    def talk(s,t):
        """go beside the thing on tile t (or the actor with that address, who may walk about) and speak to it"""
        who=t if isinstance(t,int) else None; at=lambda:(s.p.sw(who+0x14)>>4,s.p.sw(who+0x16)-8>>4) if who else t
        for _ in range(6):
            for _ in range(300):
                r=s.go(at(),near=True) if not who else s.go(at(),near=True,lim=1)
                if r!='stuck' or not who: break
            else: r='stuck'
            if r!='ok': return r
            s.face(at()); s.p.tap(s.ok,4,20)
            if s.boxed(): return s.text()
        return 0
    def outside(s,d):
        """walk out of a town"""
        for _ in range(10):
            if s.step(d) is None: return
    def travel(s,name):
        """on the world map: wait for the question and choose a place by (part of) its name"""
        p=s.p; t=p.f
        while 'here do you' not in s.words():
            p.run('',10)
            if p.f-t>3000: return False
        p.run('',90); L=[x for x in s.words().split(' / ')]; i=next((k for k,x in enumerate(L) if name.lower() in x.lower()),0); s.log('map',L,'->',i)
        if not i: return False
        for _ in range(i-1): p.tap('down',6,20)
        m=s.scene; p.tap(s.ok,5,30); p.run('',4000,stop=[(0x644,'~',0,2)]); s.settle(); s.story(); s.log('arrived in %02x'%s.scene,s.pos); return s.scene!=m
    def flags(s): return {i for i in range(256) if s.flag(i)}
    def chat(s,until=None,rounds=1,skip=()):
        """speak to everybody in reach, once per round, watching what comes of it; not to what belongs to a stair"""
        n=0
        for _ in range(rounds):
            m=s.scene; seen=set()
            while s.scene==m and not(until and until()):
                c=[(len(w),a) for a in s.actors() if a['a']!=s.p.w(0x9aa) and a['a']>=0x1060 and (a['pc'],a['a']) not in seen and a['a'] not in seen and a['pc'] not in skip and not 0x80d200<=a['pc']<0x80d500 and not any(a['t'][0]==x and abs(a['t'][1]-y)<=2 for x,y in s.stairs.get(m,())) and not 0x82b000<=a['pc']<0x82c000 and not 0x80c600<=a['pc']<0x80c680 for w in [s.path(a['t'],near=True)] if w is not None]
                if not c: break
                a=min(c,key=lambda q:q[0])[1]; seen|={a['a']}; f=s.flags(); t=a['t']; r=s.talk(a['a'])
                if r in('map','warp'): continue
                if r and r not in('noway','stuck'):
                    n+=1; s.story(); s.log('spoke %x at %s, flags +%s -%s'%(a['pc'],t,sorted(s.flags()-f),sorted(f-s.flags())))
        return n
    def bump(s,at,d):
        """stand on a tile, turn and press the button"""
        r=s.go(at) if s.pos!=at else 'ok'; s.p.run(d,4); s.p.run('',8); s.p.tap(s.ok,4,30); n=s.text(); s.story(); return r,n
    def equip(s,item):
        """choose an item in the menu, as with the pad (0AE8: the item under the hand)"""
        p=s.p
        if p.w(0xac4)<16 and p.b(0xab4+p.w(0xac4))==item: return True
        if item not in s.items(): return False
        i=p.w(0xac4) if p.w(0xac4)<16 else 0          # read before the menu opens
        for _ in range(6):
            p.tap('select',5,90)
            if s.scene==0xff: break
        need(s.scene==0xff,'item menu'); p.tap(s.ok,4,30)
        j=list(p.ram[0xab4:0xac4]).index(item)          # the hand starts on the chosen item; 4 x 4 places
        for k in range(8):
            if p.b(0xae8)==item or i==j: break
            d='right' if i%4<j%4 else 'left' if i%4>j%4 else 'down' if i<j else 'up'; i+={'right':1,'left':-1,'down':4,'up':-4}[d]; p.tap(d,4,40)
        p.tap(s.ok,4,30); p.tap('b',4,60); p.run('',200,stop=[(0x644,'!=',0xff,2)]); p.run('',30)
        return p.w(0xac4)<16 and p.b(0xab4+p.w(0xac4))==item
    def use(s,item,d=None):
        r=s.equip(item)
        if d: s.p.run(d,4); s.p.run('',8)
        s.p.tap('b',5,40); s.text(); s.story(); return r
    form=property(lambda s:s.p.w(0xad4))          # 0 Will, 1 Freedan, 2 Shadow
    def darkspace(s,at=None,form=None,record=False):
        """enter the Dark Space at a tile, take a shape, and come out again"""
        if s.scene!=0xe6:
            s.go(at,near=True)
            for _ in range(8):
                if s.go(at) in('map','warp') or s.scene==0xe6: break
                s.face(at); s.p.run('up',12)
            s.p.run('',60); s.settle(); s.story()
        need(s.scene==0xe6,'dark space')
        if record: s.bump((8,8),'up')
        if form is not None and s.form!=form:
            for q in ((4,10),(3,10),(12,10),(11,10)):
                s.go(q); s.p.run('up',10); s.p.run('',30); s.story()
                if s.form==form: break
        for q in ((7,13),(8,13)):
            s.go(q); s.p.run('down',30); s.p.run('',300,stop=[(0x644,'!=',0xe6,2)])
            if s.scene!=0xe6: break
        s.settle(); s.p.run('down',24); s.story(); s.log('dark space left as',s.form,s.pos); return s.form
    def pull(s,d,n=200):
        """telekinesis: turn to d on the spot (shoulder button with the direction) and draw what stands there"""
        s.p.run('l '+d,2); s.p.run('l',n); s.p.run('',10)
    def tele(s,at,d,n=200): r=s.go(at); s.p.run(REV[d],12); s.pull(d,n); return r
    def leave(s,to=None,k=None,deep=False):
        """through an exit of this scene: number k, or the first that leads to scene to"""
        m=s.scene; r='none'
        for i,(x,y,w,h,t,*_) in enumerate(WARP.get(m,[])):
            if (k is not None and i!=k) or (to is not None and t!=to): continue
            Q=sorted(((x+a,y+b) for a in range(w) for b in range(h)),key=lambda q:abs(q[0]-s.pos[0])+abs(q[1]-s.pos[1])); O=[q for q in Q if s.path(q) is not None]
            for q in O or Q[:1]:
                R=s.reach(); r=s.go(q)
                if t==m and (r in('ok','warp','map') or s.pos not in R):          # a door into another part of the same scene
                    s.p.run('',60); s.settle()
                    if abs(s.pos[0]-q[0])+abs(s.pos[1]-q[1])>3: s.log('door in %02x'%m,q,'->',s.pos); return True
                if r=='ok':
                    s.p.run('',40,stop=[(0x644,'~',0,2)])
                    if s.scene==m:
                        for d in [s.lastd]*3+list(D):          # on in the same direction first
                            if s.step(d) is None: r='map'; break
                            if t==m and abs(s.pos[0]-q[0])+abs(s.pos[1]-q[1])>3: s.settle(); s.log('door in %02x'%m,q,'->',s.pos); return True
                    else: r='map'
                if r=='map' or s.scene!=m:
                    s.settle(); s.log('exit %02x -> %02x'%(m,s.scene),s.pos)
                    if s.scene==t or deep: return True
                    if s.scene==0xe6: s.story(); s.darkspace(); return False
                    s.log('that was not the way to %02x'%t); s.leave(to=m,deep=True); return False
        return r
    # -- fighting
    numb={}; blows={}          # what did not lose health under a dozen blows is left alone for a while
    def _blow(s,o):
        k=(s.scene,o['a'],o['hp']); s.blows[k]=s.blows.get(k,0)+1
        if s.blows[k]>=12: s.blows[k]=0; s.numb[s.scene,o['a']]=s.p.f+5000
    immune=set()          # script positions of things that took no harm
    def foes(s): return [a for a in s.actors() if a['a']!=s.p.w(0x9aa) and a['pc'] not in s.immune and s.numb.get((s.scene,a['a']),0)<s.p.f and 0<a['hp']<0x400 and a['hp']!=255 and not a['f']&0x2000]          # 255: switches and the like
    def swing(s,d): s.p.run(d,2); s.p.run(s.ok,4); s.p.run('',10)
    def hit(s,rng=0):
        """strike at a monster that stands in line and in reach"""
        rng=rng or (34 if not s.p.w(0xad4) else 46); hx,hy=s.px[0]+8,s.px[1]+16
        for o in s.foes():
            dx,dy=o['x']-hx,o['y']-hy
            if abs(dx)<14 and abs(dy)<rng: s._blow(o); s.swing('up' if dy<0 else 'down'); return True
            if abs(dy)<14 and abs(dx)<rng: s._blow(o); s.swing('left' if dx<0 else 'right'); return True
        return False
    def hidden(s): return [a for a in s.actors() if a['a']!=s.p.w(0x9aa) and 0<a['hp']<0x400 and a['hp']!=255 and 0x8a<=a['pc']>>16<0x90]
    def lurk(s,lim=900,skip=()):
        """monsters in water or behind bars: stand in line with them, as near as possible, and strike when they show"""
        p=s.p; n=0; m=s.scene
        for o in s.hidden():
            if o['a'] in skip: continue
            alive=lambda:s.scene==m and any(q['a']==o['a'] for q in s.hidden())
            x,y=o['t']; R=s.reach(); c=[]
            for d,(a,b) in D.items():
                for k in (1,2,3):
                    for j in (0,-1,1):
                        for u in (0,1,2):          # the head stands above the foot
                            q=(x-a*k+(j if b else 0),y-u-b*k+(j if a else 0))
                            if q in R: c.append((k*2+abs(j)*2+u,q,d))
            for _,q,d in sorted(set(c))[:3]:
                f=p.f
                while p.f-f<lim and alive():
                    s.heal()
                    if s.pos!=q and s.go(q,fight=False)!='ok': break
                    s.swing(d)
                if not alive(): n+=1; break
        return n
    def snipe(s,tries=3,skip=()):
        """Freedan: the Dark Friar at what cannot be walked to, from a tile in line with it and with it on the screen"""
        p=s.p; n=0; m=s.scene
        if s.form!=1 or not p.b(0xaa2)&0x10: return 0
        for o in s.hidden():
            if (m,o['a']) in s.sniped: continue
            alive=lambda:s.scene==m and any(q['a']==o['a'] for q in s.hidden()); R=s.reach(); x,y=o['t']; c=[]
            for d,(a,b) in D.items():
                for k in range(2,8 if a else 7):
                    for j in (0,):
                        q=(x-a*k,y-b*k)
                        if q in R:
                            w=s.path(q)
                            if w is not None: c.append((len(w)+k,q,d))
            for _,q,d in sorted(c)[:4]:
                for _ in range(tries):
                    s.heal(); s.friar(q,d)
                    if not alive(): n+=1; break
                if not alive(): break
            if not c: continue
            if alive(): s.sniped.add((m,o['a']))
            s.log('sniped',o['t'],'fell' if not alive() else 'stands',len(c))
            if n: return n
        return n
    sniped=set()
    def clear(s,until=None,lim=60000,only=None):
        """hunt down every monster that can be reached; returns how many fell"""
        p=s.p; t0=tl=p.f; m=s.scene; tired={}; n0=len(s.foes()); idle=0; hp={}
        while p.f-t0<lim and s.scene==m and not(until and until()):
            if s.echo and p.f-tl>3000: tl=p.f; s.log('hunting f+%d'%(p.f-t0),s.pos,[(o['t'],o['hp']) for o in s.hidden()][:9])
            s.heal()
            if s.boxed(): s.text(); continue
            if s.hit(): continue
            c=[]
            for o in s.foes():
                k=(o['a']); 
                if tired.get(k,0)>1500 or only and not only(o): continue
                w=s.path(o['t'],near=True)
                if w is not None: c.append((len(w),o['a'],w))
            if not c:
                idle+=1; p.run('',30); s.bad.pop(m,None)          # forget failed steps: somebody may have stood there
                if idle>12:
                    if tired and max(tired.values())>1500 and idle<40: tired={}; continue
                    if s.hidden() and (s.snipe() or s.lurk()): idle=0; continue
                    break
                continue
            idle=0; _,k,w=min(c); f=p.f
            if w:
                for d in w[:2]:
                    if s.step(d) is None: s.settle(); return n0-len(s.foes())
                    if s.hit(): break
            else:
                o=next((o for o in s.foes() if o['a']==k),None)
                if o: s.face(o['t']); p.run('',4)
            tired[k]=tired.get(k,0)+p.f-f
            o=next((o for o in s.foes() if o['a']==k),None)
            if o:
                h=hp.setdefault((k,o['hp']),tired[k])
                if tired[k]-h>900 and abs(o['t'][0]-s.pos[0])+abs(o['t'][1]-s.pos[1])<4: s.immune=s.immune|{o['pc']}; s.log('cannot be hurt: %x at %s'%(o['pc'],o['t']))
        return n0-len(s.foes())
    used={}; looted=set()
    SWITCH={0x85f61f,0x85f6cf,0x89bf3f}          # buttons on pillars: strike them
    struck=set()
    def buttons(s):
        n=0
        for o in [a for a in s.actors() if a['pc'] in s.SWITCH and (s.scene,a['t']) not in s.struck]:
            x,y=o['t']; c=[]; R=s.reach()
            for d,(a,b) in D.items():
                for k in (1,2,3):
                    q=(x-a*k,y-b*k); w=s.path(q) if q in R else None
                    if w is not None: c.append((k*3+len(w)//4,q,d))
            if not c: continue
            _,q,d=min(c); s.go(q); s.p.run(d,3); s.swing(d); s.p.run('',60); s.text(); s.struck.add((s.scene,o['t'])); n+=1; s.log('button',o['t'],'from',q)
        return n
    def ring(s,at,d,far,n=20):
        """the rings of light in Mu throw one back; a blow sends them on: drive the one nearest to tile at ahead in direction d until far(its tile)"""
        L=lambda:[a for a in s.actors() if a['pc']==0x869d6f]
        if not L(): return True
        k=min(L(),key=lambda a:abs(a['t'][0]-at[0])+abs(a['t'][1]-at[1]))['a']
        for _ in range(n):
            o=next((a for a in L() if a['a']==k),None)
            if o is None or far(o['t']): return True
            x,y=o['t']; a,b=D[d]; R=s.reach(); c=[z for z in ((x-a*2,y-b*2),(x-a*3,y-b*3)) if z in R]
            if not c: return False
            s.go(c[0]); s.p.run(d,3); s.swing(d); s.p.run('',60)
        return False
    def lure(s,at,d,far,n=30):
        """draw the ring of light nearest to tile at towards oneself, out of a narrow passage: he stands beyond it in direction d and steps back each time"""
        L=lambda:[a for a in s.actors() if a['pc']==0x869d6f]
        k=min(L(),key=lambda a:abs(a['t'][0]-at[0])+abs(a['t'][1]-at[1]))['a']
        for _ in range(n):
            o=next((a for a in L() if a['a']==k),None)
            if o is None or far(o['t']): return True
            x,y=o['t']; a,b=D[d]; R=s.reach(); c=[z for z in ((x+a*j,y+b*j) for j in (6,5,4)) if z in R]
            if not c: return False
            s.go(c[0]); s.p.run(REV[d],2); s.p.run('',4); s.pull(REV[d],100)
        return False
    RINGS={0x60:[((58,32),lambda s:s.pos[1]<32 and s.ring((58,32),'down',lambda t:t[1]>40) or s.ring((58,32),'up',lambda t:t[1]<23))],
           0x61:[((59,17),lambda s:s.lure((59,17),'up',lambda t:t[1]<=8) if s.pos[1]<17 else s.ring((59,17),'up',lambda t:t[1]<=8)),
                 ((33,36),lambda s:s.ring((33,36),'down',lambda t:t[1]>41) if s.pos[1]<36 else s.ring((33,36),'up',lambda t:t[1]<29))]}
    def unring(s):
        """a ring of light in a passage of this scene: move it out, if he stands at one end"""
        if s.scene not in s.RINGS: return
        for q,f in s.RINGS[s.scene]:
            if not any(a['pc']==0x869d6f and a['t']==q for a in s.actors()): continue
            R=s.reach()
            if any(abs(z[0]-q[0])<2 and 1<abs(z[1]-q[1])<4 for z in R): s.log('ring',q,f(s),'now',[a['t'] for a in s.actors() if a['pc']==0x869d6f],s.pos)
    def thrown(s,at,up,n=24):
        """a steep slope in Mu: walk into the ring of light below it and be thrown up, striking what stands at the top. at: his place above the ring; up: is he there?"""
        for _ in range(n):
            if up(): return True
            if s.go(at)!='ok': return False
            for _ in range(60):
                s.p.run('down',1)
                if s.p.sw(0x9b4)<-3: break
            y=s.px[1]-150
            for _ in range(60):
                s.p.run('up',2)
                if s.px[1]<=y: break
            for _ in range(5): s.p.run('a up',3); s.p.run('up',5)
            s.p.run('up',10); s.p.run('',40); s.heal()
        return up()
    def sprint(s,at,strike,legs):
        """strike a timed button from a tile, then run: (direction, pixel to reach) one after another"""
        s.go(at); s.p.run(strike,3); s.p.run('a '+strike,4); s.p.run('',10)
        for d,lim in legs:
            s.p.run(d,3); s.p.run('',3); ax=0 if d in('left','right') else 1
            for _ in range(140):
                s.p.run(d,1); v=s.px[ax]
                if (v<=lim if d in('up','left') else v>=lim): break
        s.p.run('',20); return s.pos
    HOLE={0x80d16f:'up',0x80d1b8:'down',0x80d0d4:'left',0x80d11c:'right'}          # low passages, for the Psycho Slider
    def slide(s,d,near=None):
        """run and slide through the low passage in direction d (the one nearest to tile near)"""
        n=near or s.pos; L=[a for a in s.actors() if s.HOLE.get(a['pc'])==d]
        if not L: return False
        o=min(L,key=lambda a:abs(a['t'][0]-n[0])+abs(a['t'][1]-n[1])); x,y=o['t']; a,b=D[d]; ax=0 if a else 1; v=o['y'] if ax else o['x']; m=s.scene
        for lead in (40,30,50,24,60):
            for side in (0,1,-1):
                for k in (6,5,7,4):
                    q=(x-a*k+(side if b else 0),y-b*k+(side if a else 0))
                    if s.path(q) is not None and all(s.free(q[0]+a*i,q[1]+b*i) for i in range(k-1)): break
                else: continue
                s.go(q); s.p.run('',24); s.p.run(d,3); s.p.run('',4)
                for _ in range(90):
                    s.p.run(d,1); w=s.px[ax]+(16 if ax else 8)
                    if abs(w-v)<=lead: break
                s.p.run('a '+d,3); s.p.run(d,10); s.p.run('',150); s.settle()
                if s.scene!=m or (s.pos[ax]-(y if ax else x))*(b if ax else a)>1: s.log('slid',d,'at',(x,y),'->','%02x'%s.scene,s.pos,'lead',lead); return True
        return False
    def loot(s):
        """open the chests of this scene that can be reached"""
        for x,y,item,n in CHEST.get(s.scene,[]):
            k=(s.scene,x,y)
            q=next((q for q in ((x,y+1),(x+1,y+1),(x,y+2)) if s.path(q) is not None),None)          # they open from below
            if k in s.looted or q is None: continue
            a=s.items(); n=0
            for q in ((x,y+1),(x+1,y+1),(x,y+2),(x+1,y+2)):
                if s.path(q) is not None and s.go(q)=='ok' and s.pos==q: n=s.bump(q,'up')[1]
                if n or s.items()!=a: break
            if n or s.items()!=a: s.looted.add(k)          # only what really opened
            s.p.run('',90); s.text(); s.story(); s.log('chest %02x'%s.scene,(x,y),'gives',[('%02x'%i) for i in s.items() if i not in a] or '%02x'%item)
    inner={0x5a,0x5c,0x6b}          # scenes with doors between their own rooms, which are in no table
    def nooks(s,R=None):
        R=R or s.reach(); X=s.exits(); W=lambda x,y:(x,y) not in R or s.col(x,y)&15 in(6,9); return [q for q in R if q not in X and s.col(*q)&15==0 and (q[0],q[1]-1) not in R and W(q[0]-1,q[1]) and W(q[0]+1,q[1]) and (q[0],q[1]+1) in R]
    def nook(s,q):
        m=s.scene; o=s.reach()
        for k in range(12):          # people may stand in the way: step aside for them
            r=s.go(q)
            if r=='ok' or s.scene!=m or s.pos not in o: break
            for d in ('left','right','up','down')[k%4:]: s.p.run(d,24)
            s.p.run('',200); s.text()
        if s.scene==m and s.pos==q: s.p.run('up',30); s.p.run('',120)
        s.settle()
        if s.scene!=m or s.pos not in o: s.log('inner door %02x'%m,q,'->',s.pos); return True
        return False
    def roam(s,stop,scenes=None,n=60,clear=True,skip=(),lim=20000):
        """go through a dungeon: clear, open chests, then through the least used door, until the condition holds"""
        for _ in range(n):
            if stop(): return True
            m=s.scene
            if clear and s.foes(): s.clear(lim=lim,until=stop)
            if s.scene!=m: continue
            s.unring(); s.buttons(); s.smash(); s.loot()
            if stop(): return True
            R=s.reach(); c=[]
            for i,(x,y,w,h,t,*_) in enumerate(WARP.get(m,[])):
                if (m,i) in skip or t==0xe6 or scenes and t not in scenes: continue
                q=[s.path((x+a,y+b)) for a in range(w) for b in range(h)]; q=[len(z) for z in q if z is not None]
                if q: c.append((s.used.get((m,i),0),min(q),i))
            if m in s.inner:
                for q in s.nooks(R): c.append((s.used.get((m,q),0),len(s.path(q) or ''),q))
            if not c: s.log('no door from here',s.info()); return False
            u,_,i=min(c,key=lambda z:z[:2]); s.used[m,i]=u+1; a=s.pos
            if isinstance(i,tuple):
                if s.nook(i): s.used[s.scene,s.pos]=s.used.get((s.scene,s.pos),0)+1; s.story()
                else: s.used[m,i]=u+3
                continue
            if s.leave(k=i) is not True: s.used[m,i]=u+3; continue
            s.story()
            for j,(x,y,w,h,t,*_) in enumerate(WARP.get(s.scene,[])):          # the door he came out of counts as used
                if abs(x-s.pos[0])+abs(y-s.pos[1])<=4 and t==m: s.used[s.scene,j]=s.used.get((s.scene,j),0)+1; break
        return False
    def route(s,scene,tile=None,ban=()):
        """the doors to take from here to a scene (and there to an area with that tile): learned from walking. 0: nothing found"""
        return s.roam(lambda:s.scene==scene and (tile is None or s.path(tile) is not None),clear=False,n=40)
    def near(s,r=14):
        """people and things around, for finding the way by hand"""
        x,y=s.pos; return [(a['t'],hex(a['pc'])[2:],a['hp']) for a in s.actors() if abs(a['t'][0]-x)<=r and abs(a['t'][1]-y)<=r and a['a']>0x1060 and not 0x82b000<=a['pc']<0x82c000]
    def info(s): return 'f%d scene %02x pos %s px %s size %s hp %d/%d items %s'%(s.p.f,s.scene,s.pos,s.px,s.size,s.hp,s.mhp,['%02x'%i for i in s.items()])
    def show(s,name='now',scale=2): return s.p.png(A+name+'.png',scale=scale)
