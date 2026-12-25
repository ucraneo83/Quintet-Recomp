# a long press at the end of a talk must not start it again; Gaia and Terranigma: does the button that talks also turn pages?
from qt import *
P=f'{H}/tools/vpad.so:{H}/tools/vseq.so'; pic=lambda d,t:np.fromfile(f'{d}/dump/{t}.fb.bgrx',np.uint8).reshape(-1,256,4)[:,:,2::-1]
def go(j):
    g,n,f,s,v,tags=j; rc,d,o=run(g,'ob'+n,s,files=f,gl=0,env={'LD_PRELOAD':P,'VSEQ':v}); return g,n,rc,[pic(d,t) for t in tags]
J=[]; sf={'saves/save3.sav':open(f'{H}/runs/qseed_shrine/save3.sav','rb').read(),'sb_menu.ini':'aspect=1\nswapab=%d\n'}
base=[2300+1300*k for k in range(8)]; close=2300+1300*8+300
for opt in (0,1):
    ff=dict(sf,**{'sb_menu.ini':sf['sb_menu.ini']%opt}); J.append(('sb','long%d'%opt,ff,'wait 20\nloadstate 3\nwait 690\ndump a\nwait 60\ndump b\nwait 60\ndump c\nquit\n',','.join(f'{t}:1' for t in base+[close+k*100 for k in range(20)]),'abc'))
tx={'saves/save1.sav':open(f'{H}/runs/qt_iog_lstay/app/saves/save1.sav','rb').read()}
for b in (0,1): J.append(('iog','pad%d'%b,tx,'wait 30\nloadstate 1\nwait 90\ndump a\nwait 240\ndump b\nquit\n',f'3500:{b},5000:{b}','ab'))
if __name__=='__main__':
    L=open(A+'win/run/tn.txt').read().split('\n'); k=[i for i,x in enumerate(L) if x.startswith('press')]
    rc,d,o=run('tn','obseed','\n'.join(L[:k[30]]+['turbo off','savestate 2','wait 5','dump a','quit'])+'\n',gl=0,timeout=100); tf={'saves/save2.sav':open(d+'/app/saves/save2.sav','rb').read()}
    for b in (0,1): J.append(('tn','pad%d'%b,tf,'wait 30\nloadstate 2\nwait 90\ndump a\nwait 240\ndump b\nquit\n',f'3500:{b},5000:{b}','ab'))
    with T(4) as p: R=list(p.map(go,J))
    o=Image.new('RGB',(4*516,2*230)); 
    for i,(g,n,rc,q) in enumerate(R): print(g,n,rc,'text changed' if len(q)==2 and (q[0][130:]!=q[1][130:]).any(2).sum()>300 else ''); [o.paste(Image.fromarray(np.ascontiguousarray(x)).resize((170 if len(q)==3 else 256,224 if len(q)==2 else 149)),(i%4*516+k*(172 if len(q)==3 else 258),i//4*230)) for k,x in enumerate(q)]
    o.save(A+'an/onebtn.png')
