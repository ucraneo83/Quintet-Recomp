"""CLEARER SOUND: is it only the loudspeaker's business? The same buttons with it off and on, plainly, with RUN-AHEAD and after loading a state: work memory and the
sound chip's memory must be the same to the byte, and the sound must differ.   python3 clear_sound.py [sb iog tn]   (WSL; qt.py's saves; about a minute)"""
import sys; from qt import *
LEG=dict(sb='full_port/st/leg_castle1',iog='g_full_port/st/leg_ruins1',tn='t_full_port/st/leg_evegreen'); SL=dict(sb=2,iog=1,tn=2)
P='turbo on\nwait 30\nloadstate 2\nwait 200\npress right 40\nwait 300\npress a 5\nwait 100\nloadstate 2\nwait 120\npress up 40\nwait 300\ndump a\nquit\n'
def one(a):
    g,ra,on=a; f={f'saves/save{SL[g]}.sav':open(f'{H}/play/run/{LEG[g]}.sav','rb').read(),('sb_menu.ini' if g=='sb' else 'menu.ini'):f'aspect=1\nclearsound={on}\n'}; w=f'/tmp/cs_{g}{ra}{on}.raw'
    rc,d,o=run(g,f'cs{ra}{on}',P,files=f,env={'SDL_AUDIODRIVER':'disk','SDL_DISKAUDIOFILE':w},gl=0,timeout=90,cfg=CFG%('SDL','software')+f'[Graphics]\nRunAhead = {ra}\n')
    D={os.path.basename(x):open(x,'rb').read() for x in glob.glob(d+'/dump/a.*')}; s=np.fromfile(w,'<i2') if os.path.exists(w) else np.zeros(1,'<i2'); os.path.exists(w) and os.remove(w); return a,rc,D,s
if __name__=='__main__':
    L=[(g,ra,on) for g in (sys.argv[1:] or G) for ra in (0,2) for on in (0,1)]; bad=0
    with T(4) as ex: R={a:(rc,D,s) for a,rc,D,s in ex.map(one,L)}
    for g,ra in sorted({a[:2] for a in L}):
        x,y=R[g,ra,0],R[g,ra,1]; same=[k for k in x[1] if x[1][k]==y[1].get(k)]; diff=[k for k in x[1] if x[1][k]!=y[1].get(k)]; n=min(len(x[2]),len(y[2])); d=float(np.abs(x[2][:n].astype(int)-y[2][:n]).mean()); good=x[1] and not diff and x[0]==y[0]==0 and d>1; bad+=not good
        print('ok  ' if good else 'BAD ',g,'run-ahead',ra,'| same',len(same),'dumps, different',diff[:5],'| sound differs by',round(d,1))
    print('faults:',bad); sys.exit(bad>0)
