"""A controller out of the box, and its buttons changed in the menu: does the game get what it should?
usage: run.sh padmap.py sb|iog|tn ...      (Linux, no window; needs tools/vpad.so and vseq.so from tests/, the test copies of mkplay.py and a state in play)
Nothing is set up beforehand: no config.ini, no launcher, exactly as the Android app starts.
 1 fresh  : every button is held for a second; the game must be handed all twelve, each as the right SNES button
 2 second : another controller is there first (the Deck's own, or a phone's fingerprint reader): the one in use plays player 1 too
 2 third  : two such devices come first (Android; SNESRECOMP_PAD_IN_USE=1 here)
 3 menu   : with the controller alone: Select + Start held for a second, CONTROLS, CONTROLLER, row A, press the left button, row L, press L2; out again; then all twelve, A and Y changed, L on L2
 4 again  : a new start keeps it"""
import os,sys,re,subprocess,shutil
H=os.path.expanduser('~/quintet'); ST={'sb':'full_port/st/leg_castle1','iog':'g_full_port/st/leg_ruins1','tn':'t_full_port/st/leg_foes1'}; EXE={'sb':'SoulBlazerSNESRecomp','iog':'GaiaSNESRecomp','tn':'TerranigmaSNESRecomp'}; ROM={'sb':'sb_us','iog':'iog_us','tn':'tn_eu'}
N={n:1<<i for i,n in enumerate('B Y Select Start Up Down Left Right A X L R'.split())}
PAD=[(11,'Up'),(12,'Down'),(13,'Left'),(14,'Right'),(0,'B'),(1,'A'),(2,'Y'),(3,'X'),(9,'L'),(10,'R')]          # Start and Select last: they open the game's own screens
PAD+=[(4,'Select'),(6,'Start')]
def go(g,tag,fresh,menu,want,PAD=PAD,env={}):
    r=f'{H}/play/run/padmap_{g}'; b=f'{H}/play/{g}'+os.environ.get('VARIANT','')+'/b'
    if fresh:
        shutil.rmtree(r,ignore_errors=True); os.makedirs(r+'/saves')
        for x in os.listdir(b):
            if x in('assets','mods','i18n'): os.symlink(b+'/'+x,r+'/'+x)
        shutil.copy(f'{b}/{EXE[g]}',r); shutil.copy(f'{H}/play/run/{ST[g]}.sav',r+'/saves/save1.sav')
    shutil.rmtree(r+'/dump',ignore_errors=True); os.makedirs(r+'/dump'); q=[]; t=3500
    if menu:
        q+=[(t+150*i,b_) for i in range(9) for b_ in (4,6)]; t+=2300
        for x in 'DDDDDADADDDDDDA': q.append((t,{'D':12,'A':0}[x])); t+=400
        q.append((t+200,2)); t+=900
        for x in 'DDDDDA': q.append((t,{'D':12,'A':0}[x])); t+=400
        q.append((t+200,15)); t+=900
        for x in range(4): q.append((t,1)); t+=400
        t+=900
    hold=t; q+=[(hold+k*1000+i*150,b_) for k,(b_,_) in enumerate(PAD) for i in range(6)]; frames=int((hold+12500)*60/1000)+60
    open(r+'/s.txt','w').write(f'turbo off\nwait 10\nloadstate 1\nwait {frames}\nquit\n')
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=r,SNESRECOMP_DUMP_DIR=r+'/dump',PLAY_WORDS=r+'/words.txt',LD_PRELOAD=f'{H}/tools/vpad.so:{H}/tools/vseq.so',VSEQ=','.join('%d:%d'%x for x in q),**env); [e.pop(x,None) for x in ('DISPLAY','WAYLAND_DISPLAY')]
    p=subprocess.run(['nice','-n','15',f'./{EXE[g]}','--no-launcher','--rom',f'{H}/roms/{ROM[g]}.sfc','--script','s.txt'],cwd=r,env=e,stdout=open(r+f'/log{tag}.txt','w'),stderr=subprocess.STDOUT,timeout=90)
    seq=[N[x] for x in want]; W=[int(x,16) for x in open(r+'/words.txt')]; got=[]
    for k,v in enumerate(W):
        if v and (not k or v!=W[k-1]): got.append(v)
    best=(sum(x==y or g=='sb' and (x,y)==(N['B'],N['A']) for x,y in zip(got[-12:],seq))          # Soul Blazer turns A into B while a text box is open (SoulBlazerExtraInputs)
         ,'%s'%[' + '.join(n for n,b_ in N.items() if v&b_) for v in got[-12:]])
    ok=best[0]==12; print(g,tag,'exit',p.returncode,'| found',best[0],'of 12 as wanted','' if best[0]==12 else best[1],'->','ok' if ok else 'WRONG',flush=True); return ok
bad=0
for g in sys.argv[1:]:
    D=[n for _,n in PAD]; C=[{'A':'Y','Y':'A'}.get(n,n) for n in D]
    P2=[(15 if n=='L' else b,n) for b,n in PAD]
    bad+=not go(g,'fresh',1,0,D); bad+=not go(g,'second',1,0,D,env={'VPAD_WEAK':'1'}); bad+=not go(g,'third',1,0,D,env={'VPAD_WEAK':'2','SNESRECOMP_PAD_IN_USE':'1'}); bad+=not go(g,'menu',0,1,C,P2); bad+=not go(g,'again',0,0,C,P2)
    try: print('  ',re.findall(r'\nControls = .*',open(f'{H}/play/run/padmap_{g}/config.ini').read())[-1:])
    except OSError as e: print('  no config.ini')
sys.exit(bad)
