"""HD MODE 7: is the sign in the corner (here the FPS counter) still there over the fine 3D ground, as large as without it? Illusion of Gaia's sea in the opening; Terranigma's map of the world, where
it stands in the black bar.   python3 m7sign.py   (WSL, OpenGL without a window; Terranigma needs the playthrough's saved point; about 40 s)"""
import sys; from qt import *
LEG=H+'/play/run/t_full_port/st/leg_evegreen.sav'
def one(a):
    g,hd=a; key={'iog':'EnhancedMode7','tn':'Mode7Enabled'}[g]; f={'menu.ini':'aspect=0\n'}; s='turbo on\nwait 5050\nturbo off\nwait 60\nquit\n'
    if g=='tn': f['saves/save2.sav']=open(LEG,'rb').read(); s='wait 20\nloadstate 2\nwait 100\nquit\n'
    d=run(g,f'sign{g}{hd}',s,files=f,env={'VGRAB':'20','SNESRECOMP_OSD_FPS':'1'},cfg=CFG%('OpenGL','opengl')+f'[Graphics]\n{key} = {hd}\n',timeout=75)[1]; return a,np.asarray(Image.open(sorted(glob.glob(d+'/win/*.ppm'))[-1]).convert('RGB')).astype(int)
if __name__=='__main__':
    G_=sys.argv[1:] or ['iog']+(['tn'] if os.path.exists(LEG) else []); bad=0
    with T(3) as p: R=dict(p.map(one,[(g,hd) for g in G_ for hd in (1,0)]))
    for g in G_:
        x,y=R[g,1],R[g,0]; other=(np.abs(x-y).max(2)>12).mean()*100; k=max(1,y.shape[0]//240); w=[int((z[:12*k,:70*k]>215).all(2).sum()) for z in (x,y)]; good=other>1 and w[1]>40 and .6<w[0]/w[1]<1.6; bad+=not good
        print('ok  ' if good else 'BAD ',g,'dots that HD MODE 7 changes: %.1f %%'%other,'| white dots of the sign, on and off:',w)
    print('faults:',bad); sys.exit(bad>0)
