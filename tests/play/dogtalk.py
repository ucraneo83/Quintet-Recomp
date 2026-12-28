# conversations as with a real pad: does the button given turn every page? usage: dogtalk.py <variant dir> <button> <leg>   (needs full_port's saved legs)
import sys,os; os.environ['VARIANT']=sys.argv[1] if sys.argv[1]!='-' else ''; BTN=sys.argv[2]; LEG=sys.argv[3]; OPT=sys.argv[4] if len(sys.argv)>4 else '1'
name='dog%s_%s%s'%(sys.argv[1].strip('-'),BTN,OPT); os.environ['RUN']=name; sys.argv=['sbplay.py','port','x']
src=open('sbplay.py').read().split('if __name__')[0].replace("fresh=first is None)","fresh=True,files={'sb_menu.ini':'aspect=1\\nswapab=%s\\n'})"%OPT); exec(src)
import shutil; os.makedirs(p.d+'/st',exist_ok=True)
for x in ('.sav','.json'): shutil.copy(f"{H}/play/run/full_port/st/leg_{LEG}{x}",p.d+'/st/')
SB.ok='a' if OPT=='1' else 'b'; bad=[]; seen=set(); fonts=[]
def text(s,yes=True,lim=80):
    n=q=dead=0; last=None
    while n<lim:
        if s.boxed():
            v=p.vram[0x5800+8*32:0x5800+28*32].copy(); p.tap(BTN,5,25); w=p.vram[0x5800+8*32:0x5800+28*32]; n+=1; q=0
            same=int((v!=w).sum())<4; dead=dead+1 if same else 0
            if dead==8:                              # eight presses, nothing moves
                k=(s.mid,s.pos); bad.append(k); print('   DEAD BUTTON',BTN,'map %#x'%s.mid,s.pos,'lock %04x'%p.w(0x326),flush=True); pic('dead_%02x_%d'%(s.mid,len(bad)))
                o='a' if BTN=='b' else 'b'; p.tap(o,5,25); print('      then',o,'->','goes on' if int((w.copy()!=p.vram[0x5800+8*32:0x5800+28*32]).sum())>=4 or not s.boxed() else 'dead too',flush=True); dead=0
        else:
            p.run('',10); q+=1
            if q>5: return n
    return n
SB.text=text
_set=SB.settle; ms=[None]
def settle(s,*a,**k):
    r=_set(s,*a,**k)
    if s.mid!=ms[0] and s.mid in (0x15,0x23,0x24):
        ms[0]=s.mid; p.save('in_%02x'%s.mid); print('   saved in_%02x'%s.mid,p.f,flush=True)
    return r
SB.settle=settle
if __name__=='__main__':
    p.load('leg_'+LEG); i=[f.__name__ for f in LEGS].index(LEG)+1
    try: LEGS[i]()
    except Exception as e: print('stopped:',repr(e)[:200],s.info())
    print('RESULT',name,LEGS[i].__name__,'dead pages:',len(bad),bad); p.quit()
