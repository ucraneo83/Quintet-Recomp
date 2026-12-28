# Soul Blazer, wide picture: names of the staff roll at the top edge must not be cut into corners like a status line,
# and in play the status line must stay in the corners. usage: credits.py prep | check   (VARIANT picks the test copy)
# prep: plays from the state after the last boss (leg_deathtoll) into the staff roll and keeps states there
# check: the same moments with STATUS IN CORNERS on and off. Staff roll: equal. In play: the top differs.
import sys,os,shutil
RUN='credits'+os.environ.get('VARIANT',''); RD=os.path.expanduser('~/quintet/play/run/'); T=os.path.dirname(os.path.abspath(__file__)); os.chdir(T)
ST=RD+'credits_st/'; os.makedirs(ST,exist_ok=True)
from play import *
import sb as _m; from sb import *
def game(hud):
    d=RD+RUN+str(hud); os.makedirs(d+'/st',exist_ok=True)
    for f in os.listdir(ST): shutil.copy(ST+f,d+'/st/')
    return Play('sb',RUN+str(hud),files={'sb_menu.ini':f'hud={hud}\n'})
if sys.argv[1]=='prep':
    for x in('.sav','.json'): [shutil.copy(RD+f'full_port/st/{n}'+x,ST) for n in ('leg_deathtoll','leg_redhot1','leg_mount1')]
    p=game(1); s=SB(p); p.load('leg_deathtoll'); n=0; k=0; f0=p.f
    dark=lambda:int((p.pic()[...,:3].max(2)>60).sum())
    for i in range(900):
        if s.boxed(): p.tap('b',5,50)
        p.run('',100)
        lev=any((int(p.vram[a])&0x3ff,int(p.vram[a+1])&0x3ff,int(p.vram[a+2])&0x3ff)==(0x24c,0x245,0x256) for a in range(0x7f00))
        if s.mid==0x13 or p.f-f0>22000:
            d=dark()
            if not lev and not s.boxed() and 200<d<6000:
                p.save(f'roll{k:02d}'); [shutil.copy(p.path(f'roll{k:02d}')+x,ST) for x in('.sav','.json')]; k+=1; print('state',k,p.f-f0,hex(s.mid),d,flush=True)
        if k>=14: break
    p.quit()
else:
    import re
    R=sorted(f[:-4] for f in os.listdir(ST) if f.startswith('roll') and f.endswith('.sav')); P=['leg_redhot1','leg_mount1']
    out={}
    for hud in (1,0):
        p=game(hud)
        for r in R+P:
            p.load(r); o=[]
            for i in range(8 if r in R else 1): p.run('',12); o.append(p.pic()[...,:3].copy())
            out[hud,r]=o
        p.quit()
    bad=tot=text=0
    for r in R:
        for a,b in zip(out[1,r],out[0,r]):
            tot+=1; bad+=bool((a!=b).any()); text+=bool((b[:46].max(2)>60).any())
    q=[int((out[1,r][0]!=out[0,r][0]).any(2).sum()) for r in P]
    print(f'{RUN}: staff roll {tot} pictures, {text} with text at the top, {bad} cut up; status line in play: {q} points moved to the corners')
    print('PASS' if not bad and text and min(q)>200 else 'FAIL')
