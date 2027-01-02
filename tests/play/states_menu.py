"""The page SAVE STATES of the settings menu, worked as a player does, in the finished program: buttons and taps.   usage: run.sh states_menu.py sb|iog|tn ...
Saved with the buttons, the hero walks on; the menu again: another slot saved by tapping, the first one loaded by tapping. He must stand where he stood.
The pages are in run/states_menu_<game>/sheet.png, to be looked at: also SAVED and, after one more press, PRESS AGAIN TO CONFIRM alone in their line."""
import sys,glob
from play import *
from PIL import Image
SRC={'sb':'full_port/st/leg_magridd2','iog':'g_full_port/st/leg_garden3','tn':'t_full_port/st/leg_crysta'}; WALK={'sb':'right','iog':'right','tn':'left'}; bad=0
for g in sys.argv[1:] or ('sb','iog','tn'):
    d=f'{H}/play/run/states_menu_{g}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/st'); W,h=(1194,672) if g=='sb' else (854,480)          # the window at its first size
    def tap(x,y): w=h*8/7*7/6; return 'T%04d,%04d'%((W-w)/2+(x+.5)/256*w,(y+.5)/224*h)          # the menu: 256 x 224 dots in the middle, as high as the picture
    os.environ.update(QM_OPEN='340,440',SNESRECOMP_DUMP_DIR=d,QM_SCRIPT='DDDDDDDAs..A...sA..s|DDDDDDDAs'+tap(100,42)+'..s'+tap(40,62)+'...s'+tap(74,42)+'..s'+tap(40,82)+'....')
    p=Play(g,'states_menu_'+g,files=shapefiles(g,2),fresh=True); [shutil.copy(f'{H}/play/run/{SRC[g]}{x}',d+'/st/x'+x) for x in ('.sav','.json')]
    run=lambda b,n:p.run(b,n,shot=True)          # every picture drawn: Gaia's menu counts only those
    run('',300); p.load('x'); run('',38); a=p.pic(); run('',12); b=p.pic(); run(WALK[g],30); run('',20); c=p.pic(); run('',45); e=p.pic(); p.quit()
    F=sorted(glob.glob(d+'/menu_*.ppm')); st=sorted(os.path.basename(f) for f in glob.glob(d+'/app/saves/*.sav')); far=lambda x,y:float((np.abs(x.astype(int)-y).max(2)>24).mean())
    ok=len(F)==7 and len(st)==2 and far(b,c)>.02 and far(a,e)<far(b,c)/2; bad+=not ok
    sheet([np.asarray(Image.open(f).convert('RGB')) for f in F] or [np.zeros((224,256,3),np.uint8)],d+'/sheet.png',6); sheet([a,b,c,e],d+'/game.png',4)
    print(g,len(F),'pages |',st,'| the walk changes %.0f%% of the picture, after loading %.0f%% differ from the moment kept'%(100*far(b,c),100*far(a,e)),'->','ok' if ok else 'WRONG')
sys.exit(bad)
