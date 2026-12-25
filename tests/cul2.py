# Soul Blazer: sprite pieces of every object in the wide side space: expected (game's own tables) against those in OAM
from vic3 import *
from tour import setini
STEP=int(os.environ.get('STEP','320')); exe=os.path.expanduser(sys.argv[1]); tag=sys.argv[2]; acts=[int(x) for x in sys.argv[3].split(',')]
pp.EXE=exe; ROMB=open(pp.ROM,'rb').read()
C2=open(H+"/runs/base/app/config.ini").read().replace("WindowSize = Auto","WindowSize = 1280x800").replace("DisableFrameDelay = 0","DisableFrameDelay = 1")
A=[a for a in json.load(open(H+"/runs/spots.json")) if a[0] in acts and a[3]>256 and a[4]<=1792]
o=["turbo on","wait 16"]; T=[]
for a in A:
    for gx in range(200,a[3],STEP):
        for gy in range(200,a[4],STEP):
            t=f"{a[0]:x}_{a[1]:x}_{gx}_{gy}"; o+=["loadstate 1","wait 20","poke 1b88 28002800","poke 37c "+le(gx)+le(gy)+"00","wait 3","poke 318 %02x%02x"%(a[1],a[0]),"wait 220"]
            for k in range(6): o+=[f"dump {t}_{k}","wait 5"]
            T.append(t)
rc,out,t,d=pp.port("cul2"+tag,"\n".join(o+["quit"])+"\n",files={"saves/save1.sav":open(H+"/runs/norm_new.sav","rb").read(),"config.ini":C2,"sb_menu.ini":setini(0,3)},timeout=580)
W=lambda m,a:int(m[a])|int(m[a+1])<<8
S=lambda v:v-65536 if v>32767 else v
def rom(m,b,a): return int(m[a]) if a<0x2000 or b==0x7e else int(m[0x10000+a]) if b==0x7f else ROMB[((b&0x7f)*0x8000+(a&0x7fff))%len(ROMB)]
side=[0,0,0]; mid=[0,0,0]; per=collections.defaultdict(lambda:[0,0])
for t in T:
    for k in range(6):
        p=f"{d}/dump/{t}_{k}"
        if not os.path.exists(p+".wram.bin"): continue
        m=np.fromfile(p+".wram.bin",np.uint8); oam=np.fromfile(p+".oam.bin",np.uint8); cam,camy=S(W(m,0x33a)),S(W(m,0x33c)); X=[]
        for i in range(128):
            hi=int(oam[512+i//4])>>(2*(i%4))&3; x=int(oam[4*i])|(hi&1)<<8; X.append((x,int(oam[4*i+1])))
        q=W(m,0x6a8); n=0; vis=[]
        while q and n<80:
            n+=1; f,g=W(m,q+0x16),W(m,q+0x1a)
            if not f&0x2000 and not g&0x80 and not g&0x8000 and not f&0x800: vis.append(q)
            q=W(m,q+0x3c)
        for q in vis:
            b=int(m[q+0x24]); s=W(m,q+0x28); fl=W(m,q+0x1c); c=rom(m,b,s)|rom(m,b,s+1)<<8
            if c>40: continue
            bx,by=S(W(m,q))-W(m,q+8)-cam,S(W(m,q+2))-W(m,q+0xa)-camy
            for j in range(c):
                e=s+2+7*j; x=bx+rom(m,b,e+(2 if fl&0x4000 else 1)); y=by+rom(m,b,e+(4 if fl&0x8000 else 3))
                if not 0<=y<200: continue
                z=side if (x>=256 or x<=-16) and -50<x<306 else mid if 0<=x<240 else None
                if z is None: continue
                hit=any(abs(((ox-x+256)&511)-256)<=4 and abs(oy-y)<=4 for ox,oy in X); z[0]+=1; z[1]+=hit
                if z is side: per[t][0]+=1; per[t][1]+=hit
print(tag,'exit',rc,round(t if isinstance(t,float) else 0),'views',len(T),'pieces in the middle',mid[:2],'in the sides',side[:2]); print({k:v for k,v in list(per.items())[:30]})
