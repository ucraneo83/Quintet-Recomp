# does every option do what it says, stay after a restart, and leave the game alone?
from qt import *
import time
def w(d,t='a'): return np.fromfile(f'{d}/dump/{t}.wram.bin',np.uint8)
def last(d): L=sorted(glob.glob(d+'/win/*.ppm')); return np.asarray(Image.open(L[-1])).astype(int) if L else None
def box(a):  # the lit part of the window
    m=a.sum(2)>24; r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; return (int(c[0]),int(r[0]),int(c[-1]-c[0]+1),int(r[-1]-r[0]+1)) if len(r) and len(c) else None
N=260
def job(j):
    g,name=j; f=SEED[g]; E=lambda s,**k:dict({'QM_OPEN':'90','QM_SCRIPT':s,'VGRAB':'25'},**k); L=LOAD%N
    if name=='same':
        a=run(g,'plain',L,files=f)[1]; b=run(g,'openclose',L,files=f,env=E('..DDUU..'))[1]; x=int((w(a)!=w(b)).sum()); return g,name,'bytes that differ',x,'ok' if x<4 else 'LOOK'
    if name=='volume': rc,d,o=run(g,name,L,files=f,env=E('DDLLL')); return g,name,conf(d,'Volume'),'ok' if conf(d,'Volume')==['85'] else 'WRONG'
    if name=='picture':
        rc,d,o=run(g,name,L,files=f,env=E('ADDRDRDRDRDR')); v={k:conf(d,k) for k in ('LinearFiltering','VSync','FrameBlend')}; i=ini(d,g); return g,name,v,i[:30],'ok' if v['LinearFiltering']==['1'] and v['VSync']==['1'] and v['FrameBlend']==['1'] and 'fps=1' in i else 'WRONG'
    if name=='size': rc,d,o=run(g,name,L,files=f,env=E('ADL')); a=last(d); return g,name,conf(d,'WindowScale'),a.shape[:2],'ok' if conf(d,'WindowScale')==['2'] else 'WRONG'
    if name=='crt':
        # without a filter every pixel of the game is a block of equal window pixels; a filter breaks that up
        eq=lambda a:round(float((a[:,1:]==a[:,:-1]).all(2).mean()),2); lit=lambda a:a[:, (a.shape[1]-a.shape[0])//2:(a.shape[1]+a.shape[0])//2]
        a=last(run(g,'crt0',L,files=f,env=E('..'))[1]); rc,d,o=run(g,name,L,files=f,env=E('ADDDDDDDR')); b=last(d); c=last(run(g,'crtoff',L,files=f,env=E('ADDDDDDDRR'))[1]); er=[l for l in o.splitlines() if 'hader' in l and ('rror' in l or 'ailed' in l)]
        Image.fromarray(b.astype(np.uint8)).save(A+f'an/qt_crt_{g}.png'); r=[eq(lit(x)) for x in (a,b,c)]; return g,name,conf(d,'Shader'),'equal neighbours: before, filter on, off again',r,'brightness',round(a.mean()),round(b.mean()),er[:2],'ok' if r[1]<r[0]-.15 and abs(r[2]-r[0])<.05 and not er and b.mean()>.6*a.mean() else 'WRONG'
    if name=='crt_sdl': rc,d,o=run(g,name,L,files=f,env=E('ADDDDDDDR.s'),gl=0); return g,name,conf(d,'Renderer'),conf(d,'Shader'),'ok' if conf(d,'Renderer')==['opengl'] else 'WRONG'
    if name=='shapes':
        r=[]
        for k,s in enumerate(('DA.','DAR','DARR','DARRR')): rc,d,o=run(g,f'shape{k}',L,files=f,env=E(s)); a=last(d); b=box(a); r.append((a.shape[1],a.shape[0],b,round(b[2]/b[3],2) if b else None)); Image.fromarray(a.astype(np.uint8)).save(A+f'an/qt_shape_{g}_{k}.png')
        return g,name,r
    if name=='stick': rc,d,o=run(g,name,L,files=f,env=E('DDDADDLL')); i=ini(d,g); return g,name,i[:50],'ok' if 'deadzone=30' in i else 'WRONG'
    if name=='pad':  # row A (7th), then press the controller's X button
        rc,d,o=run(g,name,LOAD%600,files=f,env=E('DDDADADDDDDDA'+'.'*60+'s',LD_PRELOAD=f'{H}/tools/vpad.so:{H}/tools/vseq.so',VSEQ=','.join(f'{t}:2' for t in range(2000,9000,400)))); c=conf(d,'Controls'); return g,name,c,'ok' if c and c[0].split(', ')[6]=='X' and c[0].split(', ')[9]=='B' else 'WRONG'
    if name=='reset': rc,d,o=run(g,name,L,files=f,env=E('DDDDDDAA')); a=run(g,'plain2',L,files=f)[1]; return g,name,'bytes that differ from playing on',int((w(a)!=w(d)).sum()),'ok' if (w(a)!=w(d)).sum()>2000 else 'WRONG'
    if name=='quit': rc,d,o=run(g,name,'wait 30\nloadstate 2\nwait 3000\nquit\n',files=f,env=E('UAA'),timeout=60); return g,name,'exit',rc,[l for l in o.splitlines() if 'exit:' in l][-1:],'ok' if rc==0 else 'WRONG'
    if name=='states': rc,d,o=run(g,name,L,files=f,env=E('DDDDDA'),timeout=25); return g,name,rc,'ok' if 'save-state browser OPEN' in o else 'WRONG'
if __name__=='__main__':
    SEED={g:seed(g) for g in G}; names=sys.argv[1].split(','); gs=(sys.argv[2] if len(sys.argv)>2 else 'sb,iog,tn').split(',')
    with T(4) as p:
        for r in p.map(job,[(g,n) for n in names for g in gs]): print(*r,sep=' | ',flush=True)
