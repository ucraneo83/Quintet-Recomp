"""Soul Blazer: a save state made at a shrine, loaded again, then buttons. usage: run.sh reststate.py   (VARIANT=_x: another build)
 yes: recorded, "Do you wish to continue?" Yes: he must play on after loading. Builds 11 to 21 fell back to the title screen.
 no : "Rest well": after loading, a button must still lead to the title screen."""
import sys,shutil
from play import *
from sb import *
p=Play('sb','reststate',files={'sb_menu.ini':'godmode=0\n'}); os.makedirs(p.d+'/st',exist_ok=True)
for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/full_port/st/leg_redhot2{x}',p.d+'/st/x'+x)
wait=lambda:[hex(p.w(a+0x18)) for a in range(0x800,0x1c00,0x40) if p.ram[a+0x36]==0 and 0xf680<=p.w(a+0x18)<0xf800]
p.run('',300); p.load('x'); p.run('',2); s=SB(p); s.toshrine(); s.altar(); lev=p.b(0x1b8a); bad=0
for what in ('yes','no'):
    p.load('x'); s.toshrine(); s.altar(); p.tap('b',5,60)
    for k in range(14):
        if k==4 and what=='no': p.tap('down',5,20)          # the fifth page is "Do you wish to continue?"
        p.tap('b',5,70)
        if not s.boxed(): break
    p.run('',900 if what=='no' else 30); w=wait(); p.save('made'); p.run('',30); p.load('made'); p.run('',20)
    for b in ('left','right','start','a'): p.run(b,6); p.run('',150)
    p.run('',300); stays=p.b(0x1b8a)==lev and s.mid==0x78; ok=stays==(what=='yes'); bad+=not ok
    print(what,'| script stands at',w,'| after loading and some buttons:','still in the game' if stays else 'left for the title screen','map',hex(s.mid),'health',p.b(0x1b8a),'->','ok' if ok else 'WRONG',flush=True)
p.quit(); sys.exit(bad)
