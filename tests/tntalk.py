# Terranigma: find a page of text in the opening, then turn it with each controller button
from onebtn import *
L=open(A+'win/run/tn.txt').read().split('\n'); k=[i for i,x in enumerate(L) if x.startswith('press')]
def seedat(m):
    rc,d,o=run('tn','ts%d'%m,'\n'.join(L[:k[m]]+['turbo off','wait 60','savestate 2','wait 5','dump a','quit'])+'\n',gl=0,timeout=110); return m,open(d+'/app/saves/save2.sav','rb').read(),pic(d,'a')
if __name__=='__main__':
    M=[int(x) for x in sys.argv[1].split(',')]
    with T(4) as p: S=list(p.map(seedat,M))
    J=[('tn','t%d_%d'%(m,b),{'saves/save2.sav':s},'wait 30\nloadstate 2\nwait 90\ndump a\nwait 260\ndump b\nquit\n',f'3500:{b}','ab') for m,s,_ in S for b in (0,1)]
    with T(4) as p: R=list(p.map(go,J))
    o=Image.new('RGB',(4*200,len(M)*178))
    for i,(g,n,rc,q) in enumerate(R):
        print(n,'changed pixels',int((q[0]!=q[1]).any(2).sum())); [o.paste(Image.fromarray(np.ascontiguousarray(x)).resize((198,175)),((i%2*2+z)*200,i//2*178)) for z,x in enumerate(q)]
    o.save(A+'an/tntalk.png')
