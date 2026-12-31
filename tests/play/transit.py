"""Soul Blazer: after every change of the map (doors, dreams, rescues, flights) the picture in the video memory must be the map the game has in its work memory.
usage: T=280 run.sh transit.py SHAPE STATE maps...      e.g. transit.py 4 leg_wood1 0x15 0x16 0x17 0x18      (shape: 1 4:3 .. 4 21:9; 'dream' as a map: the stump's dream)
Checked in the original 256 columns 60 pictures after the change, and again 200 later. The widescreen code writes into the same memory: it once covered the
island in GreenWood with another part of the map after a dream."""
import sys,shutil
SHP,ST=int(sys.argv[1]),sys.argv[2]; TO=sys.argv[3:]
from play import *
from sb import *
p=Play('sb',f'transit_{SHP}_{ST}',files=shapefiles('sb',SHP),god=True); s=SB(p); SB.ok='a'; os.makedirs(p.d+'/st',exist_ok=True); W=lambda a:int(p.ram[a])|int(p.ram[a+1])<<8
for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/full_port/st/{ST}{x}',p.d+'/st/x'+x)
def words(px,py):
    mw,mh=W(0x342),W(0x344); ppr=mw>>8; page=(ppr*(py>>8)+(px>>8))%max(1,ppr*(mh>>8)); Y=(((page+int(p.ram[0x353]))&255)<<8)|((py>>4&15)<<4)|(px>>4&15); e=(W(0x35a)+int(p.ram[Y])*8)&0xffff
    return [(W(e+2*k)&W(0x35c))|(int(p.ram[0x36b])<<8) for k in range(4)]
def match():
    cx,cy=W(0x33a),W(0x33c); T=[(tx,ty,words(tx*8,ty*8)[(ty&1)*2+(tx&1)]) for ty in range((cy>>3)+1,(cy+216)>>3,4) for tx in range((cx>>3)+1,(cx>>3)+31,4)]; v=p.vram
    return max(sum(int(v[(b+(ty&31)*32+(tx&31)+(0x400 if tx>>5&1 else 0)+(o if ty>>5&1 else 0))&0x7fff])==w for tx,ty,w in T)*100//len(T) for b in range(0,0x8000,0x400) for o in (0x400,0x800))
run=p.run; q=dict(id=None,due=[],n=0,bad=0,low=101,on=1)
def r2(b='',n=1,*a,**k):
    r=run(b,n,*a,**k)
    if not q['on']: return r
    i=(int(p.ram[0x314]),int(p.ram[0x316]),W(0x342))
    if i!=q['id']: q['id']=i; q['due']=[p.f+60,p.f+260]
    if q['due'] and p.f>=q['due'][0]:
        q['on']=0
        if i[2]>256 and W(0x344) and W(0x3ca)>=0xa0 and not s.lit and p.f<q['due'][0]+600: q['on']=1; return r          # still dark: look later
        q['due'].pop(0)
        if i[2]>256 and W(0x344) and W(0x3ca)>=0xa0 and s.lit:
            m=match(); f=p.pic(); dark=f is not None and int(np.asarray(f).max())<24
            if dark and m<85: q['black']=q.get('black',0)+1; print('  map %x.%x at %s: the picture is black (compare with shape 1)'%(i[0],i[1],s.pos),flush=True); q['on']=1; return r
            q['n']+=1; q['low']=min(q['low'],m)
            if m<85: q['bad']+=1; p.png(f"{p.d}/bad{q['bad']}.png"); print('  map %x.%x at %s: only %d%% of the picture is the map'%(i[0],i[1],s.pos,m),flush=True)
        q['on']=1
    return r
p.run('',300); p.load('x'); p.run('',5); p.run=r2; t0=time.time()
for m in TO:
    try:
        if m=='dream':
            C2=[0x14,0x15,0x16,0x17,0x18]; s.explore(C2+list(range(0x19,0x23)),sweep=False,stop=lambda:s.mid==0x15); q['on']=0; s.equip(28); q['on']=1; s.goto(C2,0x15,(9,44),False)
            for c in ((9,44),(9,43)):
                s.go(c); p.run('left',6); p.run('',12); p.tap('b',5,40); s.text(); s.settle()
                if s.mid==0x24: break
            s.dream(0x15); s.settle(); p.run('',220)
        else: s.travel(int(m,0)); s.settle(); p.run('',220)
    except Exception as e: print('  no way to',m,repr(e)[:80])
print(ST,'shape',SHP,':',q['n'],'looks after a change,',q['bad'],'with another picture,',q.get('black',0),'black, worst',q['low'],'% ->','ok' if q['n'] and not q['bad'] else 'WRONG'); p.quit(); sys.exit(bool(q['bad']) or not q['n'])
