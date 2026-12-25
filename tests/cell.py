# does the original Gaia ever use $1E00/$1E01? emulator: new game + scenes, watch the cells and the stack depth
from tour2 import *
M=places('iog'); k=int(sys.argv[1]); M=M[k::12]; ev,b=intro('iog'); I={}
for x in ev:
    if x[1]=='press':
        for f in range(x[0],x[0]+x[3]): I.setdefault(f,set()).update(BUTTONS[q] for q in x[2].split('+'))
e=emu('iog'); vals=set(); low=0x1fff
def look():
    global low
    m=np.frombuffer(e.wram(),np.uint8); vals.add((int(m[0x1e00]),int(m[0x1e01]))); nz=np.nonzero(m[0x1e02:0x2000])[0]; low=min(low,0x1e02+int(nz[0])) if len(nz) else low; return m
for f in range(b): e.held=I.get(f,set()); e.run(); look() if f%3==0 else 0
s=e_save(e)
for p in M:
    e_load(e,s)
    for t in range(420):
        for x in warp('iog',8,p):
            if x[0]==t: e.poke(x[2],bytes.fromhex(x[3]))
        e.held={BUTTONS['right']} if 162<=t<202 else {BUTTONS['down'],BUTTONS['b']} if 205<=t<235 else {BUTTONS['left'],BUTTONS['b']} if 240<=t<268 else set(); e.run(); look() if t%3==0 else 0
print(k,len(M),'scenes, values seen at $1E00/01:',sorted(vals)[:6],'lowest used cell above it: %04x'%low,flush=True)
