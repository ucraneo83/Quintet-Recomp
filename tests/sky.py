from boss_lib import *
from tour import SP,le
a=[q for q in SP if q[2]==0x3e][0]; n,s,i,_,_,x,y=a[:7]
rc=None
e=Retro(CORE,ROM,H+"/runs/s9x"); e.run(3); e.load_state(H+"/runs/base.st")
for f in range(260):
    if f==13: e.poke(0x37c,bytes.fromhex(le(11*16)+le(y*16)+"00"))
    if f==16: e.poke(0x318,[s,n])
    e.run()
snap={}
g=lambda m,q:m[q]|m[q+1]<<8
for X in (100,120,140,160,176,200,240,300,400,560,700):
    for _ in range(6): e.poke(0x800,bytes.fromhex(le(X))); e.poke(0x1b88,bytes.fromhex('28002800')); e.run()
    snap[X]=bytes(e.wram())
A=snap[120];B=snap[176]
ch=[q for q in range(0x0,0x20000) if A[q]!=B[q]]
runs=[]
for q in ch:
    if runs and q-runs[-1][1]<=6: runs[-1][1]=q
    else: runs.append([q,q])
print([(hex(p),hex(q)) for p,q in runs if q-p>40])
for p,q in runs:
    if q-p>40:
        for X in (100,120,140,176,300,560):
            m=snap[X]; print(hex(p),X,'cam',g(m,0x33a),m[p-8:p+40].hex(' '))
m=snap[176]; print('map ids',[hex(q) for q in range(0x300,0x330) if m[q]==11],[hex(q) for q in range(0x300,0x330) if m[q]==1])
for X in (120,300,700):
    m=snap[X]; c=g(m,0x33a); a=0x7800+6; k=0; bad=0
    while m[a]==1: k+=1; v=m[a+1]<<8|m[a+2]; bad+=v!=((k*(2*c-192))&0xffff); a+=3
    print('cam',c,'lines',k,'wrong',bad,'then',m[a:a+12].hex(' '))
