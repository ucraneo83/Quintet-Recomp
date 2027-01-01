"""The pages EXPORT / IMPORT SAVES of the start screen, in the finished program, worked by a script (START_SCRIPT), with pictures and a look at the files.
usage (WSL): python3 tests/save_pages.py OUT_DIR [sb iog tn]          (needs build-rc and tests/play's kept states; no window)"""
import os,sys,subprocess,shutil,glob,zipfile
from PIL import Image,ImageDraw
H=os.path.expanduser('~/quintet'); R=H+'/play/run/'; out=os.path.realpath(sys.argv[1]); os.makedirs(out,exist_ok=True); bad=0
G=dict(sb=('soulblazerecomp/build-rc/SoulBlazerSNESRecomp','sb_us','full_port',('wood1','sea1','lab1')),iog=('babel/build-rc/babel-recomp','iog_us','g_full_port',('viper','dao','mu2')),tn=('tnrecomp/build-rc/TerranigmaSNESRecomp','tn_eu','t_full_port',('ratree1','liotto','train26')))
def srm(g):
    for f in sorted(glob.glob(R+dict(sb='ends_sb_2',iog='*iog*',tn='t_sram_tn')[g]+'/app/saves/save.srm*')):
        d=open(f,'rb').read()
        if len(d)==8192 and sum(b not in(0,255) for b in d)>30 and d[:4]!=b'\0\1\2\3': return d
def ok(what,good,got=''):
    global bad
    bad+=not good; print('ok  ' if good else 'BAD ',what,got,flush=True)
