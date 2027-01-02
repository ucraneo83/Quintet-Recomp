"""The whole update with the finished games: a Steam Deck package, installed by its installer, is offered a pretend newer one (the same with its version changed in place), takes it on the start screen
and goes on as the new program; saves, settings, ROM, the menu entry and Steam's list stay.   python3 update_game.py PACKAGE_DIR ROM_DIR [SoulBlazer ...]   (WSL, no window; about 20 s)"""
import sys,os,re; args=sys.argv[1:]; sys.argv=sys.argv[:1]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'update.py')).read(); src=src[:src.index('with ThreadPoolExecutor(2)')]+src[src.index('def tree('):src.index('def one(')]; exec(src)
import http.server,glob,tempfile
W=os.path.expanduser('~/quintet/runs/update_game'); shutil.rmtree(W,ignore_errors=True); PK,RD=args[0],args[1]; OLD=os.environ.get('OLD_DIR')          # a folder with an earlier release: from that one to PACKAGE_DIR, both as they are
E={'SoulBlazer':('SoulBlazerSNESRecomp','sb_us'),'IllusionOfGaia':('GaiaSNESRecomp','iog_us'),'Terranigma':('TerranigmaSNESRecomp','tn_eu')}
def one(n):
    exe,rom=E[n]; H=f'{W}/{n}/home deck'; u=f'{W}/{n}/un'; os.makedirs(H); os.makedirs(u); B=f'{W}/{n}/bin'; os.makedirs(B)
    for f,t in (('kdialog','exit 0'),('steamos-add-to-steam','d="$HOME/.local/share/Steam/userdata/1/config"; mkdir -p "$d"; sed -n "s/^Exec=//p" "$1" >> "$d/shortcuts.vdf"'),('pgrep','case "$*" in "-x steam") exit 0;; esac; exit 1')): open(f'{B}/{f}','w').write('#!/bin/sh\n'+t+'\n'); os.chmod(f'{B}/{f}',0o755)
    old=open(f'{OLD or PK}/{n}-SteamDeck.tar.gz','rb').read(); tarfile.open(fileobj=io.BytesIO(old)).extractall(u); shutil.copy(f'{RD}/{rom}.sfc',f'{u}/{n}-SteamDeck/my.sfc')
    have=re.search(r'^VERSION=v(\S+)',open(f'{u}/{n}-SteamDeck/install/game.conf').read(),re.M)[1]; a=have.split('.'); new='.'.join(a[:2]+[str((int(a[2])+1)%10)])
    i=io.BytesIO(); t=tarfile.open(fileobj=i,mode='w:gz')
    for m in tarfile.open(fileobj=io.BytesIO(old)):
        d=tarfile.open(fileobj=io.BytesIO(old)).extractfile(m.name).read() if m.isfile() else b''; d=d.replace(b'\0'+have.encode()+b'\0',b'\0'+new.encode()+b'\0') if m.name.endswith('/'+exe) else d+b' ' if m.name.endswith('README.txt') else d; m.size=len(d); t.addfile(m,io.BytesIO(d))
    t.close(); p=i.getvalue()
    if OLD: p=open(f'{PK}/{n}-SteamDeck.tar.gz','rb').read(); new=re.search(rb'^VERSION=v(\S+)',tarfile.open(fileobj=io.BytesIO(p)).extractfile(f'{n}-SteamDeck/install/game.conf').read(),re.M)[1].decode()
    J=json.dumps({'tag_name':'v'+new,'prerelease':False,'draft':False,'body':'<!-- update: a pretend one -->','assets':[{'name':f'{n}-SteamDeck.tar.gz','size':len(p),'digest':'sha256:'+hashlib.sha256(p).hexdigest()}]}).encode(); seen=[]
    class S(BaseHTTPRequestHandler):
        def log_message(s,*a): pass
        def do_GET(s): seen.append(s.path); d=J if s.path.startswith('/repos/') else p; s.send_response(200); s.send_header('Content-Length',str(len(d))); s.end_headers(); s.wfile.write(d)
    v=ThreadingHTTPServer(('127.0.0.1',0),S); threading.Thread(target=v.serve_forever,daemon=True).start(); base=dict(os.environ,HOME=H,PATH=B+':'+os.environ['PATH'],STEAM_WAIT='1')
    subprocess.run(['sh',f'{u}/{n}-SteamDeck/install/install.sh'],env=base,cwd='/',check=True,capture_output=True); D=f'{H}/Games/{n}'; os.makedirs(D+'/saves',exist_ok=True); open(D+'/saves/mine.sav','w').write('mine'); open(D+'/menu.ini','w').write('volume=37\n'); shots=f'{W}/{n}/shots'; os.makedirs(shots)
    keep={k:x for k,x in tree(H).items() if k.split('/')[-1] in ('mine.sav','menu.ini','my.sfc','rom.cfg','shortcuts.vdf') or k.endswith('.desktop')}; w='.'*16
    # the ROM is known: PLAY is marked, three lines down is CHECK FOR UPDATE; UPDATE NOW; RESTART; the new program shows its version in its first picture
    r=subprocess.run([f'{D}/{exe}'],cwd='/',env=dict(base,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',START_SCRIPT='..sDDDA'+w+'sA'+w*3+'sA'+w,START_SHOTS=shots,UPDATE_TEST_SERVER=f'http://127.0.0.1:{v.server_address[1]}'),capture_output=True,text=True,timeout=60); v.shutdown()
    after=tree(H); ok=b'\0'+new.encode()+b'\0' in open(f'{D}/{exe}','rb').read() and os.access(f'{D}/{exe}',os.X_OK) and all(after.get(k)==x for k,x in keep.items()) and len(keep)==6 and open(D+'/.installed-version').read()==f'v{new}\n' and not [x for x in os.listdir(D) if x.startswith('update')] and (OLD or after[f'Games/{n}/README.txt'].endswith(b' '))
    print('ok  ' if ok else 'BAD ',n,have,'->',new,'| asked for:',len(seen),'| pictures',len(os.listdir(shots)),'' if ok else (sorted(keep),[x for x in os.listdir(D) if x.startswith('update')],open(D+'/.installed-version').read(),r.returncode,r.stderr[-900:])); return ok
if __name__=='__main__':
    with ThreadPoolExecutor(2) as e: bad=list(e.map(one,args[2:] or list(E))).count(False)
    print('faults:',bad); sys.exit(bad>0)
