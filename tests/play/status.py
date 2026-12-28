# buttons as with a real pad: long press at the end of a talk, status window, item menu. usage: btnmenu.py <variant> <option>
import sys; V,OP=sys.argv[1],sys.argv[2]; sys.argv=['dogtalk.py',V,'b','wood2',OP]
exec(open('dogtalk.py').read().split("if __name__=='__main__'")[0])
import shutil; [shutil.copy(f'{H}/play/run/walk_start/walk'+x,p.d+'/st/') for x in ('.sav','.json')]
free=lambda: p.b(0x3e1)==1 and p.b(0x3b6)==1
def state(): a=s.px; return 'talk' if s.boxed() and p.w(0x3b6)&255==1 and p.b(0x3e1)==1 else 'play' if free() else 'window'
o={}
for close in ('a','b','y','x','start','select'):
    p.load('walk'); s.settle(); p.run('',30); p.tap('a',5,90)
    if close=='a': pic('status')
    for n in range(1,5):
        p.tap(close,5,150)
        if state()=='play': break
    o[close]=(state(),n)
print('RESULT',name,o,flush=True); p.quit()
