# full screen in the three games; Illusion of Gaia's options in the running game
from qt import *
def wr(d,t='a'): return np.fromfile(f'{d}/dump/{t}.wram.bin',np.uint8)
W=lambda m,a:int(m[a])|int(m[a+1])<<8
SEED={g:seed(g) for g in G}; TEXT=open(f'{H}/runs/qt_iog_lstay/app/saves/save1.sav','rb').read()
def pics(d): return [np.asarray(Image.open(f)).astype(int) for f in sorted(glob.glob(d+'/win/*.ppm'))]
E=lambda s,**k:dict({'QM_OPEN':'60','QM_SCRIPT':s,'VGRAB':'20'},**k); L=LOAD%200
def box(a): m=a.sum(2)>24; r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; return (int(c[0]),int(r[0]),int(c[-1]-c[0]+1),int(r[-1]-r[0]+1)) if len(r) and len(c) else None
def sv(a,n): Image.fromarray(a.astype(np.uint8)).save(A+f'an/q4_{n}.png')
def job(j):
    g,n=j; f=SEED[g]
    if n=='full':
        rc,d,o=run(g,'full',L,files=f,env=E('AR.s')); p=pics(d); a=p[-1]; sv(a,'full_'+g); c1=conf(d,'Fullscreen'); P=panels(d); P[0].save(A+f'an/q4_fullp_{g}.png')
        rc2,d,o=run(g,'full',L,env=E('A.sR.'),keep=1); q=pics(d); return g,n,'window then',p[0].shape[:2],'full screen',a.shape[:2],'picture',box(a),c1,'| after a restart',q[0].shape[:2],'back to a window',q[-1].shape[:2],conf(d,'Fullscreen')
    if n=='scaling':
        r=[]
        for k,s in (('sharp','..'),('smooth','DDDDADDDDR'),('original','DDDDADDDDRR')): d=run(g,'sc_'+k,L,files=f,env=E(s))[1]; a=pics(d)[-1]; sv(a,'sc_'+k); r.append(a)
        return g,n,'mean difference smooth/sharp, original/sharp',[round(float(np.abs(r[i]-r[0]).mean()),2) for i in (1,2)]
    if n=='second':
        r=[]
        for k in range(4): d=run(g,f'second{k}',L,files=f,env=E('DDDDADDDDDD'+'R'*k)); a=pics(d[1])[-1]; sv(a,f'second{k}'); r.append((d[0],a.shape[:2],box(a),conf(d[1],'CompanionLayout')))
        return g,n,r
    if n=='cheats':
        S='wait 30\nloadstate 2\nwait 80\npoke ace 0300\nwait 1\npoke ad6 0000\nwait 60\ndump a\nquit\n'; r=[]
        for s in ('..','DDDDA'+'D'*8+'RDRDR'): m=wr(run(g,'cheat%d'%len(s),S,files=f,env=E(s))[1]); r.append(dict(hp=W(m,0xace),maxhp=W(m,0xaca),dp=W(m,0xad6),strength=W(m,0xade),defence=W(m,0xadc)))
        return g,n,'off',r[0],'on',r[1]
    if n=='jewels':
        r=[]
        for s in ('..','DDDDA'+'D'*11+'AA'): m=wr(run(g,'jew%d'%len(s),L,files=f,env=E(s))[1]); r.append((list(map(int,m[0xab4:0xac4])),int(m[0xb56])))
        return g,n,'slots and stack without',r[0],'with',r[1]
    if n=='hold':
        r=[]
        for s in ('..','DDDDADDRRR'): rc,d,o=run(g,'hold%d'%len(s),'wait 30\nloadstate 2\nwait 60\npress a 400\ndump a\nquit\n',files={'saves/save1.sav':TEXT},env=E(s)); m=wr(d); r.append('text still open' if W(m,0x9ec)&0x2000 else 'text finished')
        return g,n,'A held for 400 pictures: off:',r[0],'| fast:',r[1]
    if n=='swap':
        r=[]
        for s in ('..','DDDDADR'): m=wr(run(g,'swap%d'%len(s),'wait 30\nloadstate 2\nwait 30\npoke ab4 060700\nwait 1\npoke ac4 ffff\nwait 60\npress x+r 4\nwait 20\ndump a\npress x+r 4\nwait 20\ndump b\nquit\n',files=f,env=E(s))[1]); d=f'{H}/runs/qt_iog_swap{len(s)}'; r.append([(W(wr(d,t),0xac4),W(wr(d,t),0xac6)) for t in 'ab'])
        return g,n,'equipped slot and item after X+R once and twice: off',r[0],'on',r[1]
    if n=='language': rc,d,o=run(g,'lang',L,files=f,env=E('DDDDADDDRs')); panels(d)[0].save(A+'an/q4_lang.png'); return g,n,rc,'see picture'
    if n=='msu': rc,d,o=run(g,'msu',L,files=f,env=E('DDDDADDDDDDDRs')); panels(d)[0].save(A+'an/q4_msu.png'); st=open(glob.glob(d+'/app/mods/**/state.toml',recursive=True)[0]).read(); return g,n,re.findall(r'id = "msu1"\nenabled = (\w+)',st)
    if n=='mode7':
        s='turbo on\nwait 5200\nquit\n'; r=[]
        for v in (0,1): d=run(g,f'mode7{v}',s,env={'VGRAB':'60'},cfg=CFG%('OpenGL','opengl')+f'[Graphics]\nEnhancedMode7 = {v}\n',timeout=300)[1]; r.append(d)
        x=[]; F=[sorted(glob.glob(d+'/win/*.ppm')) for d in r]
        for a,b in zip(*F): p,q=[np.asarray(Image.open(z)).astype(int) for z in (a,b)]; x.append((round(float(np.abs(p-q).mean()),1),os.path.basename(a)))
        x.sort(reverse=True); return g,n,[len(z) for z in F],x[:6]
if __name__=='__main__':
    J=[j.split(':') for j in sys.argv[1].split(',')]
    with T(4) as p:
        for r in p.map(job,J): print(*r,sep=' | ',flush=True)
