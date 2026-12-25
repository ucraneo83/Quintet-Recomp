# the ORIGINAL game in the emulator: which button talks, which one turns the page? from the first playable spot
from start import *
import sys
e=Retro(CORE,ROM,H+'/runs/s9x_ab'); st=H+'/runs/play.st'
def snap(e): return rfb(e).copy()
rows=[]
e.load_state(st); e.held=set()
for _ in range(30): e.run()
base=snap(e); m=e.wram(); print('map',m[0x314],m[0x316],m[0x1c6a],'pos',m[0x378]|m[0x379]<<8,m[0x37a]|m[0x37b]<<8,'buttons',list(BUTTONS))
rows.append([base])
for b in ('a','b','x','y','l','r'):
    e.load_state(st); r=[]
    for f in range(150):
        e.held={BUTTONS[b]} if 30<=f<36 else set(); e.run()
        if f in (34,42,60,149): r.append(snap(e))
    print(b,'changed at +12/+30/+119:',[int((x!=base).any(2).sum()) for x in r[1:]]); rows.append(r)
sheet(rows,W+'abtalk.png')
