"""CHECK FOR UPDATE without the internet: a pretend GitHub on this machine, behaving well and badly; the folder afterwards byte by byte.
python3 update.py [real]     (Linux / WSL; seconds; "real" also asks the real GitHub for the latest release, changes nothing)"""
import os,sys,json,hashlib,io,tarfile,subprocess,shutil,threading,socket,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=os.path.expanduser('~/quintet/runs/update'); subprocess.run(['chmod','-R','u+w',W],capture_output=True); shutil.rmtree(W,ignore_errors=True); os.makedirs(W,exist_ok=True); bad=0
def sh(*a): return subprocess.run(a,capture_output=True,text=True)
def build(own,out):
    f=sh('sdl2-config','--cflags').stdout.split(); l=sh('sdl2-config','--libs').stdout.split()
    r=sh('gcc','-O1','-g','-fsanitize=address,undefined','-Wall','-DROM_ZIP_CRC=0',f'-DOWN="{own}"',f'-I{R}/shared',*f,R+'/tests/update_unit.c',R+'/shared/update.c','-o',out,*l); assert not r.returncode,r.stderr[-1500:]
with ThreadPoolExecutor(2) as e: list(e.map(lambda a:build(*a),[('1.3.0',W+'/p130'),('1.4.0',W+'/p140')]))
def pack(files,top='Game-SteamDeck/'):
    b=io.BytesIO(); t=tarfile.open(fileobj=b,mode='w:gz')
    for n,d in files.items():
        i=tarfile.TarInfo(top+n); i.size=len(d); i.mtime=1798832770.5; t.addfile(i,io.BytesIO(d))          # as tests/pack.py: with an entry of its own for the time
    t.close(); return b.getvalue()
new=open(W+'/p140','rb').read(); old=open(W+'/p130','rb').read()
GOOD={'Game':new,'README.txt':b'new readme','assets/img/a.tga':b'new a','assets/b/c/new.txt':b'brand new','install/install.sh':b'#!/bin/sh\n','Install on Steam Deck.desktop':b'x','saves/save.srm':b'NEVER','menu.ini':b'NEVER','empty.txt':b'','assets/'+'long/'*22+'name.txt':b'a path that does not fit into 100 letters'}
def start(case,tag='v1.4.0',files=GOOD,sha=None,size=None,cut=0,slow=0,code=200,asset='Game-SteamDeck.tar.gz',pre=False,body='**x**\n<!-- update: One line | and "two" -->',text=None):
    p=pack(files) if files is not None else b''; real=hashlib.sha256(p).hexdigest()
    J=text if text is not None else json.dumps({'url':'x','assets':[{'name':'Other.zip','uploader':{'name':'a"b','x':[1,{'name':'Game-SteamDeck.tar.gz'}]},'size':3,'digest':None},{'name':asset,'size':size or len(p),'digest':'sha256:'+(sha or real)}],'tag_name':tag,'prerelease':pre,'draft':False,'body':body})
    class H(BaseHTTPRequestHandler):
        def log_message(s,*a): pass
        def do_GET(s):
            seen.append((s.path,s.headers.get('User-Agent')))
            if s.path=='/repos/owner/repo/releases/latest': d=J.encode(); s.send_response(code)
            elif s.path==f'/owner/repo/releases/download/{tag}/Game-SteamDeck.tar.gz': d=p; s.send_response(200)
            else: d=b'no'; s.send_response(404)
            s.send_header('Content-Length',str(len(d))); s.end_headers()
            try:
                if d is p and cut: s.wfile.write(d[:cut]); s.wfile.flush(); s.connection.shutdown(socket.SHUT_RDWR); return
                if d is p and slow:
                    for k in range(0,len(d),slow): s.wfile.write(d[k:k+slow]); s.wfile.flush(); time.sleep(.05)
                else: s.wfile.write(d)
            except OSError: pass
    seen=[]; v=ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=v.serve_forever,daemon=True).start(); return v,seen
def tree(d): return {os.path.relpath(os.path.join(r,f),d):open(os.path.join(r,f),'rb').read() for r,_,F in os.walk(d) for f in F}
def one(case,want,same=True,arg=None,prep=None,server=True,**k):
    global bad; d=f'{W}/{case}'; os.makedirs(d+'/assets/img'); os.makedirs(d+'/saves'); os.makedirs(d+'/msu1')
    for n,x in {'Game':old,'README.txt':b'old readme','assets/img/a.tga':b'old a','saves/save.srm':b'mine','menu.ini':b'set','my.sfc':b'rom','msu1/t.pcm':b'pcm','.installed-version':b'v1.3.0\n','.installed-files':b'./Game\n'}.items(): open(f'{d}/{n}','wb').write(x)
    os.chmod(d+'/Game',0o755); 
    if prep: prep(d)
    v,seen=start(case,**k) if server else (None,[]); before=tree(d); port=v.server_address[1] if v else 1
    r=subprocess.run([d+'/Game']+([arg] if arg else []),cwd='/',env=dict(os.environ,UPDATE_TEST_SERVER=f'http://127.0.0.1:{port}',ASAN_OPTIONS='detect_leaks=0',LD_LIBRARY_PATH='/nonsense'),capture_output=True,text=True,timeout=40); v and v.shutdown()
    os.chmod(d,0o755); after=tree(d); gone=not any(x.startswith('update.') for x in os.listdir(d))
    good=want in r.stdout and 'ERROR' not in r.stderr and 'runtime error' not in r.stderr and gone and r.returncode==0
    if same: good=good and after==before
    else:
        exp={k:v for k,v in before.items() if k not in GOOD}|{k:x for k,x in GOOD.items() if k not in ('saves/save.srm','menu.ini','Install on Steam Deck.desktop')}|{'saves/save.srm':b'mine','menu.ini':b'set','.installed-version':b'v1.4.0\n','.installed-files':after['.installed-files']}
        good=good and after==exp and os.access(d+'/Game',os.X_OK) and os.access(d+'/install/install.sh',os.X_OK) and b'./assets/b/c/new.txt\n' in after['.installed-files'] and b'save' not in after['.installed-files'] and r.stdout.count('RUNNING')==2
    good=good and all(u=='Quintet-Recomp-Updater' for _,u in seen); bad+=not good; print('ok  ' if good else 'BAD ',case,'|',r.stdout.strip().split('\n')[-1][:110],'' if good else '\n'+r.stdout+r.stderr[-800:]+str([x for x in after if after[x]!=before.get(x)][:9])); return r
