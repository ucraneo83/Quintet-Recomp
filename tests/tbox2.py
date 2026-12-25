# Terranigma: the first ten minutes (talking, the box, its pages) with and without a pack: sound events and progress
import sys,os,struct,numpy as np,collections
from tour2 import *
import g as G_
tag=sys.argv[1]; pack=tag!='np'; G_.G['tn']=(sys.argv[2] if len(sys.argv)>2 else 'tnrecomp/build-rc','TerranigmaSNESRecomp','tn_eu.sfc')
ev,b=intro('tn'); ev=list(ev); T0=int(os.environ.get('T0','10500'))
PK=[(f,'poke',0x4b6,'%02x00'%(1+(f//97)%24)) for f in range(b+31,T0,97)] if os.environ.get('POKE') else []
for f in range(b,T0):
    k=(f-b)%72
    if k==0: ev.append((f,'press','a',5))
    if k==13: ev.append((f,'press',('left','down','right','up')[(f//288)%4],46))
ev.append((T0+70,'poke',0x6d0,'ff'*16)); t=T0+90
K=[('select',5,150),('right',40,30),('a',5,110),('b',5,90),('left',70,30),('up',30,20),('a',5,110),('b',5,90),('down',60,120),('start',5,110),('b',5,90),('select',5,150)]
for i,(k,h,w) in enumerate(K): ev+=[(t,'press',k,h),(t+h+w,'dump',f'n{i:02d}')]; t+=h+w+3
ev=[x for x in ev if not any(abs(x[0]-q[0])<8 or (x[1]=='press' and x[0]<=q[0]<=x[0]+x[3]+2) for q in PK)]+PK
ev+=[(f,'dump','p%05d'%f) for f in range(b+60,T0,504)]; ev.sort(key=lambda x:x[0]); files={}
tt=np.arange(44100)/44100
if pack:
    for n in range(1,59): files[f'msu1/terranigma_msu1-{n}.pcm']=b'MSU1'+struct.pack('<I',0)+np.repeat((np.sin(2*np.pi*(300+15*n)*tt)*12000).astype('<i2'),2).tobytes()
rc,o,tm,d=run('tn','tbox2_'+tag+os.environ.get('POKE',''),'turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=560,files=files,env={'SNESRECOMP_DSP_LOG':'1'})
K=collections.Counter(); V=collections.Counter(); first=None
for l in o.splitlines():
    f=l.split()
    if len(f)>4 and f[0]=='[pl]' and f[1] in ('SE','SD') and f[4]=='4C':
        try: z=int(f[3])/1024000; v=int(f[2],16)
        except ValueError: continue
        if v: K[int(z//20)]+=1; V[v]+=1
W=lambda m,a:int(m[a])|int(m[a+1])<<8
P=[]
for p in sorted(glob.glob(d+'/dump/*.wram.bin')):
    m=np.fromfile(p,np.uint8); P.append((os.path.basename(p)[:-9],'%x'%W(m,0x47e),W(m,0x1000),W(m,0x1002)))
print(tag,'exit',rc,round(tm),'| notes started per 20 s:',[K[i] for i in range(max(K)+1)] if K else 'NONE')
print('  songs:',[l.replace('[msu1] ','') for l in o.splitlines() if '[msu1]' in l][:40])
json.dump(P,open(f'{H}/runs/tbox2_{tag}'+os.environ.get('POKE','')+'.json','w'))
for f in glob.glob(d+'/app/msu1/*.pcm'): os.remove(f)
