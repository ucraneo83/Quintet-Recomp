import json,glob,os,numpy as np
H=os.path.expanduser('~/quintet/runs/')
for t in ('1a8c','1f2c','1a6c','2bdc','254c','207b','267b','41fb','06bc'):
    f=glob.glob(H+f'tnw_new_g*/dump/{t}.regs.json')
    if not f: continue
    f=f[0]; r=json.load(open(f)); m=np.fromfile(f.replace('.regs.json','.wram.bin'),np.uint8); v=np.fromfile(f.replace('.regs.json','.vram.bin'),np.uint16); w=lambda a:int(m[a])|int(m[a+1])<<8; k=1
    bg=[i for i in (0,1) if (r['bgsc'][i]&0xfc)<<8==w(0x838)]; 
    if not bg: print(t,'no layer at',hex(w(0x838)),r['bgsc']); continue
    bg=bg[0]; wx,wy=w(0x820),w(0x824); sg=lambda x:x-65536 if x>32767 else x; wx,wy=sg(wx),sg(wy); dx=(r['hscroll'][bg]-wx)&1023; dy=(r['vscroll'][bg]-wy)&1023; dx-=1024*(dx>=512); dy-=1024*(dy>=512); cx,cy=wx+dx,wy+dy; W=w(0x828)>>4; bad=0; first=[]
    for ry in range(28):
        for q in range(32):
            tx,ty=(cx>>3)+q,(cy>>3)+ry; a=(w(0x834)+(((ty>>1)*W+(tx>>1))&w(0x864))*2)&0x1fffe; e=w((w(0x83c)+(w(a)&0x1ff)*8+(2 if tx&1 else 0)+(4 if ty&1 else 0))&0x1fffe); g=int(v[(w(0x838)+(ty&31)*32+(tx&31))&0x7fff]); 
            if e!=g: bad+=1; first.append((q,ry,'%04x %04x'%(e,g)))
    print(t,'bg',bg,'cam',(wx,wy),'scroll',(r['hscroll'][bg],r['vscroll'][bg]),'pos',(cx,cy),'W',W*16,'H',w(0x82c),'bad',bad,'of 896',first[:3],'mask %x'%w(0x864),'tm %x ts %x cgw %x cga %x'%(r['tm'],r['ts'],r['cgwsel'],r['cgadsub']))
