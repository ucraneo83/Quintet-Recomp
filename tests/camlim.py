from boss_lib import *
from tour import SP,le
k=int(sys.argv[1]); e=Retro(CORE,ROM,H+"/runs/s9x"); e.run(3); O=[]
g=lambda q:w16(bytes(e.wram()),q)
for a in [q for q in SP if q[3]>256][k::6]:
    n,s,i,_,_,x,y=a[:7]; e.load_state(H+"/runs/base.st")
    for f in range(230):
        if f==10: e.poke(0x1b88,bytes.fromhex('28002800'))
        if f==13: e.poke(0x37c,bytes.fromhex(le(x*16)+le(y*16)+"00"))
        if f==16: e.poke(0x318,[s,n])
        e.run()
    mw=g(0x342); mh=g(0x344); R={}
    pics=[]
    for nm,X in (('L',8),('R',mw-8)):
        for f in range(30): e.poke(0x800,bytes.fromhex(le(X))); e.poke(0x1b88,bytes.fromhex('28002800')); e.run()
        R[nm]=(g(0x33a),g(0x33e)); pics.append(rfb(e).copy())
    m=bytes(e.wram()); O.append((i,n,s,mw,mh,R['L'],R['R'],mw-256-R['R'][0])); np.savez_compressed(f'{H}/runs/lim_{i:02x}.npz',l=pics[0],r=pics[1],m=np.frombuffer(m[:0x400],np.uint8))
json.dump(O,open(f'{H}/runs/lim_{k}.json','w'))
