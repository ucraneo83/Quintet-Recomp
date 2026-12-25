from port import *
from retro import Retro,BUTTONS
W='/tmp/quintet-work/an/'
# recorded input list: (frame, button, hold)
def new_game_inputs():
    L=[(1250,'start',6)]
    f=1360
    while f<2040: L.append((f,'b',5)); f+=40
    f=2100
    for _ in range(4): L.append((f,'down',4)); f+=16
    for _ in range(12): L.append((f,'right',4)); f+=16
    L.append((f,'b',5)); f+=60
    while f<7000: L.append((f,'b',5)); f+=40
    return L
def held_at(L):
    h={}
    for f,b,n in L:
        for k in range(f,f+n): h.setdefault(k,set()).add(BUTTONS[b])
    return h
if __name__=='__main__':
    e=Retro(CORE,ROM,H+'/runs/s9x'); h=held_at(new_game_inputs()); g=[];last=None
    for f in range(7400):
        e.held=h.get(f,set()); e.run(); m=e.wram(); k=(m[0x314],m[0x316],m[0x1c6a])
        if k!=last: print(f,'map',k); last=k
        if f>=1900 and f%240==0: g.append(rfb(e).copy())
    m=e.wram(); print('name',bytes(m[0x1b92:0x1b9b]),'pos',m[0x378]|m[0x379]<<8,m[0x37a]|m[0x37b]<<8)
    e.save_state(H+'/runs/play.st'); sheet([g[i:i+6] for i in range(0,len(g),6)],W+'ng.png')
