import glob,os,json,numpy as np
H=os.path.expanduser('~/quintet/runs/'); W=lambda m,a:int(m[a])|int(m[a+1])<<8; n=e=0; bad=[]
for p in sorted(glob.glob(H+'gs_*/dump/*c.*.wide.bgrx')):
    t=os.path.basename(p)[:4]; m=np.fromfile(p.rsplit('.',3)[0]+'.wram.bin',np.uint8); r=json.load(open(p.rsplit('.',3)[0]+'.regs.json')); w=int(p.split('.')[-3]); a=np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,:3].max(2); l=(w-256)//2
    cam,lo,hi,sz=W(m,0x68a),W(m,0x6d6),W(m,0x6da),W(m,0x692); hi=min(hi,sz) if hi else sz; n+=1
    if r['bgmode']&7!=1 or a[:,l:l+256].mean()<14: continue
    L=min(l,max(0,cam-lo)); R=min(l,max(0,hi-cam-256)); lit=lambda b:float((b>10).mean()) if b.size else 1
    dl=lit(a[60:200,l-L:l]) if L>7 else 1; dr=lit(a[60:200,l+256:l+256+R]) if R>7 else 1; ol=lit(a[60:200,l:l+16]); orr=lit(a[60:200,l+240:l+256]); e+=(L>7)+(R>7)
    if (dl<.05 and ol>.3) or (dr<.05 and orr>.3): bad.append((t,cam,lo,hi,sz,round(dl,2),round(dr,2)))
print('scenes',n,'sides that should show landscape',e,'dark although lit beside',bad)
