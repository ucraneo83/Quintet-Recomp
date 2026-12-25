# does the emulator's sound follow the dragged note times or the clean ones?
from boss_lib import *
import ctypes as Ct
buf=[]
class R2(Retro):
    def _audio(self,data,frames):
        if data and frames: buf.append(Ct.string_at(data,frames*4))
        return frames
e=R2(CORE,ROM,H+'/runs/s9x'); e.run(60*16)
a=np.frombuffer(b''.join(buf),np.int16).reshape(-1,2).astype(float).mean(1); rate=len(a)/(60*16/60.0988); print('samples/s',round(rate))
d=np.abs(np.diff(a,2)); n=int(rate*.005); en=np.array([d[i:i+n].mean() for i in range(0,len(d)-n,n)]); on=np.maximum(0,en[2:]-np.maximum(en[1:-1],en[:-2])); T=np.arange(len(on))*.005+.01
def score(name,off):
    K=[c/1024000+off for c,v in json.load(open(f'{H}/runs/{name}.kon')) if 6.4<c/1024000<11]; return np.mean([on[(T>t-.012)&(T<t+.012)].max(initial=0) for t in K])
P=lambda name:max((score(name,o/200),o/200) for o in range(-120,121))
base=[c/1024000 for c,v in json.load(open(f'{H}/runs/mold.kon')) if c/1024000<6.35]
al=max((np.mean([on[(T>t+o/200-.012)&(T<t+o/200+.012)].max(initial=0) for t in base]),o/200) for o in range(-400,401)); print('start-up offset from the notes before the slow part',al)
for n in ('mold','mnew'): print(n,'match with the emulator sound at that offset %.1f'%score(n,al[1]),'| average level %.1f'%on[(T>6)&(T<11)].mean())
