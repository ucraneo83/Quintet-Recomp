from tour2 import *
ev0,b=intro('iog'); P={p[0]:p for p in places('iog')}; CF={'config.ini':open(H+'/runs/boot_iog/app/config.ini').read()}
def go(delay):   # save in scene 8; start a warp to 0x30; load the state `delay` frames later; is the game alive?
    ev=list(ev0)+[(b,'savestate','1')]+warp('iog',b+8,P[0x30]); t=b+17+delay; ev+=[(t,'loadstate','1')]; ev+=[(t+60,'dump','p'),(t+120,'dump','q')]+warp('iog',t+130,P[0x4c])+[(t+500,'dump','r')]
    rc,o,tt,d=run('iog',f'fz{delay}','turbo on\n'+script(ev)+'quit\n',files=CF,timeout=60)
    p,q,r=wr(d,'p'),wr(d,'q'),wr(d,'r'); return f'load {delay:3d} frames into the change: scene {cur("iog",p):x}, memory changing: {int((p!=q).sum())} bytes, later warp to 4c -> {cur("iog",r):x}  '+('OK' if cur('iog',r)==0x4c else '** FROZEN **')
if __name__=='__main__':
    from multiprocessing.pool import ThreadPool
    for x in ThreadPool(4).map(go,[3,20,40,60,70,75,80,85,90,95,100,105,110,115,120,125,130,140,160,200]): print(x)
