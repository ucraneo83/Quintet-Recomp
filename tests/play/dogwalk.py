# GreenWood's dog: "Please, come take a walk with me" - Yes, and the whole walk with one button. usage: dogwalk.py <variant> <button> [option]
import sys; ARG=sys.argv[1:]; sys.argv=['dogtalk.py',ARG[0],ARG[1],'wood2']+ARG[2:]
exec(open('dogtalk.py').read().split("if __name__=='__main__'")[0])
import shutil; Q=f'{H}/play/run/walk_start/'
if os.path.exists(Q+'walk.sav'):
    for x in ('.sav','.json'): shutil.copy(Q+'walk'+x,p.d+'/st/')
    p.load('walk')
else:
    BTN0,BTN='b' if OPT=='0' else BTN,BTN; p.load('leg_wood2'); s.explore([0x15,0x16],sweep=False,stop=lambda:s.mid==0x15); s.reachto(s.people()[0x658]); os.makedirs(Q,exist_ok=True); p.save('walk'); [shutil.copy(p.d+'/st/walk'+x,Q) for x in ('.sav','.json')]
s.settle(); t0=p.f
for _ in range(20):
    k=s.people()[0x658]
    if abs(k[0]-s.pos[0])+abs(k[1]-s.pos[1])!=1: s.reachto(k); continue
    s.face(k); p.tap('b',5,40)
    if s.boxed(): break
print('box',s.boxed(),s.pos,k); locks=set(); n=dead=0; shots=[]; res='ran out'; idle=0; lastk=None; pages=0
while p.f-t0<14000:
    locks.add('%04x'%p.w(0x326))
    if s.boxed():
        if p.w(0x326) and not os.path.exists(Q+'locked.sav'): p.save('locked'); shutil.copy(p.d+'/st/locked.sav',Q)      # for pkgdog.py
        idle=0; p.run('',70); v=p.vram[0x5900:0x5b80].copy(); im=p.pic(); x=(im.shape[1]-256)//2; shots.append(im[90:215,x:x+256]); lk=p.w(0x326); p.tap(BTN,5,40)
        if s.boxed() and int((v!=p.vram[0x5900:0x5b80]).sum())<4:
            dead+=1
            if dead>=6: res='STUCK, lock %04x at %s'%(lk,s.pos); break
        else: dead=0; pages+=1
    else:
        p.run('',12); idle+=1; k=s.people().get(0x658)
        if k and k!=lastk: idle=0; lastk=k
        if k and not p.w(0x326)&0xf00 and abs(k[0]-s.pos[0])+abs(k[1]-s.pos[1])>1: s._go4(k,near=True,lim=2)      # behind him
        if k and idle in(14,34,50) and abs(k[0]-s.pos[0])+abs(k[1]-s.pos[1])==1:
            s.face(k); p.tap('b',5,40); print('   he waits at',k,'pc',[hex(o['pc']) for o in s.objs() if o['t']==0x658],'talks' if s.boxed() else 'silent','lock %04x'%p.w(0x326),flush=True)
            spots=globals().setdefault('SP',[]); spots.append(k)
            if spots.count(k)>2: res='walk finished'; break
        if idle>60 and p.w(0x326)==0: res='walk finished'; break
print('RESULT',name,res,'| pages',pages,'| locks',sorted(locks),'| at',s.pos,flush=True); sheet(shots[-24:],A+f'walk_{name}.png',6,1); p.quit()
