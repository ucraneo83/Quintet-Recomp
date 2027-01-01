"""The finished Steam Deck packages through their own installer, in a pretend home folder: unpack, install, start the installed program with a ROM beside it, install again over it.
python3 deck_package.py OUT_DIR ROM_DIR(sb_us.sfc iog_us.sfc tn_eu.sfc)   (WSL, no window; about 20 s)"""
import os,subprocess,sys,shutil,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=os.path.abspath(sys.argv[1]); shutil.rmtree(O,ignore_errors=True); bad=0
def ok(t,c,x=''):
    global bad; bad+=not c; print('ok  ' if c else 'BAD ',t,'' if c else x)
for n,rom in (('SoulBlazer','sb_us'),('IllusionOfGaia','iog_us'),('Terranigma','tn_eu')):
    H=f'{O}/{n}/home deck'; B=f'{O}/{n}/bin'; os.makedirs(H+'/Down loads'); os.makedirs(B); log=f'{O}/{n}/log'
    for f,t in (('kdialog','#!/bin/sh\necho "$3: $4" >> "$LOG"\n[ "$3" = --yesno ] && exit 1\nexit 0\n'),('steamos-add-to-steam','#!/bin/sh\nd="$HOME/.local/share/Steam/userdata/1/config"; mkdir -p "$d"; sed -n "s/^Exec=//p" "$1" >> "$d/shortcuts.vdf"\n'),('pgrep','#!/bin/sh\ncase "$*" in "-x steam") exit 0;; esac\nexit 1\n')):
        open(f'{B}/{f}','w').write(t); os.chmod(f'{B}/{f}',0o755)
    E=dict(os.environ,HOME=H,LOG=log,PATH=B+':'+os.environ['PATH'],STEAM_WAIT='1'); E.pop('GAMES_DIR',None)
    subprocess.run(['tar','xzf',f'{R}/release/{n}-SteamDeck.tar.gz','-C',H+'/Down loads'],check=True); u=f'{H}/Down loads/{n}-SteamDeck'; D=f'{H}/Games/{n}'
    shutil.copy(f'{sys.argv[2]}/{rom}.sfc',u+'/my rom.sfc'); desk=u+'/Install on Steam Deck.desktop'
    ok(f'{n}: the file to open may be run, the icon is a picture',os.access(desk,os.X_OK) and open(u+'/install/icon.png','rb').read(8)==b'\x89PNG\r\n\x1a\n')
    ex=[l[5:] for l in open(desk).read().split('\n') if l.startswith('Exec=')][0].replace('%%','%').removesuffix(' %k')
    go=lambda:subprocess.run(ex+' "$DESK"',shell=True,cwd='/',env=dict(E,DESK=desk),capture_output=True,text=True)
    r=go(); t=open(log).read(); exe=[l[4:] for l in open(u+'/install/game.conf').read().split('\n') if l.startswith('EXE=')][0]
    ok(f'{n}: installed, in Steam once',os.access(f'{D}/{exe}',os.X_OK) and 'v1.' in t and 'You find it in your Steam library' in t,t+r.stderr)
    miss=[os.path.relpath(f,u) for f in glob.glob(u+'/**/*',recursive=True) if os.path.isfile(f) and not f.endswith('.desktop') and not os.path.exists(f'{D}/{os.path.relpath(f,u)}')]; ok(f'{n}: every file is there',not miss,miss)
    shutil.rmtree(u); ok(f'{n}: the ROM beside the download is the one it knows, with the download thrown away',open(D+'/rom.cfg').read().strip()==D+'/my rom.sfc')
    subprocess.run(['tar','xzf',f'{R}/release/{n}-SteamDeck.tar.gz','-C',H+'/Down loads'],check=True)
    def start(tag):          # without --rom, which would write rom.cfg anew
        p=subprocess.run(['timeout','8',f'{D}/{exe}','--no-launcher'],cwd='/',env=dict(E,SDL_VIDEODRIVER='offscreen',SDL_AUDIODRIVER='dummy'),capture_output=True,text=True); ok(f'{n}: {tag}',p.returncode==124 or p.returncode==0,(p.returncode,p.stderr[-400:]))
    start('the installed program starts and stays up'); os.makedirs(D+'/saves',exist_ok=True); open(D+'/saves/mine.sav','w').write('mine'); before=sorted(os.listdir(D))
    open(log,'w'); go(); t=open(log).read(); v=open(H+'/.local/share/Steam/userdata/1/config/shortcuts.vdf').read()
    ok(f'{n}: again over it: says updated, saves and settings there, still one entry','updated from' in t and open(D+'/saves/mine.sav').read()=='mine' and sorted(os.listdir(D))==before and v.count(exe)==1,t)
print('faults:',bad); sys.exit(bad>0)
