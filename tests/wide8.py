# every scrolling map at 1280x800: the native 256 columns inside the wide picture must equal the emulator
from boss_lib import *
import port as _p
_p.EXE=os.path.expanduser("~/quintet/old/sb_new8")
from tour import SP,script,setini
import re
def ppm(p):
    b=open(p,'rb').read(); m=re.match(rb'P6\s+(\d+)\s+(\d+)\s+255\s',b); return np.frombuffer(b[m.end():],np.uint8).reshape(int(m[2]),int(m[1]),3)
def main(k,K=3,tag='w2',T=256):
    CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read()
    M=[a for a in SP if a[3]>256][k::K]; L=['turbo on']; cur=0
    for j,a in enumerate(M):
        n,s,i,_,_,x,y=a[:7]; t=16+j*T
        ev=[(t+10,'poke',0x1b88,'28002800',1),(t+13,'poke',0x37c,le(x*16)+le(y*16)+'00',1),(t+16,'poke',0x318,'%02x%02x'%(s,n),1),(t+176,'press','right' if j%2 else 'left',50)]
        L+=[f'wait {t-cur}','loadstate 1',script(ev,t+2).rstrip()]; cur=t+176+51
    name=f'{tag}_{k}'
    rc,o,t_,d=port(name,'\n'.join(L)+f'\nwait {T}\nquit\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,3)},env={'SNESRECOMP_SCREENSHOT_DIR':'@/dump'},timeout=300)
    R=[r.split(',') for r in open(d+'/dump/presents.csv').read().split('\n')[1:] if r]; P=sorted(glob.glob(d+'/dump/*.ppm')); fr=[int(r[1]) for r in R]
    e=Retro(CORE,ROM,H+'/runs/s9x'); e.run(3); res=[]
    for j,a in enumerate(M):
        n,s,i,_,_,x,y=a[:7]; t=16+j*T; e.load_state(H+'/runs/base.st'); q=[z for z in range(len(fr)) if t+180<=fr[z]<=t+252]; want={}
        for z in q[-3:]:
            for g in range(-4,5): want.setdefault(fr[z]-t+g,[]).append(z)
        best={z:(101,0,0) for z in q[-3:]}; pic={z:ppm(P[z]) for z in best}; ref={}
        for f in range(256):
            if f==10: e.poke(0x1b88,bytes.fromhex('28002800'))
            if f==13: e.poke(0x37c,bytes.fromhex(le(x*16)+le(y*16)+'00'))
            if f==16: e.poke(0x318,[s,n])
            e.held={BUTTONS['right' if j%2 else 'left']} if 176<=f<226 else set(); e.run()
            for z in want.get(f,[]):
                b=rfb(e)&0xf8; A=pic[z]&0xf8
                for sh in range(0,103):
                    c=A[50:,sh:sh+256]; v=(np.abs(c[::3,::3].astype(int)-b[50:][::3,::3]).max(2)>8).mean()*100
                    if v<best[z][0]: best[z]=(v,sh,f); ref[z]=rfb(e).copy()
        z=min(best,key=lambda z:best[z][0]); res.append((i,round(best[z][0],1),best[z][1])); np.savez_compressed(f'{H}/runs/{tag}_{i:02x}.npz',a=pic[z],b=ref[z],sh=best[z][1])
    json.dump(res,open(f'{H}/runs/{name}.json','w')); print(name,'exit',rc,'%.0fs'%t_,flush=True)
if __name__=='__main__': main(int(sys.argv[1]),3,sys.argv[2] if len(sys.argv)>2 else 'w2')
