import glob,os,numpy as np
H=os.path.expanduser('~/quintet/runs/'); P=sorted(glob.glob(H+'goam_*/dump/*.wram.bin')); M=[np.fromfile(p,np.uint8) for p in P]
# the hidden entry of the table: same (x,y) pair every 4 bytes at its end
best=[]
for base in range(0x200,0x1c00,2):
    s=sum(1 for m in M[::20] if (m[base+1:base+512:4]==0xe0).sum()>40 or (m[base+1:base+512:4]==0xf0).sum()>40); best.append((s,base))
best=[(sum(int(((m[b:b+512:4]==0x80)&(m[b+1:b+512:4]==0xe0)).sum()) for m in M[::20]),b) for b in range(0x200,0x1c00,2)]; best.sort(key=lambda t:(-t[0],t[1])); print(len(M),'dumps; candidates',[(s,hex(b)) for s,b in best[:8]])
base=best[0][1]; ok=0
h=np.zeros(24,int)
for m in M:
    for i in range(128):
        y=int(m[base+4*i+1]); hi=int(m[base+512+i//4])>>(2*(i%4))&3; x=int(m[base+4*i])|(hi&1)<<8; x=x-512 if x>=400 else x
        if 40<=y<200 and -64<=x<320: h[(x+64)//16]+=1
print('Gaia at',hex(base),'sprites per 16 columns from -64:',h.tolist())
