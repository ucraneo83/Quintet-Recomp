# Soul Blazer, strict: every sprite piece the game's tables place fully inside the VISIBLE wide window must be in the sprite table
import glob,os,sys,collections,numpy as np
H=os.path.expanduser('~/quintet/'); ROMB=open(H+'roms/sb_us.sfc','rb').read(); tag=sys.argv[1]
W=lambda m,a:int(m[a])|int(m[a+1])<<8
S=lambda v:v-65536 if v>32767 else v
def rom(m,b,a): return int(m[a]) if a<0x2000 or b==0x7e else int(m[0x10000+a]) if b==0x7f else ROMB[((b&0x7f)*0x8000+(a&0x7fff))%len(ROMB)]
def margins(cam,mapw,span):
    al=max(cam,0); ar=max(mapw-(cam+256),0); d=span//2+8; l=min(d,al); r=span-l
    if r>ar: r=ar; l=min(span-r,al)
    return min(l,255),min(r,255)
tot=collections.Counter(); miss=[]; views=set()
for p in sorted(glob.glob(H+f'runs/cul2{tag}_*/dump/*.wram.bin')):
    m=np.fromfile(p,np.uint8); o=p.replace('.wram.bin','.oam.bin')
    if not os.path.exists(o): continue
    oam=np.fromfile(o,np.uint8); span=102; cam,camy,mapw=S(W(m,0x33a)),S(W(m,0x33c)),W(m,0x342)
    if mapw<=256: continue
    l,r=margins(cam,mapw,span); X=[]
    for i in range(128):
        x=int(oam[4*i])|((int(oam[512+i//4])>>(2*(i%4)))&1)<<8; X.append((x,int(oam[4*i+1])))
    q=W(m,0x6a8); n=0; t=os.path.basename(p)[:-9]; views.add(t[:-2])
    while q and n<80:
        n+=1; f,g=W(m,q+0x16),W(m,q+0x1a); nx=W(m,q+0x3c)
        if not f&0x2000 and not g&0x80 and not g&0x8000:
            b=int(m[q+0x24]); s=W(m,q+0x28); fl=W(m,q+0x1c); c=rom(m,b,s)|rom(m,b,s+1)<<8; blink=bool(f&0x800)
            if c<=40:
                bx,by=S(W(m,q))-W(m,q+8)-cam,S(W(m,q+2))-W(m,q+0xa)-camy
                for j in range(c):
                    e=s+2+7*j; x=bx+rom(m,b,e+(2 if fl&0x4000 else 1)); y=by+rom(m,b,e+(4 if fl&0x8000 else 3))
                    if not 8<=y<200: continue
                    where='middle' if 4<=x<236 else 'side' if (-l+6<=x<-20 or 260<=x<256+r-22) else 'old edge' if ((-20<=x<4 and l>=28) or (236<=x<260 and r>=28)) else None
                    if where is None: continue
                    hit=any(abs(((ox-x+256)&511)-256)<=6 and abs(oy-y)<=6 for ox,oy in X); k=(where,'blinking' if blink else 'steady'); tot[k,'want']+=1; tot[k,'drawn']+=hit
                    if not hit and not blink and where=='side': miss.append((t,'%x'%q,x,y,l,r,cam,'%04x %04x'%(f,g)))
        q=nx
print(tag,'views',len(views)); [print('  ',k,tot[k,'drawn'],'of',tot[k,'want']) for k in sorted({a for a,_ in tot})]; print('   steady pieces missing in the sides:',len(miss),miss[:14])
