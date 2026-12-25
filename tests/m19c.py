import glob,os,numpy as np
H=os.path.expanduser('~/quintet/runs/'); W=lambda m,x:int(m[x])|int(m[x+1])<<8; S=lambda v:v-65536 if v>32767 else v
M={}
for v in ('r7','r9'):
    m=np.fromfile(glob.glob(H+f'tnw_{v}_g*/dump/19cc.wram.bin')[0],np.uint8); o=np.fromfile(glob.glob(H+f'tnw_{v}_g*/dump/19cc.oam.bin')[0],np.uint8); M[v]=m
    print(v,'camera',W(m,0x81e),W(m,0x822),'room',W(m,0x874),W(m,0x878)); print('  list entries 11-18 (x,y,tile,attr,x bit 8):',[(int(m[0xa00+4*i]),int(m[0xa01+4*i]),'%02x'%m[0xa02+4*i],'%02x'%m[0xa03+4*i],int(m[0xc00+i//4])>>(2*(i%4))&1) for i in range(11,19)]); print('  drawn table 11-18:',[tuple(int(x) for x in o[4*i:4*i+4]) for i in range(11,19)])
m=M['r9']; cam=W(m,0x81e); cy=W(m,0x822)
for base,name,off in ((0x10812,'list 7F:0812 (x - camera)',cam),(0x10992,'list 7F:0992 (screen x)',0)):
    print(name,[(S(W(m,base+8*i))-off,S(W(m,base+2+8*i)),'%04x'%W(m,base+4+8*i)) for i in range(6)])
