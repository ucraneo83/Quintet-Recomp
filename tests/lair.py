from start import *
e=Retro(CORE,ROM,H+'/runs/s9x'); e.run(3); e.load_state(H+'/runs/play.st'); w=lambda a:(lambda m:m[a]|m[a+1]<<8)(e.wram())
F=0; g=[]; LOG=[]
def step(b=None,n=1,shot=0):
    global F
    for _ in range(n):
        bs=set(b.split('+')) if b else set()
        e.poke(0x1b88,bytes.fromhex('28002800')); e.held={BUTTONS[x] for x in bs}; e.run(); F+=1; LOG.append('+'.join(sorted(bs)))
        if shot and F%shot==0: g.append(rfb(e).copy())
def pos(): return w(0x378),w(0x37a)
def goto(x,y,lim=400,sw=False):
    t=0
    while pos()!=(x,y) and t<lim:
        px,py=pos(); b='left' if px>x else 'right' if px<x else 'up' if py>y else 'down'
        if sw and t%16<4: b+='+b'
        step(b,1); t+=1
    return pos()==(x,y)
if __name__=='__main__':
    step('left',90); step(None,40); print('map',w(0x314),w(0x316),pos()); 
    m=e.wram(); print('solid map?'); 
    for dst in ((4,4),(4,3),):
        print(dst,goto(*dst,lim=200),pos()); 
    g.append(rfb(e).copy()); step('up',20); step('a',5); step(None,60,20); step('a',5); step(None,60,20); step('b',5); step(None,60,30); step('b',5); step(None,60,30)
    sheet([g[i:i+6] for i in range(0,len(g),6)],W+'lair.png')
