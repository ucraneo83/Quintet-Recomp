# the ways into the settings menu: Select + L3, Esc, Insert; Select + R must still open the save states
from qt import *
S={g:seed(g) for g in G}; P={'LD_PRELOAD':f'{H}/tools/vpad.so:{H}/tools/vseq.so'}
C={'Select + L3':{'VSEQ':'4000:4,4040:7'},'L3 alone':{'VSEQ':'4000:7'},'Esc':{'VKEY':'4000:27'},'Insert':{'VKEY':'4000:%d'%0x40000049},'Select + R':{'VSEQ':'4000:4,4040:10'}}
def go(j):
    g,c=j; rc,d,o=run(g,'open%d'%list(C).index(c),LOAD%1500,files=S[g],env=dict(P,QM_SCRIPT='....',**C[c]),gl=0,timeout=45); m='game menu OPEN' in o; s='browser OPEN' in o; want=(c in('Select + L3','Esc','Insert'),c=='Select + R'); return g,c,'settings' if m else 'save states' if s else 'nothing','ok' if (m,s)==want else 'WRONG'
with T(5) as p:
    for r in p.map(go,[(g,c) for c in C for g in G]): print(*r,sep=' | ',flush=True)
