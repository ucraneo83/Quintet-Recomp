# the update as the player does it: an older build is started with the controller, then the next build in the same folder
from dz3 import *
OLD8={'sb':'sb_rc8','iog':'iog_rc7','tn':'tn_rc6'}
if __name__=='__main__':
    D={}; J=[(g,v) for g in G for v in ('old','new')]
    for g,v in J:
        for k in (1,2): d=D[g,v,k]=mk(f'dz4_{v}{k}',g); shutil.copy((H+'/old/'+OLD8[g]) if k==1 else ((OLD if v=='old' else NEW)(g)),d+'/app/'+G[g][1])
    def a(j): d=D[j+(1,)]; run(d,j[0],None,f'wait:60;view:controller;wait:20;shot:{d}/first.png;quit',1)
    def b(j):
        d,e=D[j+(1,)],D[j+(2,)]; shutil.copy(d+'/app/config.ini',e+'/app/config.ini'); run(e,j[0],None,shot(e,'p'),2); run(e,j[0],None,shot(e,'q'),3)
    with T(6) as p: list(p.map(a,J)); list(p.map(b,J))
    for j in J: d,e=D[j+(1,)],D[j+(2,)]; print(j[0],'rc13' if j[1]=='old' else 'new ','| older build:',val(d+'/first.png',j[0]),'| after the update:',val(e+'/p.png',j[0]),'| next start:',val(e+'/q.png',j[0]),[l for l in dzs(e) if 'eadz' in l],flush=True)
