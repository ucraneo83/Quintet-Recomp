# room 8A with a real blow: hero set beside the enemy, its health 1, attack. port and original, same script
from gw import *
G_.G['iog']=('gaia_pk','GaiaSNESRecomp','iog_us.sfc'); PL={p[0]:p for p in places('iog')}; W=lambda m,a:int(m[a])|int(m[a+1])<<8; a=0x1090; le4=lambda v:'%02x%02x'%(v&255,v>>8)
ev,b=intro('iog'); ev=list(ev); b+=4; ev+=warp('iog',b+8,PL[0x8a]); t=b+400
e=emu('iog'); I={}
def build(hero):
    E=list(ev); q=t
    for k in range(14):
        E+=[(q,'poke',0x10026+a,'0100'),(q+3,'poke',hero+0x14,le4(632+(-22 if k%2==0 else 22))+le4(768)),(q+6,'press','right' if k%2==0 else 'left',3),(q+12,'press','a',4)]; q+=34
    return E,q
E,end=build(0x1000); 
for x in ev:
    if x[1]=='press':
        for f in range(x[0],x[0]+x[3]): I.setdefault(f,set()).update(BUTTONS[z] for z in x[2].split('+'))
pk={x[0]:x for x in ev if x[1]=='poke'}
for f in range(t-1):
    if f in pk: e.poke(pk[f][2],bytes.fromhex(pk[f][3]))
    e.held=I.get(f,set()); e.run()
m=np.frombuffer(e.wram(),np.uint8); hero=W(m,0x9aa); print('hero actor %04x at'%hero,W(m,hero+0x14),W(m,hero+0x16)); E,end=build(hero); T=[(end+i*60,f'h{i:02d}') for i in range(10)]; E+=[(q,'dump',n) for q,n in T]; E.sort(key=lambda x:x[0])
rc,o,tm,d=run('iog','ib9','turbo on\n'+script(E)+'wait 5\nquit\n',timeout=110,files={'config.ini':CFG})
I={}; pk={}
for x in E:
    if x[1]=='press':
        for f in range(x[0],x[0]+x[3]): I.setdefault(f,set()).update(BUTTONS[z] for z in x[2].split('+'))
    if x[1]=='poke': pk[x[0]]=x
rows=[]; out=[]
for f in range(t-1,T[-1][0]+1):
    if f in pk: e.poke(pk[f][2],bytes.fromhex(pk[f][3]))
    e.held=I.get(f,set()); e.run()
    for q,n in T:
        if f==q: m=np.frombuffer(e.wram(),np.uint8); p=wr(d,n); out.append((n,'port %02x hp %d ptr %04x'%(p[0x644],W(p,0x10026+a),W(p,a)),'original %02x hp %d ptr %04x'%(m[0x644],W(m,0x10026+a),W(m,a)),'cells different',int((p[:0x2000]!=m[:0x2000]).sum()))); rows.append((wide(d,n)[::2,::2],rfb(e)[:224:2,::2].copy()))
print('exit',rc); [print(x) for x in out]; sheet([[r[0] for r in rows],[r[1] for r in rows]],OUT+'ib9.png')
