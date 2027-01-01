"""CONTINUE (shared/keep_place.c) in the finished programs, without a window: is the place kept on leaving and in between, does the next start go on from it, does the
title leave it alone, is a place of another version refused, does a start without the start screen go on, does the option switch it off?
python3 continue.py OUT_DIR [sb iog tn]   (WSL; about a minute a game)"""
import sys,os,re,shutil,subprocess,time,glob; from concurrent.futures import ThreadPoolExecutor
import numpy as np; from PIL import Image
H=os.path.expanduser('~/quintet'); OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
G=dict(sb=('soulblazerecomp','SoulBlazerSNESRecomp','sb_us','sb_menu.ini','full_port/st/leg_castle1'),iog=('babel','GaiaSNESRecomp','iog_us','menu.ini','g_full_port/st/leg_ruins1'),tn=('tnrecomp','TerranigmaSNESRecomp','tn_eu','menu.ini','t_full_port/st/leg_evegreen'))
def game(g):
    src,ex,rom,ini,leg=G[g]; d=f'{OUT}/{g}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/saves'); os.makedirs(d+'/f'); b=f'{H}/{src}/build-rc'; R=[]
    for x in ('assets','mods'):
        if os.path.isdir(f'{b}/{x}'): shutil.copytree(f'{b}/{x}',f'{d}/{x}')
    shutil.copy(f'{b}/{ex}',d); rf=re.search(r'^rom_file\s*[=:]\s*"?([^"\n]+)',open(f'{H}/{src}/rom_identity.txt').read(),re.M|re.I).group(1).strip(); shutil.copy(f'{H}/roms/{rom}.sfc',d+'/'+rf); shutil.copy(f'{H}/play/run/{leg}.sav',d+'/saves/save0.sav'); open(f'{d}/config.ini','w').write('[General]\nSkipLauncher = 1\n[Graphics]\nOutputMethod = SDL\nRenderer = software\nVSync = 0\n')
    note=lambda:open(d+'/saves/continue.txt').read().split()+[os.stat(d+'/saves/continue.txt').st_mtime_ns] if os.path.exists(d+'/saves/continue.txt') else None
    def go(secs,start,menu=None,kill=False,**k):          # start: what is pressed on the start screen; menu: in the settings menu
        for f in glob.glob(d+'/f/*'): os.remove(f)
        e=dict(os.environ,HOME=d,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SNESRECOMP_DATA_DIR=d,START_SCRIPT='......'+start+'......',START_SHOTS=d+'/f',KEEP_EVERY='4000'); e.update(k)
        if menu: e.update(QM_OPEN='30',QM_SCRIPT=menu)
        p=subprocess.Popen(['nice','-n','10',d+'/'+ex],cwd=d,env=e,stdout=open(d+'/log','a'),stderr=subprocess.STDOUT); time.sleep(secs); alive=p.poll() is None; (p.kill if kill else p.terminate)(); p.wait(20); return alive
    def say(t,good,more=''): R.append((g,t,bool(good),more))
    LOAD='....DDDDDDD..A..DA'          # SETTINGS, SAVE STATES, LOAD of slot 1
    go(17,'sA'); say('nothing is kept of a look at the title',note() is None)
    a=go(19,'A',LOAD); n1=note(); say('runs, and the place is kept',a and n1,n1)
    if not n1: return R
    go(16,'sDA'); S=sorted(glob.glob(d+'/f/start_*.ppm')); say('the title leaves the place alone',note()==n1); [Image.open(f).save(f'{OUT}/{g}_start.png') for f in S[:1]]
    size=lambda n:np.fromfile(f'{d}/saves/continue_{n[2]}.sav',np.uint8); m1=size(n1)
    go(14,'A'); n2=note(); m2=size(n2); same=float((m1[:len(m2)]==m2[:len(m1)]).mean()); say('CONTINUE goes on from there and keeps the next one',n2!=n1 and same>.8,f'{same:.3f} of the machine alike')
    go(16,'A',kill=True); n3=note(); say('killed: the place of a few seconds ago is there',n3 and n3!=n2,n3)
    t=open(d+'/saves/continue.txt').read(); open(d+'/saves/continue.txt','w').write(t.replace(n3[5],'0.0.1')); go(3,'s'); S=sorted(glob.glob(d+'/f/start_*.ppm')); x=np.asarray(Image.open(S[0]).convert('L')) if S else None
    y=np.asarray(Image.open(f'{OUT}/{g}_start.png').convert('L')); say('another version: no line CONTINUE',x is not None and (x.shape!=y.shape or (x!=y).mean()>.01)); Image.fromarray(x).save(f'{OUT}/{g}_other.png'); open(d+'/saves/continue.txt','w').write(t)
    ui=open(d+'/ui.ini').read() if os.path.exists(d+'/ui.ini') else ''; open(d+'/ui.ini','w').write(re.sub(r'skip\w*=\d','',ui)+'\nskipstart=1\n'); go(14,''); n4=note(); say('without the start screen he goes on by himself',n4 and n4!=n3,n4); os.remove(d+'/ui.ini')
    go(7,'A','....DDDDDDD..A..DDA..'); say('OFF: the place is gone',note() is None and not glob.glob(d+'/saves/continue_*'),os.path.exists(f'{d}/{ini}') and 'continue=0' in open(f'{d}/{ini}').read())
    return R
if __name__=='__main__':
    bad=0
    with ThreadPoolExecutor(int(os.environ.get('JOBS','2'))) as ex:
        for R in ex.map(game,sys.argv[2:] or list(G)):
            for g,t,good,more in R: bad+=not good; print('ok  ' if good else 'BAD ',g,t,more if more is not None else '',flush=True)
    print('faults:',bad); sys.exit(bad>0)
