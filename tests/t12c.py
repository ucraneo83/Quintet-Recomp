import os,glob,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from port import sheet
A=os.path.dirname(os.path.abspath(__file__))+'/../t10/win/'; B=os.path.expanduser('~/quintet/t10/')
for t in ('sb','rest','iog','menu'):
    r=[]
    for f in sorted(glob.glob(A+t+'/dump/*')):
        g=B+t+'/dump/'+os.path.basename(f)
        if f.endswith(('.bgrx','.wram.bin')):
            if not os.path.exists(g): r.append(('no',os.path.basename(f))); continue
            a,b=np.fromfile(f,np.uint8),np.fromfile(g,np.uint8); r.append((int((a!=b).sum()) if a.size==b.size else 'size',os.path.basename(f)))
    print(t,'files',len(r),'identical',sum(x==0 for x,_ in r),'others',[x for x in r if x[0]!=0][:8])
rows=[]
for R in (A,B):
    row=[]
    for n in ('ask','gone','tune','title','pick','again'):
        p=R+'rest/dump/'+n+'.fb.bgrx'
        if os.path.exists(p): a=np.fromfile(p,np.uint8); row.append(a.reshape(-1,256,4)[:,:,2::-1])
    rows.append(row)
    m=np.fromfile(R+'rest/dump/again.wram.bin',np.uint8); print('after loading: map',int(m[0x314]),int(m[0x316]))
sheet(rows,os.path.dirname(os.path.abspath(__file__))+'/t10.png')

for n,R in (('windows',A),('linux',B)):
    K=[]
    for l in open(R+'rest/log.txt',errors='replace'):
        f=l.split()
        if len(f)>4 and f[0]=='[pl]' and f[1]=='SE' and f[4]=='4C' and int(f[2],16): K.append(int(f[3])/1024000)
    print(n,'notes per second from the last answer on:',[sum(1 for x in K if s<=x<s+1) for s in range(138,150)])
    K=[(int(f[3]),int(f[2],16)) for f in (l.split() for l in open(R+'mus/log.txt',errors='replace') if l.startswith('[pl] SE')) if len(f)>4 and f[4]=='4C' and int(f[2],16)]
    b=[c/1024000 for c,v in K if 5.3<c/1024000<20]; beat=.1139; o=[abs((y-x)/beat-round((y-x)/beat)) for x,y in zip(b,b[1:])]; print(n,'title music: gaps off the beat',sum(q>.1 for q in o),'of',len(o))
