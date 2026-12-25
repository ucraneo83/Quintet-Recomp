# ORIGINAL Soul Blazer in the emulator: what does the hero do when two directions are held?
from start import *
e=Retro(CORE,ROM,H+'/runs/s9x_dg'); st=H+'/runs/play.st'
import itertools
def pos(m): return tuple(int(m[a])|int(m[a+1])<<8 for a in OBJ)
# find the hero's pixel position: words that move by whole steps when walking
e.load_state(st); e.held=set(); [e.run() for _ in range(20)]; m0=np.frombuffer(bytes(e.wram()),np.uint8).copy()
def after(keys,n=24,pre=()):
    e.load_state(st); e.held=set(); [e.run() for _ in range(20)]
    for k,c in pre:
        e.held={BUTTONS[x] for x in k}; [e.run() for _ in range(c)]
    e.held={BUTTONS[x] for x in keys}; [e.run() for _ in range(n)]
    return np.frombuffer(bytes(e.wram()),np.uint8).copy()
w=lambda m:m[:0x2000:2].astype(int)+m[1:0x2000:2].astype(int)*256
R={k:w(after(k)) for k in [(),('right',),('left',),('down',),('up',)]}
X=[i*2 for i in range(0x1000) if 10<R[('right',)][i]-R[()][i]<60 and 10<R[()][i]-R[('left',)][i]<60 and R[('down',)][i]==R[()][i]]
Y=[i*2 for i in range(0x1000) if 10<R[('down',)][i]-R[()][i]<60 and 10<R[()][i]-R[('up',)][i]<60 and R[('right',)][i]==R[()][i]]
print('x words',[hex(a) for a in X][:8],'y words',[hex(a) for a in Y][:8])
if X and Y:
    a,b=X[0]//2,Y[0]//2; o=R[()]
    for ks in [('up','right'),('up','left'),('down','right'),('down','left')]:
        q=w(after(ks)); print('hold','+'.join(ks),'-> moved x',q[a]-o[a],'y',q[b]-o[b])
    for first,both in [(('right',),('up','right')),(('up',),('up','right')),(('left',),('down','left')),(('down',),('down','left'))]:
        p=w(after((),0,[(first,12)])); q=w(after(both,16,[(first,12)])); print('walking','+'.join(first),'then','+'.join(both),'-> next 16 pictures x',q[a]-p[a],'y',q[b]-p[b])
