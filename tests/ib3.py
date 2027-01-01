# the finished Gaia port at 1280x800: the same defeats
from gw import *
G_.G['iog']=('gaia_pk','GaiaSNESRecomp','iog_us.sfc'); sc=int(sys.argv[1],16); a=int(sys.argv[2],16); pt=(int(sys.argv[3],16),int(sys.argv[4],16)); PL={p[0]:p for p in places('iog')}
ev,b=intro('iog'); ev=list(ev); b+=4; ev+=warp('iog',b+8,PL[sc])
if sc==0x55: ev.append((b+261,'press','up',138))
D0=b+700; f=0x40
ev+=[(D0,'poke',0x10026+a,'0000')]
if pt[0]: ev+=[(D0+2,'poke',a+8,'0000'),(D0+4,'poke',a+0x2c,'00000000'),(D0+6,'poke',a,'%02x%02x%02x'%(pt[0]&255,pt[0]>>8,pt[1]))]
T=[]; 
for t in range(305,1500,50): ev.append((D0+t,'press','a',4))
for t in range(20,1500,107): 
    q=t if t%50>8 else t+10; ev.append((D0+q,'dump',f'k{t:04d}')); T.append(f'k{t:04d}')
ev.sort(key=lambda x:x[0]); out=[]; last=-1
for x in ev:
    if x[0]<=last: x=(last+1,)+tuple(x[1:])
    out.append(x); last=x[0]+(x[3] if x[1]=='press' else 2 if x[1]=='poke' else 0)
rc,o,tm,d=run('iog',f'ib3_{sc:02x}','turbo on\n'+script(out)+'wait 5\nquit\n',timeout=300,files={'config.ini':CFG}); M=[]
for x in T:
    m=wr(d,x); q=('%02x'%m[0x644],'song %02x'%m[0x687]); 
    if not M or M[-1][1]!=q: M.append((x,q))
print(hex(sc),'exit',rc,round(tm),M,flush=True); np.save(H+f'/runs/ib3_{sc:02x}.npy',np.array([wide(d,x) for x in T]))
