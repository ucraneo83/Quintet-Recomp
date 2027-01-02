"""Illusion of Gaia: the RUN button (Y held) against the double tap by hand: from standing, from walking, turning, letting go, a diagonal; the dash attack; at a wall; Y alone; with the game's own SETUP that
has "use item" on Y.   T=100 ./run.sh runbutton.py"""
import sys,glob,shutil,os
from play import *
p=Play('iog','runbutton'); os.makedirs(p.d+'/st',exist_ok=True); p.run('',30); w=lambda a:int(p.ram[a])|int(p.ram[a+1])<<8; pos=lambda:(w(0x9a2),w(0x9a4)); bad=0
runs=lambda:(p.sw(0x9b2),p.sw(0x9b4))
def start(f):
    for e in ('.json','.sav'): shutil.copy(f+e,p.d+'/st/x'+e)
def ok(what,good,got=''):
    global bad; bad+=not good; print('ok   ' if good else 'WRONG',what,got,flush=True)
D=H+'/play/run/g_full_port/st/'; start(D+'leg_cape')
def go(*seq):
    p.load('x'); p.run('',6); a=pos(); L=[]
    for b,k in seq:
        for _ in range(k): p.run(b,1); L.append(runs())
    return a,pos(),L
first=lambda L:next((i for i,r in enumerate(L) if r!=(0,0)),None)
a,b,L=go(('right',3),('',4),('right',30)); h=b[0]-a[0]; a,b,M=go(('y right',37)); ok('Y + right from standing runs as the double tap does',b[0]-a[0]>=h and M[-1][0]>0,'%d dots, by hand %d; runs from step %s, by hand %s'%(b[0]-a[0],h,first(M),first(L)))
a,b,L=go(('right',37)); ok('right alone walks',first(L) is None and b[0]-a[0]<h,'%d dots'%(b[0]-a[0]))
a,b,L=go(('right',14),('y right',26)); ok('Y pressed while walking',L[-1][0]>0,'runs from step %s after it'%((first(L) or 0)-14))
a,b,L=go(('y right',20),('right',20)); ok('Y let go: he runs on until the direction is let go',L[-1][0]>0)
a,b,L=go(('y right',25),('',12)); ok('direction let go: stands',L[-1]==(0,0))
a,b,L=go(('y',30)); ok('Y alone does nothing',a==b)
a,b,L=go(('y right',20),('y left',34)); ok('turning round: brakes as ever, then runs the other way',L[-1][0]<0,'from step %s after it'%next((i-20 for i,r in enumerate(L) if i>20 and r[0]<0),None))
a,b,L=go(('y right',18),('y right down',30)); ok('a diagonal on the way: runs again',any(r[0]>0 for r in L[28:]))
# the dash attack: the same memory as after the double tap by hand
import numpy as np
def after(run,att): p.load('x'); p.run('',6); [p.run(x,n) for x,n in run]; p.run(att,3); p.run('',10); return w(0x1028),runs(),p.pic()
for att in ('a','b'):
    A=after([('right',2),('',2),('right',18)],'right '+att); B=after([('y right',22)],'y right '+att); ok('attack with '+att+' while running: as by hand',A[0]==B[0] and A[1]==B[1] and float((np.abs(A[2].astype(int)-B[2]).max(2)>24).mean())<.01,'%x %x'%(A[0],B[0]))
p.load('x'); p.run('',6); p.run('y right',200); x=pos(); n=0
for _ in range(120): p.run('y right',1); n+=pos()!=x; x=pos()
ok('at a wall he stands still',n<20,'moved in %d of 120 steps'%n)
p.load('x'); p.run('',6); p.poke(0xdaa,b'\0\x80'); p.poke(0xdae,b'\0\x40'); p.run('y right',30); ok("SETUP has 'use item' on Y: no running by Y",runs()==(0,0)); p.png(p.d+'/end.png',scale=1)
print('faults:',bad); p.quit(); sys.exit(bad>0)
