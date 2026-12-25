import glob,os,numpy as np
A='/tmp/quintet-work/t10/win/'; L=os.path.expanduser('~/quintet/t10/')
for f in ('a.wram.bin','b.wram.bin'):
    a,b=np.fromfile(A+'sb/dump/'+f,np.uint8),np.fromfile(L+'sb/dump/'+f,np.uint8); d=np.nonzero(a!=b)[0]; print(f,[(hex(x),int(a[x]),int(b[x])) for x in d])
