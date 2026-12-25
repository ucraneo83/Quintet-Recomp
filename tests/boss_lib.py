from start import *
#        map       spawn (px)   
B={'Solid Arm':(3,6,120,176),'Statues':(5,10,250,190),'Ghost ship':(9,1,120,180),'Poseidon':(11,7,120,200),'Tin Doll':(14,4,250,250),'Demon Bird':(19,2,390,390),'Deathtoll':(21,2,120,190)}
STAT=[(0x1b88,'28002800'),(0x1b70,'40004000'),(0x1b74,'40004000'),(0x1b5e,'0800'),(0x1b8c,'7f007f00')]
def w16(m,a): return m[a]|m[a+1]<<8
def le(v): return '%02x%02x'%(v&255,v>>8&255)
def tick(e,held):
    for a,h in STAT: e.poke(a,bytes.fromhex(h))
    e.held={BUTTONS[b] for b in held}; e.run()
def enter(e,nm):
    n,s,x,y=B[nm]; e.load_state(H+'/runs/base.st')
    for f in range(30):
        if f==20: e.poke(0x37c,bytes.fromhex(le(x)+le(y)+'00'))
        if f==22: e.poke(0x318,[s,n])
        tick(e,set())
