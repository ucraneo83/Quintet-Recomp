# Soul Blazer: the player's knowledge of the game (addresses found in the user's ROM and in work RAM)
from play import *
from sbtab import lairs,R as ROMB
A=os.environ.get('QUINTET_WORK','/tmp/quintet-work')+'/an/'       # pictures go here
LAIR=lairs()
class SB:
    def __init__(s,p): s.p=p
    act=property(lambda s:s.p.b(0x314)); map=property(lambda s:s.p.b(0x316))
    pos=property(lambda s:(s.p.w(0x378),s.p.w(0x37a)))   # tiles
    px=property(lambda s:(s.p.w(0x374),s.p.w(0x376)))    # pixels
    size=property(lambda s:(s.p.w(0x342)//16,s.p.w(0x344)//16))
    def tid(s,x,y,X=0):
        w,h=s.size; ppr=w//16; pg=(ppr*(y>>4)+(x>>4)+s.p.b(0x353+X))&255
        return s.p.b(pg<<8|(y&15)<<4|(x&15))
    def grid(s,X=0):
        w,h=s.size; return np.array([[s.tid(x,y,X) for x in range(w)] for y in range(h)])
    def new(s):
        p=s.p; p.run('',1250); p.tap('start',6,104)
        while p.f<2040: p.tap('b',5,35)
        p.run('',60)
        for _ in range(4): p.tap('down',4,12)
        for _ in range(12): p.tap('right',4,12)
        p.tap('b',5,55)
D={'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}
def _add(c):
    for k,v in list(c.__dict__.items()):
        if not k.startswith('__'): setattr(SB,k,v)
@_add
class _W:
    def col(s,x,y):
        w,h=s.size
        if not(0<=x<w and 0<=y<h): return 0xff
        return s.p.b(0x18000+(((w//16)*(y>>4)+(x>>4))<<8|(y&15)<<4|(x&15)))
    def cgrid(s):
        w,h=s.size; return [''.join('.' if s.col(x,y)==0 else '%x'%(s.col(x,y)&15) if s.col(x,y)&15 else '+' for x in range(w)) for y in range(h)]
    def objs(s):
        o=[];q=s.p.w(0x6a8);n=0
        while q and n<90:
            n+=1; r=s.p.ram; o.append(dict(a=q,x=s.p.sw(q),y=s.p.sw(q+2),hp=int(r[q+0x25]),f=s.p.w(q+0x16),g=s.p.w(q+0x1a),t=s.p.w(q+0x38),pc=s.p.w(q+0x18)|int(r[q+0x36])<<16,n=int(r[q+0x2e]),spr=s.p.w(q+0x28))); q=s.p.w(q+0x3c)
        return o
    def path(s,dst,block=(),near=False):
        """shortest way to a tile (or to one beside it), as directions"""
        w,h=s.size; st=s.pos; pre={st:None}; q=[st]; end=None
        while q:
            c=q.pop(0)
            if c==dst or near and abs(c[0]-dst[0])+abs(c[1]-dst[1])==1: end=c; break
            for d,(dx,dy) in D.items():
                t=(c[0]+dx,c[1]+dy)
                if t in pre or t in block: continue
                if t!=dst and s.col(*t)&15: continue
                pre[t]=(c,d); q.append(t)
        if end is None: return None
        o=[]
        while pre[end]: end,d=pre[end][0],pre[end][1]; o.append(d)
        return o[::-1]
    def reach(s,block=()):
        st=s.pos; seen={st}; q=[st]
        while q:
            c=q.pop()
            for dx,dy in D.values():
                t=(c[0]+dx,c[1]+dy)
                if t not in seen and t not in block and not s.col(*t)&15: seen.add(t); q.append(t)
        return seen
    def step(s,d):
        """one tile. True: moved, False: stopped, None: another map"""
        p=s.p; m=(s.act,s.map); a=s.pos
        p.run(d,24,stop=[(0x378,'~',0,2),(0x37a,'~',0,2),(0x316,'~',0),(0x314,'~',0)])
        if (s.act,s.map)!=m or p.b(0x318)|p.b(0x319)<<8 and False: return None
        return s.pos!=a
    def go(s,dst,near=False,lim=400,block=()):
        """walk to a tile. returns 'ok', 'map' (went through a door), 'stuck'"""
        block=set(block); bad={}
        for _ in range(lim):
            if s.pos==dst: return 'ok'
            w=s.path(dst,block,near)
            if w is None: return 'noway'
            if not w: return 'ok'
            r=s.step(w[0])
            if r is None: s.settle(); return 'map'
            if not r:
                x,y=s.pos; t=(x+D[w[0]][0],y+D[w[0]][1]); bad[t]=bad.get(t,0)+1
                if bad[t]>2: block.add(t)
        return 'stuck'
    def settle(s,n=40):
        """wait until the new map stands and the picture is lit"""
        p=s.p; last=None; same=0
        for _ in range(60):
            p.run('',8); k=(s.act,s.map,s.pos); same=same+1 if k==last else 0; last=k
            if same>=14: break
    def info(s): return f'f{s.p.f} act {s.act} map {s.map:#x} pos {s.pos} size {s.size}'
    def show(s,name='now',cols=False):
        s.p.png(A+name+'.png',scale=2)
        if cols:
            g=s.cgrid(); x,y=s.pos
            for j,l in enumerate(g): print('%3d '%j+(l[:x]+'@'+l[x+1:] if j==y else l))
@_add
class _F:
    hero=0x800
    def heal(s):
        # test aid: the hero does not die. Everything else is played
        if not s.p.god and s.p.w(0x1b88)<s.p.w(0x1b8a): s.p.poke(0x1b88,list(s.p.ram[0x1b8a:0x1b8c]))
    def foes(s):
        """things that can be hit: monsters alive on this map"""
        own=s.p.w(0x800+0x38); return [o for o in s.objs() if o['hp'] and o['a']!=0x800 and o['t']!=own and not o['f']&0x2000 and o['x']>0 and not (o['g']&0x2000 and o['f']&2)]
    def swing(s,d):
        s.p.run(d,2); s.p.run('b',4); s.p.run('',10)
    def fight(s,until,lim=6000,home=None,rng=40):
        """hit what comes near until the condition holds"""
        p=s.p; t0=p.f; m=(s.act,s.map); stuck=0
        while p.f-t0<lim:
            s.heal()
            if until(): return True
            if (s.act,s.map)!=m: return None
            hx,hy=p.w(0x800),p.w(0x802); F=sorted(s.foes(),key=lambda o:abs(o['x']-hx)+abs(o['y']-hy))
            F=[o for o in F if home is None or max(abs(o['x']/16-home[0]),abs(o['y']/16-home[1]))<12]
            if not F:
                if home and s.pos!=home:
                    r=s.go(home,near=True,lim=1)
                p.run('',6); continue
            o=F[0]; dx,dy=o['x']-hx,o['y']-hy
            if abs(dx)<14 and abs(dy)<rng: s.swing('up' if dy<0 else 'down'); continue
            if abs(dy)<14 and abs(dx)<rng: s.swing('left' if dx<0 else 'right'); continue
            w=s.path((o['x']//16,(o['y']-8)//16-0),near=True) or s.path((o['x']//16,o['y']//16-1),near=True)
            if w:
                for d in w[:2]:
                    if s.step(d) is None: return None
            else:
                stuck+=1; p.run('',10)
                if stuck>60: return False
        return False
    def lob(s,l):
        for o in s.objs():
            if (o['x']//16,o['y']//16-1)==(l.x,l.y) and o['f']&0x2000: return o
@_add
class _T:
    def boxed(s):
        m=s.p.vram[0x5800+8*32:0x5800+28*32]; return int((m!=m[19*32]).sum())>24      # the text layer is not empty (as in the port)
    def text(s,yes=True,lim=80):
        """press through a conversation until play goes on"""
        p=s.p; quiet=0; n=0
        while n<lim:
            if s.boxed():
                if p.eyes:          # let the page fill, for its picture
                    a=None
                    for _ in range(20):
                        b=p.vram[0x5900:0x5b80].tobytes()
                        if a==b: break
                        a=b; p.run('',8)
                    p.look()
                p.tap('b',5,25); quiet=0; n+=1
            else:
                p.run('',10); quiet+=1
                if quiet>5: return n
        return n
    def face(s,t):
        x,y=s.pos; d='up' if t[1]<y else 'down' if t[1]>y else 'left' if t[0]<x else 'right'; s.p.run(d,5); s.p.run('',12); return d
    def talk(s,t):
        """go beside somebody standing on tile t and talk"""
        r=s.go(t,near=True)
        if r!='ok': return r
        s.face(t); s.p.tap('b',5,30)
        n=s.text(); return n
    def lairleft(s,l): return s.p.b(0x1a9e+l.i)
    def items(s): return [int(v)&0x7f for v in s.p.ram[0x1b1e:0x1b5e] if v]
    def free(s,l,lim=9000):
        """clear a monster lair, step on it, watch the scene"""
        s.go((l.x,l.y),near=True); gone=lambda:s.lob(l) is None and not s.foes()
        if not s.fight(gone,lim=lim,home=(l.x,l.y)): return False
        r=s.go((l.x,l.y)); s.p.run('',30); m=s.map; s.settle(); s.text(); s.settle(); return r
from sbtab import doors,chests
DOOR=doors(); CHEST=chests()
@_add
class _N:
    mid=property(lambda s:s.p.b(0x1c6a))          # number of the map, as in the tables
    def align(s):
        p=s.p; x,y=s.px
        for _ in range(3):
            x,y=s.px
            if x%16: p.run('left' if x%16<=8 and not s.col(x//16,y//16-1)&15 else 'right',16,stop=[(0x374,'~',0,2)]); 
            elif y%16: p.run('up' if y%16<=8 else 'down',16,stop=[(0x376,'~',0,2)])
            else: return
            for _ in range(12):
                x,y=s.px
                if not(x%16 or y%16): break
                p.run('left' if x%16 and x%16<=8 else 'right' if x%16 else 'up' if y%16<=8 else 'down',1)
    def step(s,d):
        """one tile, ending exactly on it. True: moved, False: stopped, None: another map"""
        p=s.p; m=(s.act,s.map); a=s.pos; i=0 if d in('left','right') else 1; still=0
        dest=(a[0]+D[d][0])*16 if i==0 else (a[1]+D[d][1])*16+16; last=s.px
        for _ in range(40):
            p.run(d,1)
            if (s.act,s.map)!=m: return None
            q=s.px
            if q[i]==dest: return True
            still=still+1 if q==last else 0; last=q
            if still>8: return s.pos!=a
        return s.pos!=a
    def leave(s,k):
        """go through door number k of this map"""
        x,y,w,h=DOOR[s.mid][k][:4]; m=s.mid
        chg=lambda n=30:(s.p.run("",n,stop=[(0x316,"~",0),(0x314,"~",0)]) or s.mid!=m)
        def out(): s.settle(); return True
        for t in [(x+i,y+j) for i in range(w) for j in range(h)]:
            r=s.go(t)
            if r=="map": return True
            if r=="ok":
                if chg(): return out()
                for d in ("up","down","left","right"):
                    q=s.step(d)
                    if q is None or chg(): return out()
                    if q and (s.step({"up":"down","down":"up","left":"right","right":"left"}[d]) is None or chg()): return out()
        return r
    def travel(s,dest,near=None,ban=()):
        """walk through doors to map number dest. The way is planned with the doors of the ROM"""
        ban=set(ban); idx={}
        for m,L in DOOR.items():
            for d in L: idx.setdefault((d[4],d[5]),None)
        for _ in range(30):
            if s.mid==dest: return 'ok'
            pre={s.mid:None}; q=[s.mid]
            while q and dest not in pre:
                c=q.pop(0)
                for k,d in enumerate(DOOR.get(c,[])):
                    t=MAPID.get((d[4],d[5]))
                    if t is not None and t not in pre and (c,k) not in ban: pre[t]=(c,k); q.append(t)
            if dest not in pre: return 'noroute'
            t=dest
            while pre[t][0]!=s.mid: t=pre[t][0]
            r=s.leave(pre[t][1]); print('   door',hex(pre[t][0]),pre[t][1],r,'->',hex(s.mid),s.pos,flush=True)
            if r is not True: ban.add(pre[t])
        return 'lost'
MAPID={(0,1):0,(0,2):0x14,(0,3):0x28,(0,4):0x3c,(0,5):0x50,(0,6):0x64,(0,7):0x78,(1,1):1,(1,2):2,(1,3):3,(1,4):4,(2,1):5,(2,2):6,(3,1):7,(3,2):8,(3,3):9,(3,4):10,(3,5):11,(3,6):12,(0,8):0xd,(4,1):0x15,(4,2):0x16,(4,3):0x17,(4,4):0x18,(5,1):0x19,(5,2):0x1a,(5,3):0x1b,(5,4):0x1c,(5,5):0x1d,(5,6):0x1e,(5,7):0x1f,(5,8):0x20,(5,9):0x21,(5,10):0x22,(6,1):0x29,(7,1):0x2a,(7,2):0x2b,(7,3):0x2c,(7,4):0x2d,(7,5):0x2e,(8,1):0x2f+1,(8,2):0x2f,(8,3):0x31,(8,4):0x32,(9,1):0x34}
@_add
class _S:
    def bit(s,base,i): return bool(s.p.b(base+(i>>3))>>(i&7)&1)
    cleared=lambda s,l:s.bit(0x1a9e,l.i)
    freed=lambda s,l:s.bit(0x1ade,l.i)
    def hit(s,rng=34):
        """swing at a monster that stands in line and in reach"""
        p=s.p; hx,hy=p.w(0x800),p.w(0x802); s.heal()
        for o in s.foes():
            dx,dy=o['x']-hx,o['y']-hy
            if abs(dx)<14 and abs(dy)<rng: s.swing('up' if dy<0 else 'down'); return True
            if abs(dy)<14 and abs(dx)<rng: s.swing('left' if dx<0 else 'right'); return True
        return False
    def go(s,dst,near=False,lim=3000,block=()):
        """walk to a tile, hitting what stands in the way"""
        block=set(block); bad={}; s.align(); n=0; hits=0
        while n<lim:
            n+=1
            if s.boxed(): s.text()
            if s.pos==dst: return 'ok'
            if hits<40 and s.hit(): hits+=1; continue
            hits=0
            if s.px[0]%16 or s.px[1]%16: s.align()
            w=s.path(dst,block,near)
            if w is None: return 'noway'
            if not w: return 'ok'
            r=s.step(w[0])
            if r is None: s.settle(); return 'map'
            if not r:
                x,y=s.pos; t=(x+D[w[0]][0],y+D[w[0]][1]); bad[t]=bad.get(t,0)+1
                if bad[t]>4: block.add(t)
                if s.foes(): s.p.run('b',4); s.p.run('',8)
        return 'stuck'
    def free(s,l,lim=12000):
        """clear a monster lair, step on it, watch the scene"""
        if not s.cleared(l):
            r=s.go((l.x,l.y),near=True)
            if r not in('ok','map'): return r
            if s.fight(lambda:s.cleared(l) and not s.foes(),lim=lim,home=(l.x,l.y)) is not True and not s.cleared(l): return 'fight'
        s.p.run('',20)
        for _ in range(6):
            if s.freed(l): break
            r=s.go((l.x,l.y)); s.p.run('',12)
            for d in ('up','down','left','right'):
                if s.freed(l) or s.boxed(): break
                s.step(d); s.step({'up':'down','down':'up','left':'right','right':'left'}[d])
        s.scene(); return 'freed' if s.freed(l) else 'cleared'
    def scene(s,lim=4000):
        """wait through what the game shows by itself, until the hero obeys again"""
        p=s.p; t=p.f; k=0
        while p.f-t<lim:
            s.settle()
            if s.boxed(): s.text(); continue
            a=s.px; o=[d for d in D if not s.col(s.pos[0]+D[d][0],s.pos[1]+D[d][1])&15]; m=s.mid
            for d in o or list(D):
                p.run(d,6); 
                if s.px!=a or s.mid!=m: s.align(); return True
            p.run('',30)
        return False
    def loot(s,seen=set()):
        for c in CHEST.get(s.mid,[]):
            k=(s.mid,c[0],c[1])
            if k in seen: continue
            if s.path((c[0],c[1]),near=False) or s.path((c[0],c[1]),near=True):
                b=(s.items(),s.p.ram[0x1b7c:0x1b80].tobytes()); r=s.go((c[0],c[1]))
                if r!='ok': r=s.go((c[0],c[1]),near=True)
                s.p.run('up',5); s.p.run('',8); s.p.tap('b',5,60); s.text(); seen.add(k)
                new=[i for i in s.items() if i not in b[0]]; print('   chest',k,r,'got',new or c[3:],flush=True)
    def sweep(s,log=True):
        """free everybody that can be reached on this map"""
        done=0; fail={}
        while True:
            s.loot(); L=[l for l in LAIR if l.map==s.mid and not s.freed(l) and fail.get(l.i,0)<2]
            R=s.reach(); c=[(len(s.path((l.x,l.y),near=True) or [0]),l) for l in L if any((l.x+a,l.y+b) in R for a,b in list(D.values())+[(0,0)])]
            if not c: break
            l=min(c,key=lambda q:q[0])[1]; f=s.p.f; r=s.free(l); done+=r=='freed'
            if r!='freed': fail[l.i]=fail.get(l.i,0)+1
            print(f'   lair {l.i} at {l.x},{l.y} {r} {s.p.f-f} frames, level {s.level} hp {s.p.w(0x1b8a)} gems {s.gems} at {s.pos}',flush=True)
        print('  map',hex(s.mid),'freed',done,'left',[(l.i,l.x,l.y) for l in LAIR if l.map==s.mid and not s.freed(l)]); return done
    level=property(lambda s:s.p.b(0x1b6a)); gems=property(lambda s:s.p.ram[0x1b7a:0x1b80].tobytes().hex())
@_add
class _L2:
    def lob(s,l):
        """the lair itself, while monsters are left in it"""
        for o in s.objs():
            if (o['x'],o['y'])==(l.x*16,l.y*16+16) and o['pc']>>16==0 and 0xa600<=o['pc']<0xaa00 and o['n']: return o
    def free(s,l,lim=12000):
        if not s.cleared(l) and s.lob(l):
            r=s.go((l.x,l.y),near=True)
            if r not in('ok','map'): return r
            if not s.fight(lambda:s.lob(l) is None and not [o for o in s.foes() if max(abs(o['x']//16-l.x),abs(o['y']//16-l.y))<8],lim=lim,home=(l.x,l.y)) and s.lob(l): return 'fight'
        s.p.run('',30); m=s.mid
        for _ in range(5):
            if s.freed(l) or s.mid!=m: break
            s.go((l.x,l.y)); s.p.run('',30)
        s.scene(); return 'freed' if s.freed(l) else 'cleared'
@_add
class _B:
    def back(s,m,lim=3000):
        """a release scene shows another place; wait until the hero is on map m again"""
        p=s.p; t=p.f
        while p.f-t<lim:
            if s.boxed(): s.text()
            if s.mid==m: s.settle(); 
            if s.mid==m: return True
            p.run('',20)
        return False
    def sweep(s,log=True,skip=()):
        done=0; fail={}; M=s.mid
        while True:
            if s.mid!=M and not s.back(M): print('  another map now:',hex(s.mid)); return done
            s.loot(); L=[l for l in LAIR if l.map==M and l.i not in skip and not s.freed(l) and fail.get(l.i,0)<3]
            if s.mid!=M: continue
            R=s.reach(); c=[(len(s.path((l.x,l.y),near=True) or [0]),l) for l in L if any((l.x+a,l.y+b) in R for a,b in list(D.values())+[(0,0)])]
            if not c: break
            l=min(c,key=lambda q:q[0])[1]; f=s.p.f; r=s.free(l)
            if s.mid!=M: s.back(M)
            if s.freed(l): r='freed'; done+=1
            else: fail[l.i]=fail.get(l.i,0)+1
            print(f'   lair {l.i} at {l.x},{l.y} {r} {s.p.f-f} frames, level {s.level} hp {s.p.w(0x1b8a)} exp {s.p.ram[0x1b78:0x1b7d].tobytes().hex()} at {s.pos}',flush=True)
        print('  map',hex(M),'freed',done,'left',[(l.i,l.x,l.y) for l in LAIR if l.map==M and not s.freed(l)],'items',s.items()); return done
@_add
class _C:
    def loot(s,seen={}):
        for c in CHEST.get(s.mid,[]):
            k=(s.mid,c[0],c[1])
            if seen.get(k,0)>2 or s.path((c[0],c[1])) is None: continue
            b=s.items(); r=s.go((c[0],c[1])); seen[k]=seen.get(k,0)+1
            if r!='ok': continue
            s.p.run('up',5); s.p.run('',8); s.p.tap('b',5,60)
            if s.boxed(): s.text(); seen[k]=9; print('   chest',k,'got',[i for i in s.items() if i not in b] or c[3:],flush=True)
@_add
class _P:
    def folk(s):
        own=s.p.w(0x838); return [(o['x']//16,o['y']//16-1) for o in s.objs() if not o['f']&0x2000 and o['pc']>>16 in(3,4,5,0x1f) and not o['hp'] and o['t']!=own]
    def ask(s,t,keys=''):
        """walk up to somebody and talk; keys: what to answer, e.g. 'down'"""
        for _ in range(3):
            r=s.go(t,near=True)
            if r!='ok': return r
            s.face(t); s.p.tap('b',5,30)
            if s.boxed(): break
        else: return 'silent'
        b=s.items(); n=s.text(); new=[i for i in s.items() if i not in b]; return f'said {n}'+(f' gave {new}' if new else '')
@_add
class _H:
    def reachto(s,t,near=True,tries=14):
        """walk to a place that may be inside a house: the inside opens when the door is entered"""
        seen=set()
        for _ in range(tries):
            r=s.go(t,near=near)
            if r!='noway': return r
            dt={(d[0]+i+a,d[1]+j+b) for d in DOOR.get(s.mid,[]) for i in range(d[2]) for j in range(d[3]) for a,b in ((0,0),)}; R=[q for q in s.reach() if q not in seen and q not in dt]
            if not R: return 'noway'
            q=min(R,key=lambda q:abs(q[0]-t[0])+abs(q[1]-t[1])*1.01); seen.add(q)
            if s.go(q)=='map': return 'map'
            for d in D:                      # a door opens when it is pushed into
                if (s.pos[0]+D[d][0],s.pos[1]+D[d][1]) in dt: continue
                if s.step(d) is None: s.settle(); return 'map'
            s.go(q)
        return 'noway'
    def ask(s,t,pick=None):
        for _ in range(3):
            r=s.reachto(t)
            if r!='ok': return r
            s.face(t); s.p.tap('b',5,30)
            if s.boxed(): break
        else: return 'silent'
        b=s.items(); n=s.text(); new=[i for i in s.items() if i not in b]; return f'said {n}'+(f' gave {new}' if new else '')
    def town(s,skip=()):
        done=set(skip); M=s.mid
        while True:
            F=[t for t in s.folk() if t not in done]
            if not F: break
            x,y=s.pos; t=min(F,key=lambda q:abs(q[0]-x)+abs(q[1]-y)); done.add(t); r=s.ask(t); print('   folk',t,r,flush=True)
            if s.mid!=M and not s.back(M,600): print('now at',hex(s.mid)); break
@_add
class _Q:
    def solid(s):
        """collision map as rows of bytes (0 = free)"""
        w,h=s.size; pw,ph=max(w//16,1),max(h//16,1)
        a=s.p.ram[0x18000:0x18000+pw*ph*256].reshape(ph,pw,16,16).transpose(0,2,1,3).reshape(ph*16,pw*16)
        return a
    def _bfs(s,dst=None,near=False,block=()):
        a=s.solid(); H,W=a.shape; b=bytearray((a!=0).astype(np.uint8).tobytes()); x,y=s.pos; st=y*W+x
        for t in block:
            if 0<=t[0]<W and 0<=t[1]<H: b[t[1]*W+t[0]]=1
        goal=set()
        if dst:
            dx,dy=dst
            if near: goal={(dy+j)*W+dx+i for i,j in D.values() if 0<=dx+i<W and 0<=dy+j<H}; goal.add(dy*W+dx)
            else: goal={dy*W+dx}
            if 0<=dx<W and 0<=dy<H and dst not in block and not near: b[dy*W+dx]=0
        pre={st:None}; q=[st]; i=0
        if st in goal: return st,pre,W
        while i<len(q):
            c=q[i]; i+=1; cx=c%W
            for d,n in (('up',c-W),('down',c+W),('left',c-1 if cx else -1),('right',c+1 if cx<W-1 else -1)):
                if 0<=n<W*H and n not in pre and not b[n]:
                    pre[n]=(c,d); q.append(n)
                    if n in goal: return n,pre,W
        return None,pre,W
    def path(s,dst,block=(),near=False):
        if near is not True and not isinstance(near,bool): near=bool(near)
        e,pre,W=s._bfs(tuple(dst),near,set(block))
        if e is None: return None
        o=[]
        while pre[e]: e,d=pre[e]; o.append(d)
        return o[::-1]
    def reach(s,block=()): _,pre,W=s._bfs(None,False,set(block)); return {(n%W,n//W) for n in pre}
    _oldfree=SB.free
    def free(s,l,lim=12000):
        r=s._oldfree(l,lim); s.p.save('auto'); return r
@_add
class _V:
    lit=property(lambda s:s.p.b(4)==0x0f and s.px!=(0,0))
    def settle(s,n=6,lim=1200):
        p=s.p; last=None; same=0; t=p.f
        while p.f-t<lim:
            p.run('',8); k=(s.mid,s.act,s.map,s.pos if s.mid not in BELT else 0); same=same+1 if k==last and s.lit else 0; last=k
            if same>=n: return True
        return False
    _go1=SB.go
    def go(s,dst,near=False,lim=3000,block=()):
        a=None; k=0
        for _ in range(8):
            r=s._go1(dst,near=near,lim=60 if k else 400,block=block)
            if r!='stuck': return r
            if s.pos==a: k+=1
            if k>2: return 'stuck'
            a=s.pos; s.settle(3)
        return r
@_add
class _G:
    def fight(s,until,lim=12000,home=None,rng=40):
        """hit what comes near until the condition holds; step back when a lair keeps its monsters"""
        p=s.p; t0=p.f; m=s.mid; stuck=0; idle=0; far=False; miss=0
        while p.f-t0<lim:
            s.heal()
            if until(): return True
            if s.mid!=m: return None
            if s.boxed(): s.text()
            hx,hy=p.w(0x800),p.w(0x802); F=sorted(s.foes(),key=lambda o:abs(o['x']-hx)+abs(o['y']-hy))
            F=[o for o in F if home is None or max(abs(o['x']/16-home[0]),abs(o['y']/16-home[1]))<14]
            if F:
                o=F[0]; dx,dy=o['x']-hx,o['y']-hy
                if abs(dx)<14 and abs(dy)<rng: s.swing('up' if dy<0 else 'down'); idle=0; continue
                if abs(dy)<14 and abs(dx)<rng: s.swing('left' if dx<0 else 'right'); idle=0; continue
                w=s.path((o['x']//16,o['y']//16-1),near=True)
                if w and stuck<40:
                    if s.px[0]%16 or s.px[1]%16: s.align()
                    a=s.pos
                    for d in w[:2]:
                        if s.step(d) is None: return None
                    stuck=0 if s.pos!=a else stuck+1; continue
                stuck=max(stuck-1,0) if w else stuck
            idle+=1
            if idle>8 and home:
                R=s.reach(); d=lambda q:max(abs(q[0]-home[0]),abs(q[1]-home[1])); lo,hi=((5,7) if not far else (1,2)); far=not far
                C=[q for q in R if lo<=d(q)<=hi] or [q for q in R if d(q)>=3]
                if C: q=min(C,key=lambda q:abs(q[0]-s.pos[0])+abs(q[1]-s.pos[1])); s.go(q)
                idle=0; stuck=0
            p.run('',10)
        return False
@_add
class _J:
    def _oldfree(s,l,lim=5000):
        if not s.freed(l) and s.lob(l):
            r=s.go((l.x,l.y),near=True)
            if r not in('ok','map'): return r
            if not s.fight(lambda:s.lob(l) is None,lim=lim,home=(l.x,l.y)) and s.lob(l): return 'fight'
        s.p.run('',30); m=s.mid
        for _ in range(8):
            if s.freed(l) or s.mid!=m: break
            s.go((l.x,l.y)); s.p.run('',30)
        s.scene(); s.settle(); return 'freed' if s.freed(l) else 'cleared'
@_add
class _E:
    KIND=lambda s,i:0 if i<=8 else 1 if i<=16 else 2 if i<=24 else 3
    def equipped(s,i): return s.p.b(0x1b5e+2*s.KIND(i))==i or any(v==(i|0x80) for v in s.p.ram[0x1b1e:0x1b5e])
    def equip(s,i,cols=(2,2,2,8)):
        """put something on through the menu"""
        p=s.p; k=s.KIND(i)
        if i not in s.items(): return 'not owned'
        if s.equipped(i): return 'on already'
        own=[int(v)&0x7f for v in p.ram[0x1b1e+8*k:0x1b1e+8*k+(8 if k<3 else 40)]]; n=own.index(i)
        for c in dict.fromkeys((cols[k],2,8,6,4)):
            p.tap('x',5,60)
            for _ in range(k): p.tap('down',4,20)
            p.tap('b',4,30); 
            for _ in range(n//c): p.tap('down',4,14)
            for _ in range(n%c): p.tap('right',4,14)
            p.tap('b',4,30); ok=s.equipped(i)
            if not ok and c==cols[k]: s.show('equip')
            for _ in range(5):
                p.tap('y',5,40)
                if s.p.b(0x3e1)==1 and s.p.b(0x3b6)==1: break
            s.settle()
            if ok: return 'on'
        return 'failed'
@_add
class _E2:
    def equip(s,i):
        p=s.p; k=s.KIND(i); c=10 if k==3 else 2; base=(1,9,17,25)[k]; n=i-base
        if i not in s.items(): return 'not owned'
        for start in (max(p.b(0x1b5e+2*k)-base,0),0):
            if p.b(0x1b5e+2*k)==i: return 'on'
            p.tap('x',5,60)
            for _ in range(k): p.tap('down',4,20)
            p.tap('b',4,36); dy,dx=n//c-start//c,n%c-start%c
            for _ in range(abs(dy)): p.tap('down' if dy>0 else 'up',4,16)
            for _ in range(abs(dx)): p.tap('right' if dx>0 else 'left',4,16)
            if p.b(0x1b5e+2*k)!=i: p.tap('b',4,36)
            if p.b(0x1b5e+2*k)!=i: s.show('equip')
            for _ in range(6):
                p.tap('y',5,40)
                if p.b(0x3e1)==1 and p.b(0x3b6)==1: break
            s.settle()
        return 'on' if p.b(0x1b5e+2*k)==i else 'failed'
LATE=[None]
def _init(s,p):
    s.p=p
    def w(_):
        if LATE[0]: raise LATE[0]()
        c,m=p.w(0x1b88),p.w(0x1b8a)
        if 0<c<=m//2 and m<100: p.poke(0x1b88,list(p.ram[0x1b8a:0x1b8c]))
    p.watch=w
SB.__init__=_init
@_add
class _LT:
    def lift(s,d,at=None,n=40):
        """ride a lift: hold the direction until the tile map lets the hero walk on"""
        if at: s.go(at)
        y=s.pos
        for _ in range(n):
            s.p.run(d,12); s.p.run('',4)
            if abs(s.pos[0]-y[0])+abs(s.pos[1]-y[1])>=5: break
        s.p.run('',90); s.align(); return s.pos
@_add
class _P2:
    def people(s):
        """everybody and everything one can talk to: {script pointer: tile}"""
        own=s.p.w(0x838); return {o['t']:(o['x']//16,o['y']//16-1) for o in s.objs() if not o['f']&0x2000 and o['pc']>>16 in(3,4,5,0x1f) and not o['hp'] and o['t']!=own and o['x']>0}
    def town(s,skip=(),only=None):
        done=set(skip); M=s.mid; tries={}; L=[]
        while True:
            F={k:t for k,t in s.people().items() if k not in done and (only is None or k in only)}
            if not F: break
            x,y=s.pos; k=min(F,key=lambda q:abs(F[q][0]-x)+abs(F[q][1]-y)); r=s.ask(F[k]); tries[k]=tries.get(k,0)+1
            if r not in('silent','stuck') or tries[k]>2: done.add(k); L.append((hex(k),F[k],r)); print('   folk',hex(k),F[k],r,flush=True)
            if s.mid!=M and not s.back(M,900): print('now at',hex(s.mid)); break
        return L
@_add
class _R:
    _leave0=SB.leave
    def leave(s,k):
        if s.mid==5 and k==1 and s.path((71,47)) is None and s.path((71,58)) is not None: s.go((71,58)); s.go((71,56)); s.lift('up')
        if s.mid==5 and k==0 and s.path((71,58)) is None and s.path((71,49)) is not None: s.lift('down',(71,49))
        return s._leave0(k)
@_add
class _X:
    def crawl(s,maps,skip=(),rounds=2):
        """visit the maps of a dungeon and free everybody within reach, until nothing new happens"""
        for r in range(rounds):
            n=0
            for m in maps:
                if not [l for l in LAIR if l.map==m and not s.freed(l) and l.i not in skip] and r: continue
                q=s.travel(m)
                if q!='ok': print('  no way to',hex(m),q); continue
                if s.boxed(): s.text()
                n+=s.sweep(skip=skip); s.p.save('crawl')
            if not n: break
import heapq
_b={148,149,208,209,200,201,240,241,242,243,164,165,236,237}
BELT={7:_b,8:_b,9:_b,11:_b}
@_add
class _DJ:
    def tids(s):
        w,h=s.size; pw,ph=max(w//16,1),max(h//16,1); b=s.p.b(0x353); a=np.concatenate([s.p.ram[((b+k)&255)<<8:(((b+k)&255)<<8)+256] for k in range(pw*ph)])
        return a.reshape(ph,pw,16,16).transpose(0,2,1,3).reshape(ph*16,pw*16)
    _bfs0=SB._bfs
    def _bfs(s,dst=None,near=False,block=()):
        """like the plain search, but goes around belts and spikes where it can"""
        bad=BELT.get(s.mid)
        if not bad or dst is None: return s._bfs0(dst,near,block)
        a=s.solid(); H,W=a.shape; b=bytearray((a!=0).astype(np.uint8).tobytes()); c0=np.where(np.isin(s.tids(),list(bad)),25,1).ravel().tolist(); x,y=s.pos; st=y*W+x
        for t in block:
            if 0<=t[0]<W and 0<=t[1]<H: b[t[1]*W+t[0]]=1
        dx,dy=dst; goal={dy*W+dx}|({(dy+j)*W+dx+i for i,j in D.values() if 0<=dx+i<W and 0<=dy+j<H} if near else set())
        if not near and tuple(dst) not in block: b[dy*W+dx]=0
        pre={st:None}; cost={st:0}; q=[(0,st)]
        while q:
            k,c=heapq.heappop(q)
            if k>cost[c]: continue
            if c in goal: return c,pre,W
            cx=c%W
            for d,n in (('up',c-W),('down',c+W),('left',c-1 if cx else -1),('right',c+1 if cx<W-1 else -1)):
                if 0<=n<W*H and not b[n]:
                    e=k+c0[n]
                    if e<cost.get(n,1e9): cost[n]=e; pre[n]=(c,d); heapq.heappush(q,(e,n))
        return None,pre,W
METAL={(0,0x27),(1,0x49),(2,0x3e),(4,0x1f),(4,0x20)}; SPIRIT={(1,0x33),(5,0x0d)}
@_add
class _K:
    _sweep0=SB.sweep
    def sweep(s,log=True,skip=()):
        it=s.items(); sk=set(skip)
        for l in LAIR:
            if (l.act,l.enemy) in METAL and 5 not in it or (l.act,l.enemy) in SPIRIT and 6 not in it: sk.add(l.i)
        return s._sweep0(log,sk)
@_add
class _FL:
    _go2=SB.go
    def flow(s,dst,near=False,lim=2400,block=()):
        """steering in small bits, for floors that move"""
        p=s.p; m=s.mid; t=p.f; hits=0; last=None; still=0
        while p.f-t<lim:
            if s.mid!=m: s.settle(); return 'map'
            if s.boxed(): s.text()
            x,y=s.px; c=((x+8)//16,(y-8)//16)
            if hits<30 and s.hit(26): hits+=1; continue
            hits=0; s.heal()
            if (c==dst or near and abs(c[0]-dst[0])+abs(c[1]-dst[1])==1):
                if abs(x-c[0]*16)<=4 and abs(y-c[1]*16-16)<=4 or c==dst and s.pos==dst:
                    if int(s.tids()[c[1]][c[0]]) not in BELT[s.mid]: s.align()
                    return 'ok'
            e,pre,W=s._bfs(tuple(dst),near,set(block),start=c)
            if e is None: return 'noway'
            o=[]
            while pre[e]: e,d=pre[e]; o.append(d)
            if not o: d='left' if x>c[0]*16 else 'right' if x<c[0]*16 else 'up' if y>c[1]*16+16 else 'down'; p.run(d,1); p.run("",3); continue
            d=o[-1]; dx,dy=D[d]; k=2
            if dx and abs(y-c[1]*16-16)>4:
                r=[(c[0]+dx,q) for q in {(y-16)//16,(y-1)//16}]
                if any(s.col(*q)&15 for q in r): d='up' if y>c[1]*16+16 else 'down'; k=1
            if dy and abs(x-c[0]*16)>4:
                r=[(q,c[1]+dy) for q in {x//16,(x+15)//16}]
                if any(s.col(*q)&15 for q in r): d='left' if x>c[0]*16 else 'right'; k=1
            p.run(d,k); (p.run("",3) if k==1 else 0); still=still+1 if s.px==last else 0; last=s.px
            if still>40:
                p.run(random.choice(list(D)),8); still=0
        return 'stuck'
    def go(s,dst,near=False,lim=3000,block=()):
        if s.mid in BELT: return s.flow(tuple(dst),near,block=block)
        return s._go2(dst,near=near,lim=lim,block=block)
import random; random.seed(1)
import re as _re, inspect as _in
for _n in ('_bfs','_bfs0'):                     # both searches may start somewhere else than at the hero's own tile
    _t=_in.getsource(getattr(SB,_n)); _t='\n'.join(l[4:] for l in _t.split('\n')).replace('block=()):','block=(),start=None):',1).replace('x,y=s.pos;','x,y=start or s.pos;',1).replace('s._bfs0(dst,near,block)','s._bfs0(dst,near,block,start)').replace('def _bfs(','def %s('%_n,1)
    _d={}; exec(_t,globals(),_d); setattr(SB,_n,_d[_n])
@_add
class _AL:
    def align(s):
        """stand exactly on a tile"""
        p=s.p
        for ax,(neg,pos) in enumerate((('left','right'),('up','down'))):
            for _ in range(14):
                v=s.px[ax]%16
                if not v: break
                x,y=s.px; cx,cy=x//16,(y-16)//16       # the tile towards smaller numbers
                free=not s.col(cx,cy if ax else (y-8)//16)&15
                go=neg if v<=8 and free else pos
                a=s.px; p.run(go,1); p.run('',1)
                if s.px==a: p.run(pos if go==neg else neg,1); p.run('',1)
@_add
class _AW:
    _align0=SB.align
    def align(s):
        """stand exactly on a tile; if a belt pushed the hero off the grid, bump into a wall first"""
        p=s.p; belts=BELT.get(s.mid,set())
        for ax,(neg,pos) in enumerate((('left','right'),('up','down'))):
            if s.px[ax]%8 and not getattr(s,'_busy',False):
                s._busy=True
                try:
                    T_=s.tids(); R=s.reach(); C=[]
                    for q in R:
                        if int(T_[q[1]][q[0]]) in belts: continue
                        for d in (neg,pos):
                            t=(q[0]+D[d][0],q[1]+D[d][1])
                            if s.col(*t)&15 and t[1]<len(T_) and t[0]<len(T_[0]) and min(t)>=0 and int(T_[t[1]][t[0]]) not in belts: C.append((abs(q[0]-s.pos[0])+abs(q[1]-s.pos[1]),q,d))
                    for _,q,d in sorted(C)[:12]:
                        s.flow(q,lim=300) if belts else s._go2(q,lim=30)
                        p.run(d,24); p.run('',6)
                        if s.px[ax]%8==0: break
                finally: s._busy=False
            for _ in range(6):
                v=s.px[ax]%16
                if v%8: break
                if not v: break
                x,y=s.px; free=not s.col(x//16 if ax==0 else (x+8)//16,(y-8)//16 if ax==0 else (y-16)//16)&15
                p.run(neg if free else pos,1); p.run('',5)
@_add
class _FL2:
    def flow(s,dst,near=False,lim=2400,block=()):
        """steering in small bits, for floors that move: aim for the middle of every opening"""
        p=s.p; m=s.mid; t=p.f; hits=0; last=None; still=0; aim=None; belts=BELT.get(m,set())
        F=lambda x,y:not s.col(x,y)&15
        while p.f-t<lim:
            if s.mid!=m: s.settle(); return 'map'
            if s.boxed(): s.text()
            x,y=s.px; c=((x+8)//16,(y-8)//16)
            if hits<12 and s.hit(26): hits+=1; continue
            s.heal()
            if (c==tuple(dst) or near and abs(c[0]-dst[0])+abs(c[1]-dst[1])==1) and abs(x-c[0]*16)<=4 and abs(y-c[1]*16-16)<=4:
                if not getattr(s,'_busy',False) and int(s.tids()[c[1]][c[0]]) not in belts: s.align()
                return 'ok'
            e,pre,W=s._bfs(tuple(dst),near,set(block),start=c)
            if e is None: return 'noway'
            o=[]
            while pre[e]: e,d=pre[e]; o.append(d)
            if not o: d='left' if x>c[0]*16 else 'right' if x<c[0]*16 else 'up' if y>c[1]*16+16 else 'down'; p.run(d,1); p.run('',3); continue
            d=o[-1]; dx,dy=D[d]; i=0 if dy else 1; v=x if dy else y-16; k=c[0] if dy else c[1]; oth=c[1] if dy else c[0]; dd=dy or dx
            G=(lambda q:F(q,oth+dd) and F(q,oth)) if dy else (lambda q:F(oth+dd,q) and F(oth,q))
            lo=hi=k
            while k-lo<2 and G(lo-1): lo-=1
            while hi-k<2 and G(hi+1): hi+=1
            lo,hi=lo*16,hi*16; neg,pos=('left','right') if dy else ('up','down')
            if v<lo: aim=min((lo+hi)//2,lo+8); go=pos
            elif v>hi: aim=max((lo+hi)//2,hi-8); go=neg
            elif aim is not None and abs(v-aim)>3 and (v<lo+4 or v>hi-4) and hi>lo: go=pos if v<aim else neg
            else: aim=None; go=d
            p.run(go,2); still=still+1 if s.px==last else 0; last=s.px; hits=max(0,hits-1) if still==0 else hits
            if still>40: p.run(random.choice(list(D)),8); still=0
        return 'stuck'
@_add
class _FL3:
    def field(s,dst,near,block=()):
        """distance to the goal from every tile"""
        a=s.solid(); H,W=a.shape; b=bytearray((a!=0).astype(np.uint8).tobytes()); belts=BELT.get(s.mid,set())
        c0=np.where(np.isin(s.tids(),list(belts)),getattr(s,'_bc',12),1).ravel().tolist() if belts else [1]*(W*H)
        for t in block:
            if 0<=t[0]<W and 0<=t[1]<H: b[t[1]*W+t[0]]=1
        dx,dy=dst; G=[(dx,dy)] if not near else [(dx+i,dy+j) for i,j in D.values()]+[(dx,dy)]
        if not near and tuple(dst) not in block: b[dy*W+dx]=0
        f={}; q=[]
        for gx,gy in G:
            if 0<=gx<W and 0<=gy<H and not b[gy*W+gx]: f[gy*W+gx]=0; q.append((0,gy*W+gx))
        heapq.heapify(q)
        while q:
            k,c=heapq.heappop(q)
            if k>f[c]: continue
            cx=c%W; e=k+c0[c]
            for n in (c-W,c+W,c-1 if cx else -1,c+1 if cx<W-1 else -1):
                if 0<=n<W*H and not b[n] and e<f.get(n,1e9): f[n]=e; heapq.heappush(q,(e,n))
        return f,W
    def flow(s,dst,near=False,lim=2400,block=()):
        """steering in small bits, for floors that move: aim for the middle of every opening"""
        p=s.p; m=s.mid; t=p.f; hits=0; last=None; still=0; aim=None; belts=BELT.get(m,set()); dst=tuple(dst); f=None; key=None; d=None; n=0
        F=lambda x,y:not s.col(x,y)&15
        while p.f-t<lim:
            if s.mid!=m: s.settle(); return 'map'
            if s.boxed(): s.text()
            x,y=s.px; c=((x+8)//16,(y-8)//16); n+=1
            if n%20==1 or f is None:
                k=hash(s.solid().tobytes())
                if k!=key: f,W=s.field(dst,near,block); key=k
            if hits<6 and s.hit(26): hits+=1; continue
            s.heal(); here=f.get(c[1]*W+c[0])
            if here is None:
                q=[(f.get((c[1]+j)*W+c[0]+i,1e9),e) for e,(i,j) in D.items()]; q=min(q)
                if q[0]>=1e9: return 'noway'
                p.run(q[1],4); continue
            if here==0 and abs(x-c[0]*16)<=4 and abs(y-c[1]*16-16)<=4:
                if not getattr(s,'_busy',False) and int(s.tids()[c[1]][c[0]]) not in belts: s.align()
                return 'ok'
            if here==0: e='left' if x>c[0]*16 else 'right' if x<c[0]*16 else 'up' if y>c[1]*16+16 else 'down'; p.run(e,1); p.run('',3); continue
            C={e:f[(c[1]+j)*W+c[0]+i] for e,(i,j) in D.items() if f.get((c[1]+j)*W+c[0]+i,1e9)<here and 0<=c[0]+i<W}
            if d not in C or C[d]>min(C.values())+3: d=min(C,key=C.get)
            dx,dy=D[d]; v=x if dy else y-16; k=c[0] if dy else c[1]; oth=c[1] if dy else c[0]; dd=dy or dx
            t2=(c[0]+2*dx,c[1]+2*dy); far=f.get(t2[1]*W+t2[0],1e9)<C[d]      # the way goes on in this direction: aim for that opening too
            G=(lambda q:F(q,oth+dd) and F(q,oth) and (not far or F(q,oth+2*dd))) if dy else (lambda q:F(oth+dd,q) and F(oth,q) and (not far or F(oth+2*dd,q)))
            lo=hi=k
            while k-lo<2 and G(lo-1): lo-=1
            while hi-k<2 and G(hi+1): hi+=1
            lo,hi=lo*16,hi*16; neg,pos=('left','right') if dy else ('up','down')
            if aim is not None and not lo<=aim<=hi: aim=None
            tol=7 if lo==hi else 1
            if v<lo-tol: aim=min((lo+hi)//2,lo+8); go=pos
            elif v>hi+tol: aim=max((lo+hi)//2,hi-8); go=neg
            elif aim is not None and abs(v-aim)>3 and (v<lo+4 or v>hi-4) and hi>lo: go=pos if v<aim else neg
            else: aim=None; go=d
            p.run(go,2); still=still+1 if s.px==last else 0; last=s.px
            if still==0 and n%8==0: hits=max(0,hits-1)
            if still>40: p.run(random.choice(list(D)),8); still=0; d=None
        return 'stuck'
BOSS={12:0x940,}
@_add
class _BO:
    def boss(s,main,lim=14000,hold='',reach=46,log=True):
        """fight one big enemy: stand before it and strike"""
        p=s.p; t=p.f; h0=None; m=s.mid; last=p.f
        while p.f-t<lim:
            s.heal(); hp=p.b(main+0x25)
            if s.mid!=m: return 'another map'
            if s.boxed(): s.text()
            if hp!=h0 and log: print(f'   boss {hp} at {p.f-t}, hero {s.px}',flush=True); h0=hp; last=p.f
            if hp==0 or p.b(main+0x25)>0x80: break
            bx,by=p.sw(main),p.sw(main+2); x,y=s.px; dx,dy=bx-x,by-y
            if abs(dx)<20 and abs(dy)<reach: d='up' if dy<0 else 'down'
            elif abs(dy)<20 and abs(dx)<reach: d='left' if dx<0 else 'right'
            else:
                w=s.path((bx//16,(by-8)//16),near=True)
                if not w:
                    R=s.reach(); q=min(R,key=lambda q:abs(q[0]*16-bx)+abs(q[1]*16+16-by)); w=s.path(q)
                if w: p.run(w[0]+('+'+hold if hold else ''),4)
                else: p.run(('left' if dx<0 else 'right') if abs(dx)>abs(dy) else ('up' if dy<0 else 'down'),2); p.run('b',4); p.run('',6)
                continue
            p.run(d,2); p.run('b',4); p.run('',8)
        p.run('',200); return 'beaten' if p.b(main+0x25) in(0,) else 'time'
@_add
class _GO3:
    def go(s,dst,near=False,lim=3000,block=()):
        if s.mid in BELT:
            for c,l in ((12,1500),(1,2400),(3,2400)):
                s._bc=c; r=s.flow(tuple(dst),near,lim=l,block=block); s._bc=12
                if r!='stuck': return r
            return r
        return s._go2(dst,near=near,lim=lim,block=block)
@_add
class _GO4:
    _go4=SB.go
    def go(s,dst,near=False,lim=3000,block=()):
        """doors on the way are walls, unless the way leads there"""
        dt={(d[0]+i,d[1]+j) for d in DOOR.get(s.mid,[]) for i in range(d[2]) for j in range(d[3])}-{tuple(dst),s.pos}
        r=s._go4(dst,near=near,lim=lim,block=set(block)|dt)
        return r if r!='noway' or not dt else s._go4(dst,near=near,lim=lim,block=block)
@_add
class _TX:
    def read(s,k,name='talk',scale=.8,cols=6,maxn=24):
        """talk to person k (script pointer) and photograph the pages"""
        ims=[]; t=s.people().get(k)
        if not t: return 'gone'
        for _ in range(3):
            r=s.reachto(s.people()[k])
            if r!='ok': return r
            s.face(s.people()[k]); s.p.tap('b',5,30)
            if s.boxed(): break
        else: return 'silent'
        b=s.items(); idle=0
        while idle<5 and len(ims)<80:
            if s.boxed():
                s.p.run('',70); im=s.p.pic(); im=im[100:215]
                if not ims or np.abs(im[20:].astype(int)-ims[-1][20:]).mean()>4: ims.append(im)
                s.p.tap('b',5,6); idle=0
            else: s.p.run('',12); idle+=1
        sheet(ims[:maxn],A+name+'.png',cols,scale); return len(ims),[i for i in s.items() if i not in b]
@_add
class _CT:
    _reachto0=SB.reachto
    def reachto(s,t,near=True,tries=14):
        """also to people behind a counter or a bed"""
        def over():
            for dx,dy in D.values():
                mid=(t[0]+dx,t[1]+dy); q=(t[0]+2*dx,t[1]+2*dy)
                if (s.col(*mid)&15 in(6,) or s.col(*mid)&0xf0) and s.col(*q)==0 and s.path(q) is not None: return q
        if near:
            q=over()
            if q: return s.go(q)
        r=s._reachto0(t,near,tries)
        if r=='noway' and near:
            q=over()
            if q: return s.go(q)
        return r
def talks(s,ks,maxn=8,w=4):
    from PIL import Image
    o=[]
    for k in ks:
        if os.path.exists(A+'talk_.png'): os.remove(A+'talk_.png')
        print(hex(k),s.people().get(k),s.read(k,'talk_',1,w,maxn),flush=True)
        if os.path.exists(A+'talk_.png'): o.append(Image.open(A+'talk_.png').copy())
    if not o: return
    W=max(x.width for x in o); h=sum(x.height for x in o); c=Image.new('RGB',(W,h)); y=0
    for x in o: c.paste(x,(0,y)); y+=x.height
    c.resize((W*3//4,h*3//4)).save(A+'talk.png')
SB.talks=talks
for _l in LAIR: _l.to=(_l.raw[0],_l.raw[2],_l.raw[3])       # where the freed one appears: map, x, y
@_add
class _LV:
    _leave1=SB.leave
    def leave(s,k):
        r=s._leave1(k)
        if r=='noway':
            t=DOOR[s.mid][k][:2]; q=s.reachto(tuple(t),near=False)
            if q=='map': return True
            if q=='ok': return s._leave1(k)
        return r
SHRINE=(0,0x14,0x28,0x3c,0x50,0x64,0x78)
@_add
class _SH:
    def shrine(s):
        """to the nearest Master's Shrine"""
        for m in sorted(SHRINE,key=lambda m:0 if s.mid==m else 1):
            if s.mid==m: return m
        r=[m for m in SHRINE if s.travel(m)=='ok'][:1]; return r and r[0]
    def altar(s):
        s.go((7,5)); s.go((7,4)); p=s.p; p.run('up',12)
        for _ in range(20):
            p.run('',10)
            if s.boxed(): break
        for _ in range(14):                      # until the choice Record / Move / Quit stands
            p.run('',60)
            m=p.vram[0x5800:0x5c00].reshape(32,32)
            if (m[8:14,3:12]!=0).sum()>30 and len(np.unique(m[8:14,3:12]))>12: return True
            p.tap('b',5,30)
        return False
    def record(s):
        s.altar(); p=s.p; p.tap('b',5,60); a=p.f
        for _ in range(12):
            p.tap('b',5,70)
            if not s.boxed(): break
        s.settle(); return not s.boxed()
    def move(s,n,pics=False):
        """by the shrine to place n of the list"""
        s.altar(); p=s.p; m=s.mid; ims=[]; p.tap('down',4,20); p.tap('b',5,70); ims.append(p.pic())
        for _ in range(6):
            if (p.vram[0x5800:0x5c00].reshape(32,32)[8:14,3:12]!=0).sum()>20 and _: break
            p.run('',40)
        for _ in range(n): p.tap('down',4,16)
        ims.append(p.pic()); p.tap('b',5,90); ims.append(p.pic())
        for _ in range(8):
            if s.mid!=m: break
            p.tap('b',5,60); ims.append(p.pic())
        s.settle(); s.text(); 
        if pics: sheet(ims,A+'move.png',4,1)
        return s.mid
@_add
class _E3:
    def equip(s,i):
        """put something on through the menu; the cursor starts where something is marked"""
        p=s.p; k=s.KIND(i); c=10 if k==3 else 2; base=(1,9,17,25)[k]; n=i-base; a0=(0x1b1e,0x1b26,0x1b2e,0x1b36)[k]; ln=8 if k<3 else 40
        if i not in s.items(): return 'not owned'
        for _ in range(3):
            if p.b(0x1b5e+2*k)==i: return 'on'
            start=next((j for j in range(ln) if p.b(a0+j)&0x80),0)
            p.tap('x',5,60)
            for _ in range(k): p.tap('down',4,20)
            p.tap(s.ok,4,36); dy,dx=(n//c-start//c,n%c-start%c) if k==3 else (n%4-start%4,n//4-start//4)
            for _ in range(abs(dy)): p.tap('down' if dy>0 else 'up',4,16)
            for _ in range(abs(dx)): p.tap('right' if dx>0 else 'left',4,16)
            p.tap(s.ok,4,36); ok=p.b(0x1b5e+2*k)==i
            if not ok: s.show('equip')
            for _ in range(6):
                p.tap('y',5,40)
                if p.b(0x3e1)==1 and p.b(0x3b6)==1: break
            s.settle()
        return 'on' if p.b(0x1b5e+2*k)==i else 'failed'
@_add
class _EX:
    def region(s): return (s.mid,min(s.reach()))
    def odoors(s,maps):
        R=s.reach(); o=[]
        for k,d in enumerate(DOOR.get(s.mid,[])):
            if MAPID.get((d[4],d[5])) not in maps: continue
            if any((d[0]+i,d[1]+j) in R or any((d[0]+i+a,d[1]+j+b) in R for a,b in D.values()) for i in range(d[2]) for j in range(d[3])): o.append(k)
        return o
    def explore(s,maps,sweep=True,lim=400,stop=lambda:False):
        """go through every door of a dungeon, area by area, and free everybody"""
        s.tried=set(); s._nod.clear(); E={}; bad={}; maps=set(maps); freed0=None
        for _ in range(lim):
            if stop(): return 'stop'
            if s.boxed(): s.text()
            if sweep and s.mid in maps: s.sweep(quiet=True)
            n=sum(1 for l in LAIR if l.map in maps and s.freed(l))
            if freed0 is not None and n!=freed0: bad.clear()          # something was opened: try again
            freed0=n
            key=s.region(); e=E.setdefault(key,{}); doors=[k for k in s.odoors(maps) if bad.get((key,k),0)<2]
            new=[k for k in doors if k not in e]; path=None
            if new:
                x,y=s.pos; k=min(new,key=lambda k:abs(DOOR[s.mid][k][0]-x)+abs(DOOR[s.mid][k][1]-y))
            else:
                pre={key:None}; q=[key]; goal=None
                while q:
                    c=q.pop(0)
                    if c!=key and (E.get(c) is None or any(z not in E[c] for z in E.get('doors',{}).get(c,[])) or c not in E.get('n',{}) or E['n'][c]!=n): goal=c; break
                    for z,t in E.get(c,{}).items():
                        if isinstance(t,tuple) and t not in pre: pre[t]=(c,z); q.append(t)
                if goal is None:
                    hard=[(m,k) for m in {c[0] for c in E if isinstance(c,tuple)}|{s.mid} if m in TOWNS for k in range(len(DOOR.get(m,[]))) if MAPID.get(DOOR[m][k][4:6]) in maps and (m,k,n) not in s.tried]
                    if not hard: return 'all seen'
                    hard.sort(key=lambda q:q[0]!=s.mid); m,k=hard[0]; s.tried.add((m,k,n))
                    if m!=s.mid and s.travel(m)!='ok': continue
                    kb=s.region(); r=s.leave(k); print('   hidden door',hex(m),k,r,'->',hex(s.mid),s.pos,flush=True)
                    if r is True and s.mid!=m: E.setdefault(kb,{})[k]=s.region()
                    continue
                while pre[goal][0]!=key: goal=pre[goal][0]
                k=pre[goal][1]
            E.setdefault('doors',{})[key]=doors; E.setdefault('n',{})[key]=n
            m=s.mid; r=s.leave(k)
            if r is not True: bad[(key,k)]=bad.get((key,k),0)+1; e.pop(k,None); print('   door',hex(m),k,r,flush=True); continue
            t=s.region(); e[k]=t; print('   door',hex(m),k,'->',hex(s.mid),s.pos,flush=True); s.p.save('crawl')
        return 'limit'
    _sweep1=SB.sweep
    def sweep(s,log=True,skip=(),quiet=False):
        if quiet:
            import io,contextlib
            b=io.StringIO()
            with contextlib.redirect_stdout(b): r=s._sweep1(log,skip)
            t=[]
            for q in b.getvalue().split('\n'):
                if q.strip() and 'freed 0 left' not in q and ' noway ' not in q and not (t and q.split(' at ')[0]==t[-1].split(' at ')[0] and 'freed' not in q): t.append(q[:150])
            if t: print('\n'.join(t),flush=True)
            return r
        return s._sweep1(log,skip)
SWLEV=[ROMB[0x161ce+2*i]|ROMB[0x161cf+2*i]<<8 for i in range(8)]
@_add
class _BS:
    def arm(s):
        """the best sword and armour the level allows"""
        it=s.items(); lv=s.level; r=[]          # both are written in decimal digits
        for i in (8,6,5,4,3,2,1):
            if i in it and SWLEV[i-1]<=lv: r.append((i,s.equip(i))); break
        for i in range(16,8,-1):
            if i in it: r.append((i,s.equip(i))); break
        return r
@_add
class _IM:
    _foes0=SB.foes
    def foes(s):
        """monsters that can be hurt: what six blows did not move is left alone for a while"""
        if not hasattr(s,'_imm'): s._imm={}; s._cnt={}
        f=s.p.f; o=s._foes0(); return [q for q in o if s._imm.get((s.mid,q['a']),0)<f]
    def swing(s,d):
        s_=s; p=s.p; hx,hy=p.w(0x800),p.w(0x802); F=s.foes(); n=min(F,key=lambda o:abs(o['x']-hx)+abs(o['y']-hy)) if F else None
        p.run(d,2); p.run('b',4); p.run('',10)
        if n:
            k=(s.mid,n['a']); hp=p.b(n['a']+0x25); same=hp==n['hp'] and p.w(n['a']+0x38)==n['t']
            s._cnt[k]=s._cnt.get(k,0)+1 if same else 0
            if s._cnt[k]>=9: s._imm[k]=p.f+1500; s._cnt[k]=0
@_add
class _TW:
    def left(s,act): return [(l.i,hex(l.map),l.x,l.y) for l in LAIR if l.act==act and not s.freed(l) and l.n and l.enemy!=0xff]
    def tour(s,maps,lim=60):
        """visit every place of a town once, talk to everybody, open every chest"""
        seen=set(); maps=set(maps); talked=set(); E={}
        for _ in range(lim):
            key=s.region()
            if key not in seen:
                seen.add(key); s.loot(); L=s.town(skip=[k for k in s.people() if (s.mid,k) in talked],quiet=True)
                for k,t,r in L:
                    if r not in('noway',): talked.add((s.mid,int(k,16)))
                g=[f'{k}{t} {r}' for k,t,r in L if 'gave' in r]; print('  place',hex(s.mid),s.pos,'talked',len(L),'no way',[(k,t) for k,t,r in L if r=='noway'],*g,flush=True)
                key=s.region()
            R=s.odoors(maps); new=[k for k in R if (key,k) not in E]
            if new: k=new[0]
            else:
                pre={key:None}; q=[key]; goal=None
                while q:
                    c=q.pop(0)
                    if c!=key and any((c,z) not in E for z in E.get(('d',c),[])): goal=c; break
                    for (a,z),t in [(i,j) for i,j in E.items() if i[0]==c]:
                        if t not in pre and t: pre[t]=(c,z); q.append(t)
                if not goal: return 'seen'
                while pre[goal][0]!=key: goal=pre[goal][0]
                k=pre[goal][1]
            E[('d',key)]=R; r=s.leave(k); E[(key,k)]=s.region() if r is True else None
            if s.boxed(): s.text()
        return 'limit'
    _town0=SB.town
    def town(s,skip=(),only=None,quiet=False):
        if not quiet: return s._town0(skip,only)
        import io,contextlib
        with contextlib.redirect_stdout(io.StringIO()): return s._town0(skip,only) or []
@_add
class _ND:
    def go(s,dst,near=False,lim=3000,block=()):
        dt={(d[0]+i,d[1]+j) for d in DOOR.get(s.mid,[]) for i in range(d[2]) for j in range(d[3])}-{tuple(dst),s.pos}
        r=s._go4(dst,near=near,lim=lim,block=set(block)|dt)
        return r if r!='noway' or not dt or getattr(s,'_stay',False) else s._go4(dst,near=near,lim=lim,block=block)
    _town2=SB.town
    def town(s,*a,**k):
        s._stay=True
        try: return s._town2(*a,**k)
        finally: s._stay=False
@_add
class _RT:
    def readtour(s,maps,only=None):
        """tour that photographs every conversation (talk_<n>.png)"""
        from PIL import Image
        got={}; old=SB.town
        def rd(self,skip=(),only_=None,quiet=False):
            for k in list(s.people()):
                if (s.mid,k) in got: continue
                f=A+'talk_.png'
                if os.path.exists(f): os.remove(f)
                m=s.mid; s._stay=True; r=s.read(k,'talk_',1,4,8); s._stay=False
                if s.mid!=m: print('    leads to',hex(s.mid),hex(k),flush=True); break
                if os.path.exists(f): got[(m,k)]=(Image.open(f).copy(),s.pos,r)
            return []
        SB.town=rd
        try: print(s.tour(maps))
        finally: SB.town=old
        o=list(got.items()); n=0
        while o:
            pg=[]; h=0
            while o and h+o[0][1][0].height<1500: pg.append(o.pop(0)); h+=pg[-1][1][0].height
            c=Image.new('RGB',(1044,h)); y=0
            for (m,k),(im,pos,r) in pg: print(f'  sheet {n} y {y*3//4}:',hex(m),hex(k),pos,r); c.paste(im,(0,y)); y+=im.height
            c.resize((1044*3//4,h*3//4)).save(A+f'read{n}.png'); n+=1
@_add
class _GT:
    def goto(s,maps,m,t,near=True):
        """to a tile that may only be reached through other places"""
        f=lambda:s.mid==m and s.path(t,near=near) is not None
        if not f():
            import io,contextlib
            with contextlib.redirect_stdout(io.StringIO()): s.explore(maps,sweep=False,stop=f)
        return s.go(t,near=near) if f() else 'nowhere'
@_add
class _DM:
    def dream(s,back):
        """inside a dream: step on the green tile, then talk to somebody to wake up"""
        L=[l for l in LAIR if l.map==s.mid]; m=s.mid
        for l in L:
            for _ in range(3):
                if s.freed(l): break
                r=s.go((l.x,l.y)); s.p.run('',100); s.text(); s.scene()
            print('   dream tile',l.i,r,s.freed(l),flush=True)
        for _ in range(3):
            if s.mid!=m: break
            for k,t in list(s.people().items()):
                r=s.ask(t); print('   dream talk',hex(k),t,r,flush=True); s.settle()
                if s.mid!=m: break
        return hex(s.mid),s.pos
RAFT={0x8dc,0x86c,0x85e,0x888}
@_add
class _RF:
    def rafts(s):
        """rafts whose deck can be reached: {pointer+place: tile}"""
        R=s.reach(); o={}
        for q in s.objs():
            if q['t'] in RAFT and q['pc']>>16==3:
                c=(q['x']//16,q['y']//16-1); n=[(c[0]+i,c[1]+j) for i in (-1,0,1,2) for j in (-1,0,1,2) if (c[0]+i,c[1]+j) in R]
                if n: o[(q['a'],c)]=n
        return o
    def ride(s,tiles):
        """step onto the raft and wait until it lands"""
        p=s.p; a=s.pos
        for t in sorted(tiles,key=lambda t:abs(t[0]-a[0])+abs(t[1]-a[1])):
            if s.go(t)!='ok': continue
            b=s.pos
            for d in D:
                p.run(d,14); p.run('',10)
                if s.boxed(): s.text()
                q=s.pos
                if abs(q[0]-b[0])+abs(q[1]-b[1])>2: break
            for _ in range(60):
                x=s.px; p.run('',12)
                if s.px==x: break
            s.align()
            if abs(s.pos[0]-b[0])+abs(s.pos[1]-b[1])>4: return True
        return False
@_add
class _HU:
    _fight0=SB.fight
    def fight(s,until,lim=12000,home=None,rng=40):
        """as before; when a lair's own monster has strayed, go after it"""
        p=s.p; t=p.f; l=next((l for l in LAIR if home and l.map==s.mid and (l.x,l.y)==tuple(home)),None)
        while p.f-t<lim:
            r=s._fight0(until,lim=900,home=home,rng=rng)
            if r is not False: return r
            L=l and s.lob(l)
            if not L: continue
            c=p.w(L['a']+0x3e)
            if 0x840<=c<0x1c00 and p.w(c+0x38)==L['t'] and p.b(c+0x25):
                q=(p.sw(c)//16,p.sw(c+2)//16-1)
                if max(abs(q[0]-home[0]),abs(q[1]-home[1]))>5:
                    s.go(q,near=True,lim=200); r=s._fight0(lambda:until() or p.w(L['a']+0x3e)!=c or not p.b(c+0x25),lim=1500,home=q)
                    if until(): return True
                    if r is None: return None
        return False
@_add
class _HU2:
    def strays(s,l):
        """monsters of a lair that are alive somewhere on the map"""
        L=s.lob(l); own=[]
        if not L: return own
        for o in s.objs():
            if o['t']==L['t'] and o['a']!=L['a'] and o['hp'] and o['pc']>>16==0x1f and o['n']>=L['n']: own.append((o['x']//16,o['y']//16-1,o['a']))
        return own
    def fight(s,until,lim=12000,home=None,rng=40):
        p=s.p; t=p.f; l=next((l for l in LAIR if home and l.map==s.mid and (l.x,l.y)==tuple(home)),None)
        while p.f-t<lim:
            r=s._fight0(until,lim=700,home=home,rng=rng)
            if r is not False or not l: return r
            same=[m for m in LAIR if m.map==s.mid and m.act==l.act and m.enemy==l.enemy and m.i!=l.i and not s.freed(m)]
            for x,y,a in sorted(s.strays(l),key=lambda q:(q[2]!=p.w((s.lob(l) or {'a':0x800})['a']+0x3e),abs(q[0]-l.x)+abs(q[1]-l.y)))[:3]:
                if same and p.w(s.lob(l)['a']+0x3e)!=a and max(abs(x-l.x),abs(y-l.y))>9: continue      # may belong to another lair
                if s.path((x,y),near=True) is None:
                    R=s.reach(); q=min(R,key=lambda q:abs(q[0]-x)+abs(q[1]-y))
                else: q=(x,y)
                s.go(q,near=q==(x,y),lim=200); r=s._fight0(lambda:until() or not p.b(a+0x25) or p.w(a+0x38)!=(s.lob(l) or {'t':0})['t'],lim=1200,home=q)
                if until(): return True
                if r is None: return None
        return False
@_add
class _FY:
    def fly(s,keys,dest=None):
        """by the shrine's Move to another region: keys = the presses on the world map"""
        p=s.p; m=s.mid; print('  altar',s.altar()); p.tap('down',4,20); p.tap('b',5,60)
        for _ in range(12):
            if s.mid!=m: break
            p.run('',30)
        p.run('',200); ims=[p.pic()]
        for k in keys:
            a=s.pos
            for _ in range(5):
                p.tap(k,8,30)
                for _ in range(12):
                    if s.pos!=a: break
                    p.run('',15)
                if s.pos!=a: break
            p.run('',240); ims.append(p.pic())
        for i in range(12):
            if i%4==0: p.tap('b',6,20)
            p.run('',60)
            if s.mid!=0xf: break
        ims.append(p.pic()); s.settle(); s.text(); sheet(ims,A+'fly.png',4,1); return hex(s.mid)
@_add
class _CY:
    def cycle(s,town,dung,n=4,wear=()):
        """dungeon and town in turn until nothing changes"""
        for i in range(n):
            a=(sum(s.freed(l) for l in LAIR),tuple(s.items()))
            if s.travel(town[0])!='ok': s.explore(set(town)|set(dung)|set(SHRINE),sweep=False,stop=lambda:s.mid==town[0])
            print(s.tour(town)); s.arm()
            for w in wear: s.equip(w)
            for l in s.explore(set(town)|set(dung)|{s.shr},stop=lambda:False),: print(l)
            b=(sum(s.freed(l) for l in LAIR),tuple(s.items())); print(f'== round {i}: freed {b[0]-a[0]}, items',[x for x in b[1] if x not in a[1]],'level',s.level,flush=True)
            if a==b: break
        print('left',s.left(s.a_))
TOWNS={1,2,3,4,0x15,0x16,0x17,0x18,0x29,0x2b,0x2c,0x3d,0x3e,0x51,0x52,0x53,0x54,0x65,0x66,0x67}
SB.tried=set()
@_add
class _TV:
    _leave2=SB.leave
    def leave(s,k):
        if s.mid==0x29 and k==1 and s.path((31,63)) is None: s.reachto((33,57))
        return s._leave2(k)
    def travel(s,dest,near=None,ban=()):
        """walk through doors to map number dest; a door that led nowhere twice is left out"""
        ban=set(ban); used={}
        for _ in range(40):
            if s.mid==dest: return 'ok'
            pre={s.mid:None}; q=[s.mid]
            while q and dest not in pre:
                c=q.pop(0)
                for k,d in enumerate(DOOR.get(c,[])):
                    t=MAPID.get((d[4],d[5]))
                    if t is not None and t not in pre and (c,k) not in ban: pre[t]=(c,k); q.append(t)
            if dest not in pre: return 'noroute'
            t=dest
            while pre[t][0]!=s.mid: t=pre[t][0]
            e=pre[t]; r=s.leave(e[1]); print('   door',hex(e[0]),e[1],r,'->',hex(s.mid),s.pos,flush=True)
            used[e]=used.get(e,0)+1
            if r is not True or used[e]>1: ban.add(e)
        return 'lost'
@_add
class _AC:
    def play(s,act,maps,towns,n=4,before=lambda s:None):
        """a whole region: dungeons and town in turn until nothing changes"""
        for i in range(n):
            a=(len(s.left(act)),tuple(s.items())); s.arm(); before(s); print(s.explore(maps)); s.p.save(f'a{act}_{i}')
            if s.travel(towns[0])!='ok': s.goto(maps,towns[0],(0,0)) if 0 else None
            print(s.tour(towns)); s.arm(); b=(len(s.left(act)),tuple(s.items())); print(f'== region {act} round {i}: left {b[0]}, new',[x for x in b[1] if x not in a[1]],'level %x'%s.level,'frame',s.p.f,flush=True); s.p.save(f'a{act}_{i}')
            if a==b: break
        print('left',s.left(act))
@_add
class _CU:
    _nod={}                                   # (map, kind of tile, direction) that pushes the hero back
    def _bfs0(s,dst=None,near=False,block=(),start=None):
        a=s.solid(); H,W=a.shape; b=bytearray((a!=0).astype(np.uint8).tobytes()); x,y=start or s.pos; st=y*W+x
        nod={k[1:] for k in s._nod if k[0]==s.mid}; tid=s.tids().ravel().tolist() if nod else None
        for t in block:
            if 0<=t[0]<W and 0<=t[1]<H: b[t[1]*W+t[0]]=1
        goal=set()
        if dst:
            dx,dy=dst
            if near: goal={(dy+j)*W+dx+i for i,j in D.values() if 0<=dx+i<W and 0<=dy+j<H}; goal.add(dy*W+dx)
            else: goal={dy*W+dx}
            if 0<=dx<W and 0<=dy<H and tuple(dst) not in block and not near: b[dy*W+dx]=0
        pre={st:None}; q=[st]; i=0
        if st in goal: return st,pre,W
        while i<len(q):
            c=q[i]; i+=1; cx=c%W
            for d,n in (('up',c-W),('down',c+W),('left',c-1 if cx else -1),('right',c+1 if cx<W-1 else -1)):
                if 0<=n<W*H and n not in pre and not b[n]:
                    if nod and (tid[n],d) in nod: continue
                    pre[n]=(c,d); q.append(n)
                    if n in goal: return n,pre,W
        return None,pre,W
    def _go1(s,dst,near=False,lim=3000,block=()):
        """walk to a tile, hitting what stands in the way"""
        block=set(block); bad={}; s.align(); n=0; hits=0; p=s.p
        while n<lim:
            n+=1
            if s.boxed(): s.text()
            if s.pos==dst: return 'ok'
            if hits<40 and s.hit(): hits+=1; continue
            hits=0; w=s.path(dst,block,near)
            if w is None: return 'noway'
            if not w: return 'ok'
            r=s.step(w[0])
            if r is None: s.settle(); return 'map'
            if not r:
                x,y=s.pos; dx,dy=D[w[0]]; t=(x+dx,y+dy); bad[t]=bad.get(t,0)+1
                if bad[t]==2: s.align()
                if s.mid in (0x2a,0x34) and bad[t]>3 and s.col(*t)==0 and not [o for o in s.objs() if o['hp'] and o['t']!=p.w(0x838) and abs(o['x']-s.px[0])<50 and abs(o['y']-s.px[1])<50] and not (s.px[0]%16 or s.px[1]%16): s._nod[(s.mid,s.tid(*t),w[0])]=1; bad[t]=0
                elif bad[t]>5: block.add(t)
                if s.foes(): p.run('b',4); p.run('',8)
        return 'stuck'
MAPID.update({(7,5):0x34,(8,1):0x2e,(8,2):0x2f,(8,3):0x30,(8,4):0x31,(9,1):0x32,(10,1):0x3d,(11,1):0x3e,(11,2):0x3f,(11,4):0x41,(11,5):0x42,(11,6):0x43,(11,7):0x44,(12,1):0x45,(12,2):0x46,(12,3):0x47,
 (13,1):0x51,(13,2):0x52,(13,3):0x53,(13,4):0x54,(14,1):0x56,(14,2):0x57,(14,3):0x58,(14,4):0x59,(16,1):0x65,(17,1):0x66,(17,2):0x67,(17,3):0x68,(18,1):0x6a,(18,2):0x6b,(18,3):0x6c,(18,4):0x6d,(18,5):0x6e,(18,6):0x6f,(18,7):0x70,(19,1):0x71,(20,1):0x79,(20,2):0x7a,(20,3):0x7b,(21,1):0x7c})
@_add
class _ML:
    _leave3=SB.leave
    def leave(s,k):
        d=DOOR[s.mid][k]; m=s.mid; r=s._leave3(k)
        if r is True and s.mid!=m and (s.act,s.map)==(d[4],d[5]): MAPID[(d[4],d[5])]=s.mid       # as seen
        return r
_i0=SB.__init__
def _init2(s,p): _i0(s,p); s._imm={}; s._cnt={}
SB.__init__=_init2
@_add
class _BF:
    def lairboss(s,l,rounds=60,lim=400,home=None):
        """fight until the lair of a boss is quiet"""
        t=s.p.f
        for i in range(rounds):
            s._imm.clear(); s._cnt.clear(); s._fight0(lambda:s.lob(l) is None,lim=lim,home=home)
            if s.lob(l) is None: break
            if i%10==9: print('   boss',[(hex(o['a']),o['hp']) for o in s._foes0()][:6],s.pos,flush=True)
        s.p.run('',300); s.settle(); r=s.free(l); print('   boss lair',l.i,r,s.p.f-t,'frames'); return r
ICE={0x45:set(range(40,52))|{56,57,59,8,10}}
@_add
class _IC:
    def slides(s,dst,near=False,block=()):
        """way over ice: every push slides until something stops the hero. list of (direction, tile where it ends)"""
        a=s.solid(); T_=s.tids(); H,W=a.shape; ice=ICE[s.mid]; bl=set(block); dst=tuple(dst)
        free=lambda x,y:0<=x<W and 0<=y<H and (a[y][x]==0 or (x,y)==dst and not near) and (x,y) not in bl
        goal={dst} if not near else {(dst[0]+i,dst[1]+j) for i,j in D.values()}|{dst}
        st=s.pos; pre={st:None}; q=[st]
        while q:
            c=q.pop(0)
            if c in goal:
                o=[]
                while pre[c]: o.append((pre[c][1],c)); c=pre[c][0]
                return o[::-1]
            for d,(dx,dy) in D.items():
                x,y=c[0]+dx,c[1]+dy
                if not free(x,y): continue
                while int(T_[y][x]) in ice and free(x+dx,y+dy): x,y=x+dx,y+dy
                if (x,y) not in pre: pre[(x,y)]=(c,d); q.append((x,y))
        return None
    _go5=SB.go
    def go(s,dst,near=False,lim=3000,block=()):
        if s.mid not in ICE or 34 in s.items(): return s._go5(dst,near=near,lim=lim,block=block)
        p=s.p; m=s.mid; bad=0; T0=p.f; hitb={}
        dt={(d[0]+i,d[1]+j) for d in DOOR.get(m,[]) for i in range(d[2]) for j in range(d[3])}-{tuple(dst),s.pos}
        while p.f-T0<9000:
            if s.boxed(): s.text()
            if s.pos==tuple(dst): return 'ok'
            w=s.slides(dst,near,set(block)|dt)
            if w is None: return 'noway'
            if not w: return 'ok'
            d,e=w[0]; n=0
            if s.hit() and bad<20: bad+=1; continue
            p.run(d,5); x=s.px
            for _ in range(200):
                p.run(d if int(s.tids()[min(s.pos[1],s.size[1]-1)][min(s.pos[0],s.size[0]-1)]) not in ICE[m] and s.pos!=e else '',2)
                if s.mid!=m: s.settle(); return 'map'
                n=n+1 if s.px==x else 0; x=s.px
                if n>4: break
            if s.pos!=e:
                bad+=1; t=(s.pos[0]+D[d][0],s.pos[1]+D[d][1]); hitb[t]=hitb.get(t,0)+1
                if hitb[t]>2: block=set(block)|{t}
            if bad>40: return 'stuck'
        return 'stuck'
    _path0=SB.path
    def path(s,dst,block=(),near=False):
        if s.mid in ICE and 34 not in s.items():
            w=s.slides(dst,near,block); return None if w is None else [d for d,_ in w]
        return s._path0(dst,block,near)
    _reach0=SB.reach
    def reach(s,block=()):
        if s.mid not in ICE or 34 in s.items(): return s._reach0(block)
        a=s.solid(); T_=s.tids(); H,W=a.shape; ice=ICE[s.mid]; st=s.pos; seen={st}; q=[st]
        while q:
            c=q.pop()
            for dx,dy in D.values():
                x,y=c[0]+dx,c[1]+dy
                if not(0<=x<W and 0<=y<H) or a[y][x]: continue
                while int(T_[y][x]) in ice and 0<=x+dx<W and 0<=y+dy<H and a[y+dy][x+dx]==0: x,y=x+dx,y+dy
                if (x,y) not in seen: seen.add((x,y)); q.append((x,y))
        return seen
@_add
class _LO:
    _loot0=SB.loot
    def loot(s,*a,**k):
        b=set(s.items()); s._loot0(*a,**k)
        if [i for i in s.items() if i not in b and 0<i<17]: print('   arm',s.arm(),flush=True)
@_add
class _ZP:
    def zap(s,a,shots=10):
        """magic at a monster behind a wall, from the nearest place in line with it"""
        p=s.p; o=next((q for q in s._foes0() if q['a']==a),None); m=19 if 19 in s.items() else 17
        if not o: return True
        x,y=o['x']//16,o['y']//16-1; R=s.reach(); C=[q for q in R if (abs(q[0]-x)<=1 and 1<abs(q[1]-y)<=6) or (abs(q[1]-y)<=1 and 1<abs(q[0]-x)<=7)]
        if not C or m not in s.items(): return False
        s.equip(m); C.sort(key=lambda q:min(abs(q[0]-x),abs(q[1]-y))*3+abs(q[0]-x)+abs(q[1]-y)); t0=o['t']
        for q in C[:3]:
            if s.go(q,lim=300)!='ok': continue
            s.align(); d=('left' if x<q[0] else 'right') if abs(x-q[0])>abs(y-q[1]) else ('up' if y<q[1] else 'down')
            for i in range(shots):
                p.run(d,2); p.run('y',4); p.run('',14); s.heal()
                if not p.b(a+0x25) or p.w(a+0x38)!=t0 or p.b(a+0x25)>100: return True
        return False
    def _unre(s,l):
        """living monsters near a lair that cannot be walked to"""
        L=s.lob(l); 
        if not L: return []
        return [o for o in s._foes0() if o['t']==L['t'] and s.path((o['x']//16,o['y']//16-1),near=True) is None and max(abs(o['x']//16-l.x),abs(o['y']//16-1-l.y))<16]
    _fight3=SB.fight
    def fight(s,until,lim=12000,home=None,rng=40):
        p=s.p; t=p.f; l=next((l for l in LAIR if home and l.map==s.mid and (l.x,l.y)==tuple(home)),None)
        while p.f-t<lim:
            r=s._fight3(until,lim=2600,home=home,rng=rng)
            if r is not False or not l: return r
            U=s._unre(l); S=[o for o in s.objs() if s.lob(l) and o['t']==s.lob(l)['t'] and o['a']!=s.lob(l)['a'] and o['hp'] and o['pc']>>16==0x1f]
            for o in (U+[o for o in S if o not in U])[:5]:
                z=s.zap(o['a']); 
                if until(): return True
                if s.mid!=l.map: return None
        return False
@_add
class _SR:
    def comb(s,x0,x1,y0,y1):
        """step on every tile of an area; something may lie there"""
        b=s.items()
        for y in range(y0,y1):
            for x in (range(x0,x1) if y%2 else range(x1-1,x0-1,-1)):
                if s.path((x,y)) is None: continue
                s.go((x,y)); s.p.run('',12)
                if s.boxed(): s.text()
                n=[i for i in s.items() if i not in b]
                if n: return (x,y),n
        return None
@_add
class _NO:
    _reachto1=SB._reachto0
    def _reachto0(s,t,near=True,tries=14):
        """first by the doors of houses: notches in a wall near the place"""
        r=s.go(t,near=near)
        if r!='noway': return r
        R=s.reach(); dt={(d[0]+i,d[1]+j) for d in DOOR.get(s.mid,[]) for i in range(d[2]) for j in range(d[3])}
        N=[q for q in R if q not in dt and sum((q[0]+a,q[1]+b) in R for a,b in D.values())==1 and max(abs(q[0]-t[0]),abs(q[1]-t[1]))<14]
        for q in sorted(N,key=lambda q:abs(q[0]-t[0])+abs(q[1]-t[1]))[:6]:
            if s.go(q)!='ok': continue
            for d in D:
                e=(q[0]+D[d][0],q[1]+D[d][1])
                if e in R or e in dt: continue
                s.p.run(d,20); s.p.run('',10)
            r=s.go(t,near=near)
            if r!='noway': return r
        return s._reachto1(t,near,tries)
@_add
class _FB:
    def flyer(s,main,lim=20000,center=None,magic=19):
        """a boss that flies about: strike when near, magic when in line"""
        p=s.p; t=p.f; h0=None; m=s.mid
        if magic in s.items(): s.equip(magic)
        while p.f-t<lim and s.mid==m:
            s.heal(); hp=p.b(main+0x25)
            if s.boxed(): s.text()
            if hp!=h0 and (h0 is None or hp//10!=h0//10): print(f'   boss {hp} at {p.f-t}, hero {s.pos}',flush=True)
            h0=hp
            if hp==0 or hp>120: return 'beaten'
            x,y=s.px; bx,by=p.sw(main),p.sw(main+2); dx,dy=bx-x,by-y; d=('left' if dx<0 else 'right') if abs(dx)>abs(dy) else ('up' if dy<0 else 'down')
            if abs(dx)<52 and abs(dy)<60: p.run(d,2); p.run('b',4); p.run('',7)
            elif (abs(dx)<26 and abs(dy)<150 or abs(dy)<26 and abs(dx)<130): p.run(d,2); p.run('y',4); p.run('',9)
            else:
                R=s.reach(); q=min(R,key=lambda q:abs(q[0]*16-bx)+abs(q[1]*16+16-by)+(4*(abs(q[0]-center[0])+abs(q[1]-center[1])) if center else 0)); w=s.path(q)
                p.run(w[0] if w else '',4)
        return 'time' if s.mid==m else 'map'
FLY={0:{'down':0x14},0x14:{'up':0,'right':0x28},0x28:{'left':0x14,'up':0x3c},0x3c:{'down':0x28,'right':0x50},0x50:{'left':0x3c,'up':0x64},0x64:{'down':0x50,'up':0x78},0x78:{'right':0x64}}
TOWNOF={1:0,2:0,3:0,4:0,0x15:0x14,0x29:0x28,0x3d:0x3c,0x51:0x50,0x65:0x64,0x79:0x78}
@_add
class _WM:
    def goregion(s,dst,maps=()):
        """from anywhere: to the nearest shrine, over the world map to shrine dst"""
        if s.mid not in SHRINE:
            for m in SHRINE:
                import io,contextlib
                b=io.StringIO()
                r='x'
                near=[z for z in SHRINE if any(MAPID.get(d[4:6])==z for d in DOOR.get(s.mid,[]))]
                for z in near+[m]:
                    with contextlib.redirect_stdout(b): r=s.travel(z)
                    if r=='ok': break
                if r=='ok': break
        if s.mid==dst: return True
        pre={s.mid:None}; q=[s.mid]
        while q:
            c=q.pop(0)
            for d,t in FLY[c].items():
                if t not in pre: pre[t]=(c,d); q.append(t)
        w=[]; t=dst
        while pre[t]: w.append(pre[t][1]); t=pre[t][0]
        r=s.fly(w[::-1]); print('  flew',w[::-1],r,flush=True); return s.mid==dst
@_add
class _WP:
    _of=SB._oldfree
    def _oldfree(s,l,lim=5000):
        it=s.items(); w=5 if (l.act,l.enemy) in METAL else 6 if (l.act,l.enemy) in SPIRIT else 0; ch=w and w in it and s.p.b(0x1b5e)!=w and s.lob(l)
        if ch: s.equip(w)
        try: return s._of(l,lim)
        finally:
            if ch: s.arm()
@_add
class _DT:
    def phoenix(s,pick,lim=30000,until=lambda:False,verbose=True):
        """strike with the Phoenix in line with the target"""
        p=s.p; t=p.f; h0=None; m=s.mid; n=0
        while p.f-t<lim and s.mid==m and not until():
            s.heal()
            if s.boxed(): s.text(); continue
            o=pick()
            if not o: p.run('',10); n+=1; 
            if not o and n>90: return 'gone'
            if not o: continue
            n=0
            if verbose and o['hp']!=h0 and (h0 is None or o['hp']//10!=h0//10): print('   boss',hex(o['a']),o['hp'],'at',p.f-t,s.pos,flush=True)
            h0=o['hp']; x,y=s.px; dx,dy=o['x']-x,o['y']-y
            if abs(dx)<18: p.run('up' if dy<0 else 'down',2); p.run('b',5); p.run('',12); continue
            if abs(dy)<16: p.run('left' if dx<0 else 'right',2); p.run('b',5); p.run('',12); continue
            d=('left' if dx<0 else 'right') if abs(dx)<abs(dy) else ('up' if dy<0 else 'down'); a=s.px; p.run(d,4)
            if s.px==a: d=('left' if dx<0 else 'right') if d in('up','down') else ('up' if dy<0 else 'down'); p.run(d,6)
        return 'time' if s.mid==m else 'map'
@_add
class _D2:
    def deathtoll(s,lim=60000):
        """second form: put out the blue flames, then strike the skull from below"""
        p=s.p; t=p.f; m=s.mid; h0=None; gone=0
        while p.f-t<lim and s.mid==m:
            s.heal()
            if s.boxed(): s.text(); continue
            F=s._foes0(); b=next((o for o in F if o['a']==0x880),None); x,y=s.px
            if not b:
                gone+=1; p.run('',10)
                if gone>30: return 'beaten',p.f-t
                continue
            gone=0
            if h0 is None or b['hp']//10!=h0//10: print('   Deathtoll',b['hp'],'at',p.f-t,flush=True); 
            h0=b['hp']
            G=[o for o in F if o['y']>150 and not o['g']&0x4000 and o['a'] not in(0x880,0xa40,0xa80,0xac0,0xb00)]
            tg=min(G,key=lambda o:abs(o['x']-x)+abs(o['y']-y)) if G else b
            dx,dy=tg['x']-x,tg['y']-y
            if abs(dx)<18 or (G and abs(dy)<14): d=('up' if dy<0 else 'down') if abs(dx)<18 else ('left' if dx<0 else 'right'); p.run(d,2); p.run('b',5); p.run('',12)
            else:
                a=s.px; p.run('left' if dx<0 else 'right',4)
                if s.px==a: p.run('up' if dy<0 else 'down',4)
        return 'time' if s.mid==m else 'map',p.f-t
@_add
class _GH:
    _solid0=SB.solid
    def solid(s):
        a=s._solid0(); return a&15 if getattr(s,'_ghost',False) else a
    _go8=SB.go
    def go(s,dst,near=False,lim=3000,block=()):
        """in towns somebody may stand in the way: wait until they step aside"""
        r=s._go8(dst,near=near,lim=lim,block=block)
        if r!='noway' or s.mid not in TOWNS or getattr(s,'_ghost',False): return r
        s._ghost=True
        try:
            if s.path(tuple(dst),near=near) is None: return 'noway'
            for _ in range(10):
                s._ghost=True; r=s._go8(dst,near=near,lim=60,block=block); s._ghost=False
                if r in('ok','map'): return r
                s.p.run('',50)
                r=s._go8(dst,near=near,lim=lim,block=block)
                if r!='noway': return r
        finally: s._ghost=False
        return 'noway'
@_add
class _LM:
    _tries={}
    _of2=SB._oldfree
    def _oldfree(s,l,lim=5000):
        """the first try is short: often another lair has to go first"""
        k=s._tries.get(l.i,0); s._tries[l.i]=k+1
        return s._of2(l,(1500,3000,6000,12000)[min(k,3)])
    _fight4=SB.fight
    def fight(s,until,lim=12000,home=None,rng=40):
        p=s.p; t=p.f; T0=lim
        return s._fight4(lambda:until() or p.f-t>T0,lim=lim,home=home,rng=rng) if not until() else True
@_add
class _DT2:
    _go9=SB._go8
    def _go8(s,dst,near=False,lim=3000,block=()):
        """doors on the way are walls, but all tiles of the wanted door are open"""
        T_=[{(d[0]+i,d[1]+j) for i in range(d[2]) for j in range(d[3])} for d in DOOR.get(s.mid,[])]
        dt=set().union(*[t for t in T_ if tuple(dst) not in t]) if T_ else set()
        dt-={s.pos}
        r=s._go4(dst,near=near,lim=lim,block=set(block)|dt)
        return r if r!='noway' or not dt or getattr(s,'_stay',False) else s._go4(dst,near=near,lim=lim,block=block)
@_add
class _WM2:
    def toshrine(s):
        """to the shrine of this region, by whatever way"""
        if s.mid in SHRINE: return True
        b=max(m for m in SHRINE if m<=s.mid); import io,contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            r=s.travel(b)
            if r!='ok': s.explore(set(range(b,b+20)),sweep=False,stop=lambda:s.mid==b)
        print('  shrine',hex(s.mid),r,flush=True); return s.mid==b
    _gr=SB.goregion
    def goregion(s,dst,maps=()):
        return s.toshrine() and s._gr(dst)
    _rec0=SB.record
    def record(s): return s.toshrine() and s._rec0()
@_add
class _LV5:
    _leave5=SB.leave
    def leave(s,k):
        m=s.mid
        if k>=len(DOOR.get(m,[])): return 'no such door'
        try: return s._leave5(k)
        except IndexError:
            if s.mid!=m: s.settle(); return True        # another door was nearer
            raise
SB.ok='b'       # confirms in the menus: 'a' with the port's option "A CONFIRMS IN MENUS" (on when nothing is set)
