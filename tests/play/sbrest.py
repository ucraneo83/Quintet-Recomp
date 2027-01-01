"""Soul Blazer: what the recorded playthrough left behind: eight lairs (most of them for the special swords) and 17 chests. From the end of the game back into
every world, through its rooms, with the sword each lair needs. usage: T=3000 run.sh sbrest.py port|emu [world ...]   worlds: 0 to 5"""
import sys,shutil,json,os,time
ARG=sys.argv[1:]; sys.argv=['sbplay.py',ARG[0]]
import sb as _m
from sb import *
from play import *
W=ARG[0]; ONLY=set(map(int,ARG[1:])); SRC=f'{H}/play/run/'+('full_emu' if W=='emu' else 'full_port')+'/st/'; OUT=f'{H}/play/run/sb_rest'; os.makedirs(OUT,exist_ok=True)
p=(Emu if W=='emu' else Play)('sb','sbrest_'+W,**({} if W=='emu' else {'god':True})); s=SB(p); os.makedirs(p.d+'/st',exist_ok=True); p.run('',30)
if W=='port': SB.ok='a'
START=next(n for n in ('leg_redhot1','leg_evil','leg_redhot2') if os.path.exists(SRC+n+'.json'))
for f in os.listdir(SRC):
    if f.rsplit('.',1)[0]==START: shutil.copy(SRC+f,p.d+'/st/x.'+f.rsplit('.',1)[1])
AREA={0:(0,[0,1,2,3,4,5,6,7,8,9,10,11,12]),1:(0x14,[0x14,0x15,0x16,0x17,0x18]+list(range(0x19,0x23))),2:(0x28,[0x28,0x29,0x2a,0x2b,0x2c,0x2e,0x2f,0x30,0x31,0x32,0x34]),3:(0x3c,[0x3c,0x3d,0x3e,0x3f,0x41,0x42,0x43,0x44,0x45,0x46,0x47]),
      4:(0x50,[0x50,0x51,0x52,0x53,0x54,0x56,0x57,0x58,0x59,0x5a,0x5b,0x5c]),5:(0x64,[0x64,0x65,0x66,0x67,0x68,0x6a,0x6b,0x6c,0x6d,0x6e,0x6f,0x70,0x71])}
mark=lambda n:bool(p.b(0x1a7e+(n>>3))>>(n&7)&1); ALL=[(m,)+c for m,L in CHEST.items() for c in L]
left=lambda ms:([(l.i,'%x'%l.map,l.x,l.y) for l in LAIR if l.map in ms and l.map!=0x63 and not s.freed(l)],[('%x'%c[0],c[1],c[2],c[3],'%x'%c[4]) for c in ALL if c[0] in ms and not mark(c[3])])
for a,(shrine,maps) in [(a,AREA[a]) for a in ([int(x) for x in ARG[1:]] or AREA)]:
    if ONLY and a not in ONLY: continue
    p.load('x'); p.run('',20); s.settle(); t0=time.time(); print('== world',a,'from','%x'%s.mid,flush=True)
    try: print('flight',s.goregion(shrine),'%x'%s.mid); b=left(maps); print('left before',b,flush=True); s.arm()
    except Exception as e: print('stopped',repr(e)[:160]); continue
    for m in sorted({int(x[1],16) for x in b[0]}|{int(x[0],16) for x in b[1]}):
        if time.time()-t0>float(os.environ.get('EACH','600')): print('time is up'); break
        try:
            r=s.travel(m)
            if r!='ok': s.explore(maps,stop=lambda:s.mid==m); r='ok' if s.mid==m else r          # not by the plain way: through the rooms
            print('to %x'%m,r,s.pos,flush=True)
            if r=='ok':
                L=[l for l in LAIR if l.map==m and not s.freed(l)]
                for w in {5 if (l.act,l.enemy) in _m.METAL else 6 if (l.act,l.enemy) in _m.SPIRIT else 0 for l in L}:
                    if w: print('sword',w,s.equip(w))
                    s.sweep()
                s.loot(); p.png(f'{OUT}/{m:02x}.png',scale=2)
        except Exception as e: print('   stopped',repr(e)[:160],'%x'%s.mid,s.pos,flush=True)
    c=left(maps); print('left after',c,flush=True); p.save('world%d'%a)
p.quit()
