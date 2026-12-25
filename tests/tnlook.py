# overview of finished new pictures so far (moment c), full set of wide maps
import glob,os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from port import sheet,H
F=sorted(glob.glob(f'{H}/runs/tnw_new_g*/dump/*c.*.wide.bgrx'),key=os.path.basename); A=[];N=[]
for p in F:
    w=int(p.split('.')[-3]); a=np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]; l=(w-256)//2
    if a[:,l:l+256].mean()<10: continue
    A.append(a[::2,::2]); N.append(os.path.basename(p)[:3])
print(len(F),len(A)); 
for k in range(0,(len(A)+65)//66): B=A[k*66:(k+1)*66]; print(k,N[k*66:(k+1)*66][::11]); sheet([B[i:i+11] for i in range(0,len(B),11)],f'/tmp/quintet-work/an/tnl{k}.png')
