"""SHAPE since v1.5.0: AUTO (FIT), 4:3, 16:9. What the program puts on six kinds of screen: AUTO takes 4:3 or 16:9, whichever leaves less empty; upright always 4:3; 16:10 and 21:9 saved by an
earlier version count as 16:9; the picture is as large as the screen allows.   T=100 ./run.sh two_shapes.py OUT_DIR sb|iog|tn   (one game about 45 s)"""
import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shapes_menu.py'),encoding='utf-8').read(); game=sys.argv[2]; W0="W=H+'/shapesmenu'"; assert src.count(W0)==1
exec(src[:src.index("for g in sys.argv[2:]:")].replace(W0,"W=H+'/two_shapes_"+game+"'"))
SIZE.update(tv43='1024x768',s32='1440x960'); WIDE=16/9; OLD=4/3; bad=0; P=[]
for size,a,want in [(s,0,w) for s,w in (('deck',WIDE),('phone',WIDE),('pc',WIDE),('tv43',OLD),('s32',OLD),('upright',OLD))]+[(s,a,w) for s in ('deck','phone') for a,w in ((1,OLD),(2,WIDE),(3,WIDE),(4,WIDE))]:
    R,d=title(game,size,a,3)
    if not R: bad+=1; print('WRONG',game,size,a,'no picture'); continue
    i,sw,sh,x,y,w,h=R[-1]; X,Y=map(int,SIZE[size].split('x')); full=w>=X*.97 or h>=Y*.97; ok=abs(w/h-want)<.03 and full and 0<=x and x+w<=X; bad+=not ok
    print('ok   ' if ok else 'WRONG',game,size,SIZE[size],'SHAPE',('AUTO','4:3','16:9','old 16:10','old 21:9')[a],f'-> {w}x{h} = {w/h:.2f}:1 at {x},{y}',flush=True)
print('faults:',bad); sys.exit(bad>0)
