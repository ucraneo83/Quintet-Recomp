# which field of a monster falls with each hit? first room of the game, recorded fight
from lair import *
log=json.load(open(H+'/runs/lair1.json')); e.load_state(H+'/runs/play.st'); S=[];E=[]
for i,b in enumerate(log):
    e.poke(0x1b88,bytes.fromhex('28002800')); e.held={BUTTONS[x] for x in b.split('+') if x}; e.run()
    if i>900: S.append(np.frombuffer(e.wram(),np.uint8)[0x800:0x1c00].copy())
S=np.array(S).astype(int); W_=S[:,0::2]|S[:,1::2]<<8; d=np.diff(W_,axis=0)
for a in range(W_.shape[1]):
    c=d[:,a]; nz=np.nonzero(c)[0]
    if 2<=len(nz)<=14 and (c[nz]<0).sum()>=2 and (abs(c[nz])<40).all() and W_[:,a].max()<200: print('object %04x field +%02x'%(0x800+(a*2&~0x3f),a*2&0x3f),[(int(n)+901,int(W_[n,a]),int(W_[n+1,a])) for n in nz][:12])
print('---- all changes of the monster object before its deaths')
for a in range(0xa40-0x800,0xa80-0x800):
    c=d[:,a//2] if a%2==0 else None
    if c is None: continue
    nz=[int(n) for n in np.nonzero(c)[0] if 1900<n+901<2100]
    if 1<=len(nz)<=8: print('+%02x'%(a&0x3f),[(n+901,'%04x'%W_[n,a//2],'%04x'%W_[n+1,a//2]) for n in nz])
