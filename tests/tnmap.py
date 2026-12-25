# Terranigma: re-run the port's "is this the world map?" test on all dumps and look at the maps where it fails
import json,glob,os,sys,numpy as np,collections
H=os.path.expanduser('~/quintet/runs/')
def info(f):
    m=np.fromfile(f.replace('.regs.json','.wram.bin'),np.uint8); v=np.fromfile(f.replace('.regs.json','.vram.bin'),np.uint16); r=json.load(open(f)); w=lambda a:int(m[a])|int(m[a+1])<<8
    o=dict(mode=r['bgmode']&7,bgsc=r['bgsc'],hs=r['hscroll'],vs=r['vscroll'],tm=r['tm'],ts=r['ts'])
    for L,D in ((1,0x800),(0,0x880),(0,0x900)):
        W=w(D+0x26)>>4; 
        if not W or W>512: continue
        for bg in (0,1,2):
            wx,wy=w(D+0x1e),w(D+0x22); dx=((r['hscroll'][bg]-wx)&1023); dy=((r['vscroll'][bg]-wy)&1023); dx-=1024*(dx>=512); dy-=1024*(dy>=512); cx,cy=wx+dx,wy+dy
            if cx<0 or cy<0: continue
            base=(r['bgsc'][bg]&0xfc)<<8; bad=0
            for ry in range(0,28,3):
                for c in range(0,32,3):
                    tx,ty=(cx>>3)+c,(cy>>3)+ry; idx=((ty>>1)*W+(tx>>1))&w(D+0x62); a=(w(D+0x32)+idx*2)&0x1ffff; mid=w(a)&0x1ff; t=(w(D+0x3a)+mid*8+(2 if tx&1 else 0)+(4 if ty&1 else 0))&0x1ffff
                    bad+= w(t)!=int(v[(base+(ty&31)*32+(tx&31))&0x7fff])
            o[(hex(D),bg)]=(bad,cx,cy,w(D+0x26),w(D+0x28))
    return o
if __name__=='__main__':
    c=collections.Counter(); bad=[]
    for f in sorted(glob.glob(H+'tnt*/dump/*c.regs.json')):
        o=info(f); 
        if o['mode']!=1: c['mode %d'%o['mode']]+=1; continue
        k=o.get(('0x800',1)); ok=k and k[0]<=5; room=k and k[3]<=k[4]; c[('ok' if ok else 'fails','room' if room else 'scrolls')]+=1
        if not ok: bad.append((os.path.basename(f)[:3],{str(q):v for q,v in o.items() if isinstance(q,tuple)},o['bgsc'],o['hs'][:3],o['tm']))
    print(dict(c)); json.dump(bad,open(H+'tnbad.json','w'),default=int); [print(x) for x in bad[:26]]
