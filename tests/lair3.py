from lair import *
import lair as L
os.system('true'); done=None
for tgt in ((11,10),(11,9),(12,10),(10,10)):
    for key in ('b','a','x','y','l','r'):
        e.load_state(H+'/runs/lair1.st'); L.LOG.clear(); step(None,20)
        for p in ((12,8),(12,9),tgt): goto(*p,lim=60)
        step(None,10); step(key,5); base=rfb(e).copy(); step(None,150); m=e.wram()
        if (m[0x314],m[0x316])!=(0,8) or (rfb(e)!=base).any(2).mean()>.3: done=(tgt,key); break
    if done: break
print('released with',done)
if done:
    e.load_state(H+'/runs/lair1.st'); L.LOG.clear(); step(None,20)
    for p in ((12,8),(12,9),done[0]): goto(*p,lim=60)
    step(None,10); step(done[1],5); e.save_state(H+'/runs/lair2.st'); g=[]; mp=None; L.F=0; J=[]
    for f in range(1500):
        step('b' if f>500 and f%60<5 else None,1); m=e.wram(); k=(m[0x314],m[0x316]); im=rfb(e).copy()
        if k!=mp: print(f,'map',k); mp=k
        blk=int((im[16:].max(2)<8).reshape(-1,8,32,8).all((1,3)).sum()); J.append(blk)
        if f%15==0: g.append(im)
    print('black squares every 5 pictures',J[::5]); sheet([g[i:i+12] for i in range(0,96,12)],W+'lair3.png',.5); json.dump(L.LOG,open(H+'/runs/lair3.json','w'))
