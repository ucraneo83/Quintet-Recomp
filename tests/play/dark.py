"""Soul Blazer's dark caves (map 21) in the wide picture: beside the old 256 columns nothing may be lit on lines without the circle of light.
usage: run.sh dark.py OUT.png   (VARIANT=_22: the build before the fix, which fails)"""
import sys,shutil
from play import *
from sb import *
p=Play('sb','dark',files={'sb_menu.ini':'godmode=1\n'}); os.makedirs(p.d+'/st',exist_ok=True)
for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/full_port/st/leg_redhot1{x}',p.d+'/st/x'+x)
C2=[0x14,0x15,0x16,0x17,0x18]; D2=list(range(0x19,0x23))
p.run('',300); p.load('x'); p.run('',2); s=SB(p); s.explore([0x28,0x29,0x2b,0x2c],sweep=False,stop=lambda:s.mid==0x28); s.goregion(0x14); s.arm(); s.equip(53); s.goto(C2+D2,0x21,(3,4)); p.run('',60); bad=n=0; ims=[]
for k in range(24):
    i=p.pic(('left','down','right','up')[k%4],30)
    if s.mid!=0x21: break
    # a lit strip that reaches the right edge and begins at the same column on many lines is the fault; a circle begins at another column on every line
    m=i[50:].max(2)>40; q=np.array([x for x in (np.where(~r[:-3])[0][-1] if r[-12:].mean()>.5 and (~r[:-3]).any() else -1 for r in np.stack([np.convolve(r,np.ones(9),'same')>2 for r in m])) if x>=0]); same=np.bincount(q).max() if len(q) else 0; n+=1; bad+=int(same>12); ims.append(i) if len(ims)<12 else None
sheet(ims,sys.argv[1],4); print('pictures in the dark cave',n,'| with a lit strip at the side where no light is:',bad,'->','ok' if n and not bad else 'WRONG'); p.quit(); sys.exit(bool(bad) or not n)
