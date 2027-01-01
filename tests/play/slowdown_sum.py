"""The late pictures of slowdown.py's recordings by place, without the moments around a change of scene (there every game works longer).   python3 slowdown_sum.py sb|iog|tn FILE ..."""
import sys,collections,numpy as np
W={'sb':(0x02b1be,0x02b1c1),'iog':(0x828051,0x82804d,0x82804e),'tn':(0x86800d,0x868009)}[sys.argv[1]]; A=collections.Counter(); B=collections.defaultdict(list); tot=late=scene=0
for f in sys.argv[2:]:
    d=np.fromfile(f,np.uint32); d=d[:len(d)//2*2].reshape(-1,2); pc=d[:,0]&0xffffff; mp=d[:,1]&0xffff; ini=d[:,1]>>16&0xff; see=(ini&0x80==0)&(ini&15==15); busy=~np.isin(pc,W)
    near=np.zeros(len(d),bool); ch=np.flatnonzero((np.diff(mp)!=0)|(np.diff(ini.astype(int))!=0))
    for c in ch: near[max(0,c-20):c+40]=True          # the place or the brightness changes: a scene begins or ends
    ok=see&~near; tot+=int(ok.sum()); x=busy&ok; late+=int(x.sum()); scene+=int((busy&see&near).sum())
    i=np.flatnonzero(x); A.update(mp[i].tolist())
    if len(i):
        for g in np.split(i,np.flatnonzero(np.diff(i)>12)+1): B[int(mp[g[0]])].append((len(g),int(g[-1]-g[0]+1)))
print(sys.argv[1],'in play:',tot,'pictures, late:',late,'(%.2f %%)'%(100*late/max(1,tot)),'| around scene changes:',scene)
for m,k in A.most_common(10): r=sorted(B[m],reverse=True)[:3]; print('  place %03x: %4d late; the worst stretches (late of pictures):'%(m,k),', '.join(f'{a} of {b}' for a,b in r))
