# emulator: stuck for good? 100 s after "Rest well", pressing every button now and then
from q6 import *
h=held_at(seq(655)); e=R2(CORE,ROM,H+'/runs/s9x_q8') if os.makedirs(H+'/runs/s9x_q8',exist_ok=True) is None else 0
e.run(5); e.load_state(H+'/runs/play.st'); w=lambda a:m[a]|m[a+1]<<8; S=[]; first=None; P=list('')
btn=['start','b','a','select','x','y','l','r','up','down','left','right']
for f in range(7200):
    F[0]=f; e.held=h.get(f,set()) if f<1500 else ({BUTTONS[btn[(f//50)%12]]} if f%50<6 else set()); e.run(); m=e.wram()
    if f in(1000,1100,1300,2000,4000,7199): S.append(rfb(e).copy()); print(f,'map',m[0x314],m[0x316],'0326 %04x'%w(0x326),'pc-ish 031a %04x'%w(0x31a),'0454',m[0x454],'hero',w(0x378),w(0x37a),flush=True)
    if f==1100: e.save_state(H+'/runs/rest.st')
print('same picture from 1300 on',[int((S[2]!=x).any(2).sum()) for x in S[3:]]); sheet([S],W+'q8.png')
a=np.concatenate([x for f,x in buf if 1500*1<=f<7200]).reshape(-1,2).astype(float).mean(1); a=a[:len(a)//2*2]; r=32040
en=np.abs(a[:len(a)//320*320]).reshape(-1,320).mean(1); en-=en.mean(); ac=np.correlate(en,en,'full')[len(en)-1:]; ac/=ac[0]; k=np.argsort(-ac[100:4000])[:6]+100; print('sound repeats every (s, likeness):',[(round(float(x)*.01*32000/32000,2),round(float(ac[x]),2)) for x in k])
