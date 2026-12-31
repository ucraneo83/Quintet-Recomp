"""The status line beside the buttons of a phone's screen, in every wide shape, sideways: nothing of it may lie under MENU, L, SELECT, START or R.
usage: T=200 run.sh touch_status.py OUT.png sb|iog|tn [options for the menu's file]       (QM_TOUCH: the program behaves as on a phone with its buttons shown)
The game's picture is put on a screen as the program does it, the buttons are drawn where PadLayout.java has them.
The letters must stay clear of the circles: LOOK at the picture."""
import sys,shutil
from play import *
from PIL import Image,ImageDraw
out,g=sys.argv[1:3]; opt=sys.argv[3].replace(',','\n')+'\n' if len(sys.argv)>3 else ''; os.environ['QM_TOUCH']='1'
ST=dict(sb=('full_port','leg_castle1'),iog=('g_full_port','leg_lance'),tn=('t_full_port','leg_ratree1'))[g]; W=[(2340,1080),(1920,1080),(2400,1080)]; NAME=('AUTO','4:3','16:9','16:10','21:9'); P=[]
def pad(w,h):
    u=h; side=max((w-h/.75)/2,0); k=min(max(side,.41*u)-.02*u,.42*u); c=max(side,k+.02*u); i=(c-k)/2; l=i+.075*u; s=l+.164*u; row=.211*u
    return [('MENU',i+.056*u,.066*u,.056*u),('L',l,row,.075*u),('R',w-l,row,.075*u),('SEL',s,row,.058*u),('START',w-s,row,.058*u)]
for w,h in W:
    for a in (0,)+tuple(x for x in SHAPES[g] if x!=1):
        os.environ.update(UI_SIZE=f'{w}x{h}',UI_SHOTS=H+'/shapesmenu',LD_PRELOAD=H+'/shapesmenu/s.so'); p=Play(g,'touch_'+g,files=shapefiles(g,a,opt)); os.environ.pop('LD_PRELOAD');          # (the library of shapes_menu.py: run that once before)
        os.makedirs(p.d+'/st',exist_ok=True)
        for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{ST[0]}/st/{ST[1]}{x}',p.d+'/st/x'+x)
        p.load('x'); p.run('',30); i=p.pic('',1); p.quit(); ph,pw=i.shape[:2]; dot=7/6 if g!='sb' or 'consoledots=1' in opt else 1.; sc=min(w/(pw*dot),h/ph); vw,vh=int(pw*dot*sc+.5),int(ph*sc+.5)
        S=Image.new('RGB',(w,h)); S.paste(Image.fromarray(np.ascontiguousarray(i)).resize((vw,vh),0),((w-vw)//2,0 if g=='sb' else (h-vh)//2)); D=ImageDraw.Draw(S)
        for n,x,y,r in pad(w,h): D.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255),width=4)
        print(g,f'{w}x{h}',NAME[a],'picture',pw,'begins at',(w-vw)//2,flush=True); P.append((f'{w}x{h} {NAME[a]}',S.crop((0,0,w,h//2)).resize((w//3,h//6))))
n=3; cw=max(i.width for _,i in P)+6; ch=max(i.height for _,i in P)+18; O=Image.new('RGB',(n*cw,(len(P)+n-1)//n*ch),(90,0,90)); D=ImageDraw.Draw(O)
for k,(t,i) in enumerate(P): D.text((k%n*cw,k//n*ch),t,fill='yellow'); O.paste(i,(k%n*cw,k//n*ch+12))
O.save(out)