for g in sys.argv[2:] or G:
    ex,rom,src,st=G[g]; b=H+'/'+os.path.dirname(ex); d=f'{H}/savepages/{g}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/saves'); os.makedirs(d+'/home/Downloads'); os.makedirs(d+'/f'); shutil.copy(H+'/'+ex,d); P=[]
    for x in ('assets','mods','i18n'):
        if os.path.isdir(f'{b}/{x}'): shutil.copytree(f'{b}/{x}',f'{d}/{x}',symlinks=True)
    S=[open(f'{R}{src}/st/leg_{n}.sav','rb').read() for n in st]; bat=srm(g); pic=b'STHB'+(128).to_bytes(4,'little')+(112).to_bytes(4,'little')+bytes(128*112*4)
    def put(n,x,t=1766000000): open(f'{d}/saves/{n}','wb').write(x); os.utime(f'{d}/saves/{n}',(t,t))
    def go(name,script,size='1280x800',touch=False):
        e=dict(os.environ,HOME=d+'/home',SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',START_SCRIPT=script,START_SHOTS=d+'/f',START_SIZE=size,SNESRECOMP_DATA_DIR=d); e.pop('START_TOUCH',None)
        if touch: e['START_TOUCH']='1'
        for f in glob.glob(d+'/f/*'): os.remove(f)
        p=subprocess.run([d+'/'+os.path.basename(ex),'--launcher','--rom',f'{H}/roms/{rom}.sfc'],cwd=d,env=e,capture_output=True,timeout=60)
        L=sorted(glob.glob(d+'/f/window_*.ppm'))
        for k,f in enumerate(L): P.append((f'{name} {k+1}',Image.open(f).convert('RGB')))
        return len(L)
    zips=lambda:sorted(glob.glob(d+'/home/Downloads/*.zip')); names=lambda z:' '.join(zipfile.ZipFile(z).namelist())
    N=dict(sb='SoulBlazer',iog='IllusionOfGaia',tn='Terranigma')[g]; I='.....DD.A..DD.A....A......'; J='.....DD.A..A....A......'          # into the list of files and the first of them taken; J: no saves here, so the page opens on IMPORT
    rd=lambda n:open(f'{d}/saves/{n}','rb').read() if os.path.exists(f'{d}/saves/{n}') else None
    def only(name,files=None,data=None):          # the one file in the folder Downloads
        for f in glob.glob(d+'/home/Downloads/*'): os.remove(f)
        if files is not None:
            with zipfile.ZipFile(f'{d}/home/Downloads/{name}','w') as z: [z.writestr(a,b) for a,b in files]
        elif data is not None: open(f'{d}/home/Downloads/{name}','wb').write(data)
    def empty(): shutil.rmtree(d+'/saves'); os.makedirs(d+'/saves')
    n=go('no saves','.....DD.w.A..w.'); ok(f'{g}: pages without saves',n==2)
    put('save.srm',bat); put('save0.sav',S[0]); put('save0.sav.thumb',pic); put('save4.sav',S[1],1766100000)
    go('export all','.....DD.A..w.A.....w.'); z=zips(); ok(f'{g}: export everything',len(z)==1 and names(z[0])==f'{N}.srm {N}_slot1.state {N}_slot1.png {N}_slot5.state about.txt',names(z[0]) if z else 'no zip'); go('and again','.....DD.A...A.....'); ok(f'{g}: a second export in the same minute',len(zips())==2,str([os.path.basename(x) for x in zips()]))
    all_=d+'/all.zip'; shutil.copy(z[0],all_); only('x')
    go('export some','.....DD.A..D.A..w..D.D.A..w.D.A.....w.'); z=zips(); ok(f'{g}: export only state 5',len(z)==1 and names(z[0])==f'{N}_slot5.state about.txt',names(z[0]) if z else 'no zip')
    only('mine.zip',data=open(all_,'rb').read())          # and back: another battery and another state 1 are here, state 5 is the same
    other=bytearray(bat); other[0x1f0]^=1; put('save.srm',bytes(other)); put('save0.sav',S[2],1766200000)
    go('keep all',I+'w.A......w..A......w.'); ok(f'{g}: keep mine keeps',rd('save.srm')==bytes(other) and rd('save0.sav')==S[2] and not glob.glob(d+'/saves/*.before'))
    go('one to a free slot',I+'UU.A......U.w.A......w.'); ok(f'{g}: a state goes to a free slot, the old one stays',rd('save1.sav')==S[0] and rd('save0.sav')==S[2],str(sorted(os.listdir(d+'/saves'))))
    put('save.srm',bytes(other)); [os.remove(f) for f in glob.glob(d+'/saves/save1.*')+glob.glob(d+'/saves/*.before')]
    go('replace all',I+'U.w.A......w.'); ok(f'{g}: replace all',rd('save.srm')==bat and rd('save0.sav')==S[0] and rd('save.srm.before')==bytes(other) and rd('save0.sav.before')==S[2],str(sorted(os.listdir(d+'/saves'))))
    o=[k for k in G if k!=g][0]; only('wrong.srm',data=srm(o)); go('wrong game',I+'w.'); ok(f'{g}: a save of {o} is refused',rd('save.srm')==bat)
    empty(); only('Mein Spiel.srm',data=bat); go('own name: no',J+'w.D.A.....w.'); a=rd('save.srm') is None; go('own name: yes',J+'A.....w.'); ok(f'{g}: a battery of any name is asked for',a and rd('save.srm')==bat)
    empty(); put('save0.sav',S[2]); only('boss.sav',data=S[0]); go('state: game, slot',I+'w.U.A.....w.D.w.A.....w.'); ok(f'{g}: asked for the game, then for the slot',rd('save2.sav')==S[0] and rd('save0.sav')==S[2] and len(os.listdir(d+'/saves'))==1+1,str(os.listdir(d+'/saves')))
    empty(); n=go('state: no',J+'w.A.....w.'); ok(f'{g}: not of this game: nothing taken',not os.listdir(d+'/saves') and n==2)
    only(f'{N} end.state',data=S[0]); go('state: which slot',J+'A......w.'); ok(f'{g}: the first free slot is offered',rd('save0.sav')==S[0])
    empty(); only('two.zip',[(f'{N}_slot1.state',S[0]),('save0.sav',S[1]),(f'{N}.srm',bat)]); go('two for one place',J+'w.UU.w.A.....w.'); ok(f'{g}: two for one place: asked, the second chosen',rd('save0.sav')==S[1] and rd('save0.sav.before') is None and rd('save.srm')==bat,str(os.listdir(d+'/saves')))
    empty(); only('three.zip',[(f'{N}.srm',bat),(f'{N}_slot2.state',S[0]),('other/save.srm',srm(o)),('x.sav',b'nothing')]); go('some refused',J+'w.'); ok(f'{g}: the right ones are taken, the refused named',rd('save.srm')==bat and rd('save1.sav')==S[0] and len(os.listdir(d+'/saves'))==2)
    only('mine.zip',data=open(all_,'rb').read()); put('save.srm',bytes(other)); put('save0.sav',S[2])
    for i in range(1,12): put(f'save{i}.sav',S[1],1766000000+i*86400)
    go('sideways','..w..DD.A..w.D.A..w.B..DD.A..w.A......w.','2340x1080',True); go('upright','..w..DD.A..w.D.A..w.B..DD.A..w.A......w.','1080x2340',True)
    only('boss.sav',data=S[0]); go('sideways slot',I+'w.U.A.....w.','2340x1080',True); go('upright slot',I+'w.U.A.....w.','1080x2340',True)
    s=460; T=[(t,i.resize((int(i.width*s/max(i.size)),int(i.height*s/max(i.size))))) for t,i in P]; W=[x for x in T if x[1].width>x[1].height]; U=[x for x in T if x[1].width<=x[1].height]; rh=300; rows=(len(W)+3)//4; O=Image.new('RGB',(4*(s+6),rows*rh+(s+20 if U else 0)),(90,0,90)); D=ImageDraw.Draw(O)
    for k,(t,i) in enumerate(W): D.text((k%4*(s+6),k//4*rh),t,fill='yellow'); O.paste(i,(k%4*(s+6),k//4*rh+12))
    for k,(t,i) in enumerate(U): D.text((k*(i.width+6),rows*rh),t,fill='yellow'); O.paste(i,(k*(i.width+6),rows*rh+12))
    O.save(f'{out}/saves_{g}.png')
print('faults:',bad); sys.exit(bool(bad))
