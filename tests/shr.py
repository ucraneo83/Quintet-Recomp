# Soul Blazer, the save at the shrine, with a controller: one button for everything. Old build against new, option on and off
from qt import *
L=open(A+'t10/rest.txt').read().split('\n'); i=max(k for k,x in enumerate(L[:320]) if x=='press up 60'); D=f'{H}/runs/qseed_shrine'
def mkseed():
    rc,d,o=run('sb','shrseed','\n'.join(L[:i+1]+['wait 130','turbo off','savestate 3','wait 10','quit'])+'\n',cfg=open(A+'t10/sbcfg.ini').read(),gl=0,timeout=280,env={'SDL_RENDER_DRIVER':'software'}); os.makedirs(D,exist_ok=True); shutil.copy(d+'/app/saves/save3.sav',D); print('seed',rc)
N=9
def go(j):
    n,exe,opt,btn=j; f={'saves/save3.sav':open(D+'/save3.sav','rb').read(),'sb_menu.ini':'aspect=1\nswapab=%d\n'%opt}
    s='wait 20\nloadstate 3\nwait 60\ndump p0\n'+''.join(f'wait 78\ndump p{k}\n' for k in range(1,N+1))+'quit\n'
    if exe: os.environ['X']=''
    G['x'+n]=('soulblazerecomp','SoulBlazerSNESRecomp','sb_us')
    rc,d,o=run('x'+n,'shr',s,files=f,gl=0,env={'LD_PRELOAD':f'{H}/tools/vpad.so:{H}/tools/vseq.so','VSEQ':','.join(f'{t}:{btn}' for t in range(2300,2300+N*1300,1300))}) if not exe else old(n,exe,s,f,btn)
    P=[np.fromfile(f'{d}/dump/p{k}.fb.bgrx',np.uint8).reshape(-1,256,4)[:,:,2::-1] for k in range(N+1)]; return n,rc,P
def old(n,exe,s,f,btn):
    src=f'{H}/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'; rc,d,o=run('x'+n,'shr','wait 1\nquit\n',files=f,gl=0); os.remove(d+'/app/SoulBlazerSNESRecomp'); shutil.copy(exe,d+'/app/SoulBlazerSNESRecomp')
    return run('x'+n,'shr',s,keep=1,gl=0,env={'LD_PRELOAD':f'{H}/tools/vpad.so:{H}/tools/vseq.so','VSEQ':','.join(f'{t}:{btn}' for t in range(2300,2300+N*1300,1300))})
if __name__=='__main__':
    if not os.path.exists(D+'/save3.sav'): mkseed()
    J=[('oldoff',H+'/old/sb_rc14',0,1),('newoff',None,0,1),('newon',None,1,1),('newlow',None,1,0)]
    with T(4) as p: R=list(p.map(go,J))
    o=Image.new('RGB',((N+1)*200,4*178))
    for y,(n,rc,P) in enumerate(R):
        print(n,rc); [o.paste(Image.fromarray(np.ascontiguousarray(p)).resize((198,175)),(x*200,y*178)) for x,p in enumerate(P)]
    o.save(A+'an/shr.png')
