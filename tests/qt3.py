# do settings survive a restart, and do the games' own options work?
import qt2
from qt2 import *
SEED={g:seed(g) for g in G}; qt2.SEED=SEED
def j3(j):
    g,name=j; f=SEED[g]; E=lambda s,**k:dict({'QM_OPEN':'60','QM_SCRIPT':s},**k); L=LOAD%200
    if name=='restart':
        # picture: smoothing, vsync, blend, sprite limit, fps, filter; volume; shape 16:9; dead zone; photographs of each page
        s='A'+'DDRDRDRDRDRDR'+'sB'+'DARsB'+'DLLs'+'DADDLLsB'; rc,d,o=run(g,'restart',L,files=f,env=E(s)); a=[np.asarray(p) for p in panels(d)]; c1=open(d+'/app/config.ini').read()
        rc2,d,o=run(g,'restart',L,env=E('ADDDDDDD'+'sB'+'DAsB'+'Ds'+'DADDsB'),keep=1); b=[np.asarray(p) for p in panels(d)]
        [x.__setitem__((slice(44,58),slice(120,250)),0) for x in (a[0].copy(),)]; a[0]=a[0].copy(); b[0]=b[0].copy(); a[0][44:58,120:250]=b[0][44:58,120:250]=0; r=[int((x!=y).any(2).sum()) if x.shape==y.shape else -1 for x,y in zip(a,b)]; o=Image.new('RGB',(256*4,448)); [o.paste(Image.fromarray(x),(256*i,224*k)) for k,q in enumerate((a,b)) for i,x in enumerate(q[:4])]; o.save(A+f'an/qt_restart_{g}.png')
        return g,name,rc,rc2,'differing pixels per page',r,'ok' if len(a)==len(b)==4 and not any(r) else 'WRONG'
    if name=='game':
        if g=='sb': rc,d,o=run(g,'game',L,files=f,env=E('DDDDARDRs')); i=ini(d,g); return g,name,i[-70:],'ok' if 'textspeed=1' in i and 'swapab=0' in i else 'WRONG'
        if g=='tn':
            # the menu's choice stored in menu.ini must give the same game as the mod's own test switch
            Q='wait 400\ndump a\nquit\n'; M='speed50=%d\nspeed50base=0\n'; W={}
            for v,fl,en in (('m50',{'menu.ini':M%1},{}),('m60',{'menu.ini':M%0},{}),('e50',{},{'TERRA_SPEED':'50'}),('e60',{},{'TERRA_SPEED':'60'})): W[v]=w(run(g,v,Q,files=fl,env=en,gl=0)[1])
            df=lambda x,y:int((W[x]!=W[y]).sum()); rc,d,o=run(g,'speedmenu',L,files=f,env=E('DDDDAR')); r=(df('m50','e50'),df('m60','e60'),df('m50','m60')); return g,name,'bytes: menu 50 against 50, menu 60 against 60, 50 against 60',r,ini(d,g)[-50:],'ok' if r[0]<8 and r[1]<8 and r[2]>8 and 'speed50=1' in ini(d,g) else 'WRONG'
        S='wait 30\nloadstate 2\nwait 90\ndump a\npress down+y 40\ndump b\nwait 60\nquit\n'; r=[]
        for v,s in (('off','..'),('on','DDDDAR')): rc,d,o=run(g,'run'+v,S,files=f,env=E(s)); p,q=w(d,'a'),w(d,'b'); r.append([int(q[k])|int(q[k+1])<<8 for k in (0x9a2,0x9a4)]+[int(p[0x9a2])|int(p[0x9a3])<<8])
        st=open(glob.glob(d+'/app/mods/**/state.toml',recursive=True)[0]).read() if glob.glob(d+'/app/mods/**/state.toml',recursive=True) else ''
        return g,name,'x after 30 pictures without and with the run button',r,'stored' if 'run' in st else 'not stored',st[-200:].replace('\n',' ')
    if name=='oldini': rc,d,o=run(g,'oldini',L,files=dict(f,**{'sb_menu.ini':'aspect=3\nedges=2\nactors=0\nslide=1\nhud=0\nskipintro=1\nfps=1\ntextspeed=2\nswapab=0\ndeadzone=35\ndzbase=40\nfades=1\ncrtscan=55\ncrtblur=20\ncrtglow=5\ncrtmask=30\ncrtbright=120\n'}),env=E('DARLs')); i=ini(d,g); return g,name,i,'ok' if all(x in i for x in ('aspect=3','edges=2','actors=0','hud=0','fps=1','textspeed=2','swapab=0','deadzone=35','crtscan=55','crtbright=120')) else 'WRONG'
if __name__=='__main__':
    J=[(g,n) for n in sys.argv[1].split(',') for g in G if n!='oldini' or g=='sb']
    with T(4) as p:
        for r in p.map(j3,J): print(*r,sep=' | ',flush=True)
