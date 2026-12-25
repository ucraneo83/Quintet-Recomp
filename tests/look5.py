import glob,os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from port import sheet,H
F=sorted(glob.glob(f'{H}/runs/tnt*/dump/*c.*.wide.bgrx'),key=os.path.basename); A=[];N=[]
for p in F:
    w=int(p.split('.')[-3]); a=np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]; l=(w-256)//2; s=np.concatenate([a[:,:l],a[:,l+256:]],1)
    if s.max()<30 or a[:,l:l+256].mean()<12: continue      # only pictures that show something at the sides
    A.append(a[::2,::2]); N.append(os.path.basename(p)[:3])
print(len(F),'with sides',len(A)); st=max(1,len(A)//198); A=A[::st]; N=N[::st]; print(len(A)); json=__import__('json'); json.dump(N,open(H+'/runs/look5.json','w'))
for k in range(3): B=A[k*66:(k+1)*66]; sheet([B[i:i+11] for i in range(0,len(B),11)],f'/tmp/quintet-work/an/lookt{k}.png')
print([N[k*66:(k+1)*66][::11] for k in range(3)])
