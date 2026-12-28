# the lock the game sets while it leads the hero ($0326 = $2F80: A dead, B alive), with both buttons. usage: doglock.py <variant> <button> [option]
import sys,shutil; ARG=sys.argv[1:]; sys.argv=['dogtalk.py',ARG[0],ARG[1],'wood3']+ARG[2:]
exec(open('dogtalk.py').read().split("if __name__=='__main__'")[0])
SRC=f'{H}/play/run/dog_old_b1/st/'
for x in ('.sav','.json'):
    if os.path.abspath(SRC)!=os.path.abspath(p.d+'/st'): shutil.copy(SRC+'in_24'+x,p.d+'/st/')
R={}
for lock in (0,1):
    p.load('in_24'); s.settle(); P=s.people(); k=0x906 if 0x906 in P else list(P)[0]; r=s.reachto(P[k]); s.face(s.people()[k])
    for _ in range(4):
        p.tap('b',5,40)
        if s.boxed(): break
    if lock: p.poke(0x326,[0x80,0x2f])
    t=p.f; n0=len(bad); g=0
    while s.boxed() and g<14:
        v=p.vram[0x5900:0x5b80].copy(); p.tap(BTN,5,60); g+=1
    R['lock' if lock else 'free']='closed after %d presses'%g if not s.boxed() else 'STUCK'
    pic('lock%d_%s'%(lock,BTN)); 
print('RESULT',name,R,flush=True); p.quit()
