from gm1 import *
d=H+'/runs/gm1'; a=ppm(f'{d}/dump/present_001400.ppm'); e=emu('iog'); h={}
for f,b,n in keys():
    for k in range(f,f+n): h.setdefault(k,set()).add(BUTTONS[b])
best=(1e9,0)
for f in range(1412):
    e.held=h.get(f,set()); e.run()
    if f>1392:
        r=rfb(e)[:224]; c=a[:,26:282]; dd=np.abs((c>>3).astype(int)-(r>>3)).max(2); n=int((dd[16:]>0).sum()); 
        if n<best[0]: best=(n,f,int(dd[16:].max())); keep=(c.copy(),r.copy(),dd)
print('colour difference in the native part: pixels',best[0],'of',208*256,'largest step (0-31)',best[2],'at emulator frame',best[1])
y,x=np.nonzero(keep[2]); print('where',x.min(),y.min(),x.max(),y.max()) if len(x) else 0
c,r,_=keep; print('sea port/emu',c[200,100],r[200,100],'land',c[30,85],r[30,85])
