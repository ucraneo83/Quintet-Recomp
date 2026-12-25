from lair import *
import lair as L
e.load_state(H+'/runs/clr12.st'); step(None,30); goto(25,57,150); step(None,2); L.LOG.clear(); e.save_state(H+'/runs/resc0.st')
g=[];J=[];mp=(2,1); t0=None
for f in range(1500):
    step('up' if t0 is None and f<60 else 'b' if f>700 and f%50<5 else None,1); m=e.wram(); k=(m[0x314],m[0x316]); im=rfb(e)[:224].copy()
    if k!=mp: print(f,'map',k,'size',w(0x342),w(0x344),'cam',w(0x33a),w(0x33c)); mp=k; t0=t0 or f
    blk=int((im[24:].max(2)<8).reshape(-1,8,32,8).all((1,3)).sum()); J.append(blk); g.append(im)
print('black squares',[(i,j) for i,j in enumerate(J) if j and (i%4==0)][:120])
A=[i for i,j in enumerate(J) if 5<j<795]; print('partly black',A[:3],'...',A[-3:],len(A)); np.save(H+'/runs/resc_j.npy',np.array(J))
sel=A[::max(1,len(A)//28)][:28]; print(sel); sheet([[g[i] for i in sel[r:r+7]] for r in range(0,len(sel),7)],W+'res6.png')
json.dump(L.LOG,open(H+'/runs/resc0.json','w'))
