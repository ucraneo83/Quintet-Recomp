# scenes where the text layer (BG3) reaches both sides of the 256-pixel picture over many rows
import json,glob,os,sys,numpy as np,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
H=os.path.expanduser('~/quintet/runs/')
def scan(pat):
    hit=[];n=0;mc=collections.Counter()
    for f in sorted(glob.glob(pat)):
        r=json.load(open(f)); n+=1; mode=r['bgmode']&7; mc[mode]+=1
        if mode not in(0,1) or not ((r['tm']|r['ts'])&4) or r['inidisp']&0x80: continue
        v=np.fromfile(f.replace('.regs.json','.vram.bin'),np.uint16); sc=r['bgsc'][2]; base=(sc&0xfc)<<8; ta=((r['bg_tile_adr']>>8)&15)<<12
        hs,vs=r['hscroll'][2],r['vscroll'][2]; occ=np.zeros((28,32),bool)
        for y in range(28):
            ty=((y*8+vs)>>3); row=(base+(ty&31)*32+(0x400*((sc>>1)&1)*(2 if sc&1 else 1) if ty&32 else 0))
            for x in range(32):
                tx=(x*8+hs)>>3; e=int(v[(row+(tx&31)+(0x400 if (tx&32 and sc&1) else 0))&0x7fff]); t=v[[(ta+(e&0x3ff)*8+k)&0x7fff for k in range(8)]]; occ[y,x]=t.any()
        s=int((occ[:,1:4].any(1)&occ[:,28:31].any(1)).sum())
        if s>=12: hit.append((os.path.basename(f)[:4],s,round(float(occ.mean()),2),f))
    return n,mc,hit
if __name__=='__main__':
    n,mc,hit=scan(sys.argv[1]); c=collections.defaultdict(list)
    for t,s,o,f in hit: c[t[:3]].append((t[3],s,o))
    print('dumps',n,'modes',dict(mc),'| text layer reaches both sides:',len(hit),'moments in',len(c),'maps'); print([(k,v) for k,v in c.items()][:60]); json.dump(hit,open(H+'tnbg.json','w'))
