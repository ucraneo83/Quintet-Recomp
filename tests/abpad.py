# Soul Blazer with a controller: a page of text is open; which pad button turns it? pad 0 = lower (Deck A, SNES B), 1 = right (Deck B, SNES A)
from qt import *
def go(j):
    k,v,b=j; f={'saves/save3.sav':open(f'{H}/runs/qt_sb_txt{k}/app/saves/save3.sav','rb').read(),'sb_menu.ini':'aspect=0\nswapab=%d\n'%v}
    rc,d,o=run('sb',f'pd{k}{v}{b}','wait 30\nloadstate 3\nwait 120\ndump a\nwait 260\ndump b\nquit\n',files=f,gl=0,env={'LD_PRELOAD':f'{H}/tools/vpad.so:{H}/tools/vseq.so','VSEQ':f'4600:{b}'}); p,q=[np.fromfile(f'{d}/dump/{t}.fb.bgrx',np.uint8).reshape(-1,256,4)[:,:,2::-1] for t in 'ab']; return 'text option','on ' if v else 'off',{0:'lower button (A on the Deck)',1:'right button (B on the Deck)'}[b],'changed pixels in the text',int((p[130:]!=q[130:]).any(2).sum()),re.findall(r'first frame simulated|\+([\d.]+)s\] savestate load',o)[-1:]
if __name__=='__main__':
    with T(4) as p:
        for r in p.map(go,[(2420,v,b) for v in (1,0) for b in (0,1)]): print(*r,sep=' | ')
