"""A pretend GitHub that offers the given package one version higher (the version in the program changed in place):  python3 update_server.py PACKAGE PROGRAM PORT SECONDS
prints the version it offers; then start the program with UPDATE_TEST_SERVER=http://127.0.0.1:PORT. Only this machine can reach it."""
import sys,os,io,re,json,hashlib,tarfile,zipfile,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
f,prog,port,secs=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); d=open(f,'rb').read(); o=io.BytesIO()
def change(n,x,b): return x.replace(b'\0'+b+b'\0',b'\0'+NEW.encode()+b'\0') if n.endswith('/'+prog) else x+b' ' if n.endswith('README.txt') else x
def version(x): return sorted(set(re.findall(rb'\0(\d+\.\d+\.\d+)\0',x)),key=lambda v:-x.count(v))
if f.endswith('.zip'):
    z=zipfile.ZipFile(io.BytesIO(d)); exe=next(z.read(i) for i in z.infolist() if i.filename.endswith('/'+prog)); text=next(z.read(i).decode() for i in z.infolist() if i.filename.endswith('/README.txt'))
else:
    z=tarfile.open(fileobj=io.BytesIO(d)); exe=next(z.extractfile(i).read() for i in z if i.name.endswith('/'+prog)); text=next(z.extractfile(i).read().decode() for i in z if i.name.endswith('/README.txt'))
OLD=re.search(r'v(\d+\.\d+\.\d+), \d{4}-',text)[1]; a=OLD.split('.'); NEW='.'.join(a[:2]+[str((int(a[2])+1)%10)]); assert b'\0'+OLD.encode()+b'\0' in exe,version(exe)[:5]
if f.endswith('.zip'):
    with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as w:
        for i in z.infolist(): w.writestr(i,change(i.filename,z.read(i),OLD.encode()),zipfile.ZIP_DEFLATED)
else:
    with tarfile.open(fileobj=o,mode='w:gz') as w:
        for i in z: x=change(i.name,z.extractfile(i).read(),OLD.encode()) if i.isfile() else b''; i.size=len(x); w.addfile(i,io.BytesIO(x))
p=o.getvalue(); n=os.path.basename(f); J=json.dumps({'tag_name':'v'+NEW,'prerelease':False,'draft':False,'body':'x\n<!-- update: a pretend one | only for the test -->','assets':[{'name':n,'size':len(p),'digest':'sha256:'+hashlib.sha256(p).hexdigest()}]}).encode()
class S(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        x=J if s.path.startswith('/repos/') else p if s.path.endswith('/v'+NEW+'/'+n) else None; s.send_response(200 if x else 404); s.send_header('Content-Length',str(len(x or b''))); s.end_headers(); s.wfile.write(x or b''); print('asked for',s.path,flush=True)
v=ThreadingHTTPServer(('127.0.0.1',port),S); threading.Thread(target=v.serve_forever,daemon=True).start(); print(OLD,'->',NEW,flush=True); time.sleep(secs)
