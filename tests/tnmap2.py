import json,glob,os,numpy as np,collections
H=os.path.expanduser('~/quintet/runs/'); c=collections.Counter(); bA=[]; bB=[]; lim=[]; wide=[]; cams=collections.Counter()
for f in sorted(glob.glob(H+'tnt*/dump/*[abc].regs.json')):
    r=json.load(open(f)); t=os.path.basename(f)[:4]
    if r['bgmode']&7!=1: continue
    m=np.fromfile(f.replace('.regs.json','.wram.bin'),np.uint8); v=np.fromfile(f.replace('.regs.json','.vram.bin'),np.uint16); w=lambda a:int(m[a])|int(m[a+1])<<8; ww=m[:0x20000]
    res=[]
    for k in (0,1):
        W=w(0x826+2*k)>>4; bg=[i for i in (0,1) if (r['bgsc'][i]&0xfc)<<8==w(0x836+2*k)]
        if not W or not bg: res.append(None); continue
        bg=bg[0]; wx,wy=w(0x81e+2*k),w(0x822+2*k); dx=(r['hscroll'][bg]-wx)&1023; dy=(r['vscroll'][bg]-wy)&1023; dx-=1024*(dx>=512); dy-=1024*(dy>=512); cx,cy=wx+dx,wy+dy; bad=0
        for ry in range(0,28,3):
            for q in range(0,32,3):
                tx,ty=(cx>>3)+q,(cy>>3)+ry; idx=((ty>>1)*W+(tx>>1))&w(0x862+2*k); a=(w(0x832+2*k)+idx*2)&0x1ffff; mid=w(a)&0x1ff; e=(w(0x83a+2*k)+mid*8+(2 if tx&1 else 0)+(4 if ty&1 else 0))&0x1fffe
                bad+= w(e)!=int(v[(w(0x836+2*k)+(ty&31)*32+(tx&31))&0x7fff])
        res.append((bad,bg,cx,W*16,dx))
    A,B=res; c['A ok' if A and A[0]<=6 else 'A none' if not A else 'A fails']+=1; c['B ok' if B and B[0]<=6 else 'B none' if not B else 'B fails']+=1
    if A and A[0]>6: bA.append((t,A))
    if B and B[0]>6: bB.append((t,B))
    if A and A[0]<=6:
        lo,hi=w(0x874),w(0x878); ok=lo<=A[2] and A[2]+256<=hi; c['limits ok' if ok else 'limits broken']+=1
        if not ok: lim.append((t,A[2],lo,hi,A[3]))
        if ok and hi-lo>256 and t[3]=='c': wide.append(t[:3])
        if B and B[0]<=6: cams['same' if B[2]==A[2] else 'other']+=1
print(dict(c)); print('A fails',bA[:14]); print('B fails',len(bB),bB[:14]); print('limits broken',lim[:14]); print('maps wider than one screen',len(wide),wide[:40]); print('second layer camera',dict(cams)); json.dump(wide,open(H+'tnwide.json','w'))