def locked(d): os.makedirs(d+"/README.txt.d"); os.remove(d+"/assets/img/a.tga"); os.chmod(d+"/assets/img",0o555)
def lines(**k): return dict(GOOD,**k)
J=[lambda:one('newer','RUNNING 1.4.0',same=False),lambda:one('news','[One line] [and "two"]',same=False),lambda:one('same','STATE 2 1.3.0',tag='v1.3.0'),lambda:one('older','STATE 2 1.2.9',tag='v1.2.9'),
   lambda:one('ten is more than nine','RUNNING 1.4.0',same=False,files=GOOD) ,lambda:one('old tag','NO ANSWER THAT FITS',tag='rc39'),lambda:one('tag with a path','NO ANSWER THAT FITS',tag='v1.4.0/../../x'),
   lambda:one('no connection','NO CONNECTION',server=False),lambda:one('refused','NO ANSWER THAT FITS',code=403,text='{"message":"API rate limit exceeded","documentation_url":"x"}'),lambda:one('no release yet','STATE 2 ',code=404,text='{"message":"Not Found","documentation_url":"x","status":"404"}'),lambda:one('not json','NO ANSWER THAT FITS',text='<html>"tag_name": "v9.9.9"'),lambda:one('cut json','NO ANSWER THAT FITS',text='{"tag_name":"v1.4.0","assets":[{"name":"Game-St'),
   lambda:one('pre-release','NO ANSWER THAT FITS',pre=True),lambda:one('no file for us','NO ANSWER THAT FITS',asset='Game-Windows.zip'),
   lambda:one('cut off','THE CONNECTION BROKE OFF',cut=5000),lambda:one('wrong checksum','THE DOWNLOAD IS DAMAGED',sha='0'*64),lambda:one('wrong size','THE DOWNLOAD IS NOT WHOLE',size=999999),lambda:one('larger than promised','THE CONNECTION BROKE OFF',size=2000),
   lambda:one('stopped','STATE 3 1.4.0',arg='stop',slow=40000),lambda:one('another version inside','NOT THE PROGRAM THAT WAS PROMISED',files=lines(Game=old)),lambda:one('without the program','NOT THE PROGRAM THAT WAS PROMISED',files={'README.txt':b'x'}),
   lambda:one('path leads out','THE DOWNLOAD IS DAMAGED',files=lines(**{'../../evil':b'x'})),lambda:one('long path leads out','THE DOWNLOAD IS DAMAGED',files=lines(**{'assets/'+'long/'*22+'../'*25+'evil':b'x'})),lambda:one('path leads out 2','THE DOWNLOAD IS DAMAGED',files=lines(**{'assets/../../evil':b'x'})),
   lambda:one('folder cannot be written','CANNOT BE WRITTEN',prep=lambda d:os.chmod(d,0o555)),lambda:one("a file in the way","A FILE COULD NOT BE REPLACED",prep=locked)]
J.append(lambda:one('full disk','THE DISK IS FULL',arg='full'))          # files may not grow past a size: as a full disk, at the unpacking
with ThreadPoolExecutor(4) as e: list(e.map(lambda f:f(),[j for j in J if j]))
if sys.argv[1:]==['real']:
    b=W+'/real'; os.makedirs(b); c=open(R+'/tests/update_unit.c').read().replace('owner/repo','ucraneo83/Quintet-Recomp').replace('"Game"','"SoulBlazer"').replace('Update_Take();','return 0;'); open(W+'/r.c','w').write(c)
    f=sh('sdl2-config','--cflags').stdout.split(); l=sh('sdl2-config','--libs').stdout.split(); r=sh('gcc','-w','-DROM_ZIP_CRC=0','-DOWN="0.0.1"',f'-I{R}/shared',*f,W+'/r.c',R+'/shared/update.c','-o',b+'/Game',*l); print(r.stderr[-300:],'real:',sh(b+'/Game').stdout.strip().split('\n')[1:])
print('faults:',bad); sys.exit(bad>0)
