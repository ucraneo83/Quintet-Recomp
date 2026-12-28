# buttons as with a real pad: long press at the end of a talk, status window, item menu. usage: btnmenu.py <variant> <option>
import sys; V,OP=sys.argv[1],sys.argv[2]; sys.argv=['dogtalk.py',V,'b','wood2',OP]
exec(open('dogtalk.py').read().split("if __name__=='__main__'")[0])
import shutil; [shutil.copy(f'{H}/play/run/walk_start/walk'+x,p.d+'/st/') for x in ('.sav','.json')]
free=lambda: p.b(0x3e1)==1 and p.b(0x3b6)==1
def state(): a=s.px; return 'talk' if s.boxed() and p.w(0x3b6)&255==1 and p.b(0x3e1)==1 else 'play' if free() else 'window'
o={}
for hold in 'ba':                               # last page of the dog's 'No' answer: keep the button down for two seconds
    p.load('walk'); s.settle(); k=s.people()[0x658]; s.reachto(k); s.face(s.people()[0x658]); p.tap('b',5,60); p.tap('down',4,20); p.tap('b',5,120); n=0
    while s.boxed() and n<6: p.run(hold,150); q=s.boxed(); st=state(); n+=1; p.run('',30)
    o['hold '+hold]=(n,'box' if q else 'closed',st)
for k,close in (('a','a'),('a','b'),('a','y'),('x','y'),('select','y')):
    p.load('walk'); s.settle(); p.run('',30); p.tap(k,5,90); a=state(); im=p.pic(); p.tap(close,5,120); o[k+' then '+close]=(a,state())
p.load('walk'); s.settle(); own=s.items(); w=p.b(0x1b5e); t=[i for i in own if i<=8 and i!=w]
o['equip']=(w,t[:1],s.equip(t[0]) if t else '-',p.b(0x1b5e)); print('RESULT',name,o,flush=True); p.quit()
