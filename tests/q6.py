from start import *
import ctypes as Ct
buf=[]
class R2(Retro):
    def _audio(self,data,frames):
        if data and frames: buf.append((F[0],np.frombuffer(Ct.string_at(data,frames*4),np.int16).copy()))
        return frames
F=[0]
def seq(no_at):   # up, then b; from no_at on: down first, then b
    I=[(0,'up',60)]; t=200
    while t<no_at: I.append((t,'b',5)); t+=60
    I+=[(no_at,'down',5),(no_at+30,'b',5),(no_at+330,'b',5)]
    return I
if __name__=='__main__':
    no_at=int(sys.argv[1]); end=int(sys.argv[2]); h=held_at(seq(no_at)); e=R2(CORE,ROM,H+'/runs/s9x_q%d'%no_at) if os.makedirs(H+'/runs/s9x_q%d'%no_at,exist_ok=True) is None else 0
    e.run(5); e.load_state(H+'/runs/play.st'); g=[]; last=None; w=lambda a:m[a]|m[a+1]<<8
    for f in range(end):
        F[0]=f; e.held=h.get(f,set()); e.run(); m=e.wram(); k=(m[0x314],m[0x316],m[0x318],m[0x31a] if len(m)>0x31a else 0)
        if k[:2]!=last: print(f,'map',k); last=k[:2]
        if f%60==50 and f>=int(sys.argv[3]): g.append(rfb(e).copy())
    lv={}
    for f,a in buf: lv.setdefault(f//60,[]).append(np.abs(a.astype(int)).mean())
    print('sound level per second',[int(np.mean(v)) for k,v in sorted(lv.items())])
    sheet([g[i:i+7] for i in range(0,len(g),7)],W+f'q6_{no_at}.png')
