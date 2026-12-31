A=/tmp/quintet-work/an; D=~/quintet/ziptest; mkdir -p $D; cd $D
cat > t.c <<'C'
#include <stdio.h>
#include "rom_zip.h"
int main(int c,char**v){ for(int i=1;i<c;++i){ FILE*f=fopen(v[i],"rb"); fseek(f,0,SEEK_END); size_t n=ftell(f); rewind(f); uint8_t*b=malloc(n?n:1); if(fread(b,1,n,f)!=n) return 2; fclose(f);
 int r=rom_zip_unwrap(&b,&n); uint32_t h=2166136261u; for(size_t k=0;k<n;++k) h=(h^b[k])*16777619u; printf("%d %zu %08x\n",r,n,h); free(b);} }
C
gcc -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -DROM_ZIP_CRC=0x31B965DBu -I ~/quintet/tnrecomp/snesrecomp/runner/src t.c -o t || exit 1
python3 - <<'P'
import zipfile,subprocess as sp,os,random,struct
H=os.path.expanduser('~/quintet/roms/'); R={k:open(H+k+'.sfc','rb').read() for k in('sb_us','iog_us','tn_eu')}
def h(b):
    x=2166136261
    for c in b: x=((x^c)*16777619)&0xffffffff
    return x
def mk(n,items,**k):
    with zipfile.ZipFile(n,'w') as z:
        for name,data,m,l in items: z.writestr(zipfile.ZipInfo(name),data,m,l)
ST,DF=zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED; r=R['sb_us']; exp={}
for k,v in R.items():
    for l in (1,6,9): mk(f'{k}{l}.zip',[(k+'.sfc',v,DF,l)]); exp[f'{k}{l}.zip']=(1,v)
mk('stored.zip',[('a.sfc',r,ST,0)]); exp['stored.zip']=(1,r)
mk('folder.zip',[('readme.txt',b'hello'*99,DF,9),('Games/Soul Blazer (USA).SMC',b'\0'*512+r,DF,9),('__MACOSX/Games/._x.smc',b'zz',DF,9)]); exp['folder.zip']=(1,b'\0'*512+r)
G=R['iog_us']; T=R['tn_eu']; hd=b'\0'*512+r          # several ROMs in one archive: the one with the right checksum (Soul Blazer's here)
for n,L,w in (('two.zip',[('a.sfc',r),('b.sfc',r)],r),('all.zip',[('Gaia.sfc',G),('x/Terranigma.smc',T),('Soul Blazer.sfc',r),('readme.txt',b'hi')],r),('first.zip',[('Soul Blazer.sfc',r),('Gaia.sfc',G)],r),
              ('header.zip',[('Gaia.sfc',G),('Soul Blazer.smc',hd),('Terranigma.sfc',T)],hd),('others.zip',[('Gaia.sfc',G),('Terranigma.sfc',T)],None),('othersh.zip',[('Gaia.smc',b'\0'*512+G),('Terranigma.sfc',T)],None)):
    mk(n,[(a,b,DF,6) for a,b in L]); exp[n]=(1,w) if w else (0,None)
mk('none.zip',[('a.txt',b'x',DF,6)]); exp['none.zip']=(0,None)
b=bytearray(open('sb_us6.zip','rb').read()); b[len(b)//2]^=1; open('bad.zip','wb').write(b); exp['bad.zip']=(0,None)
open('cut.zip','wb').write(open('sb_us6.zip','rb').read()[:400000]); exp['cut.zip']=(0,None)
open('plain.sfc','wb').write(r); exp['plain.sfc']=(0,None); open('empty.zip','wb').write(b''); exp['empty.zip']=(0,None)
out=sp.run(['./t']+list(exp),capture_output=True,text=True); L=out.stdout.split('\n'); print(out.stderr[:500]); ok=0
fast={}
for (n,(want,data)),l in zip(exp.items(),L):
    f=l.split(); d=data if want else open(n,'rb').read(); fast.setdefault(id(d),None); good=int(f[0])==want and int(f[1])==len(d) and int(f[2],16)==h(d); ok+=good
    if not good: print('WRONG',n,l)
print('archives right',ok,'of',len(exp))
small=bytes(random.Random(1).randbytes(300))*20; mk('s.zip',[('a.sfc',small,DF,9)]); s=open('s.zip','rb').read(); rnd=random.Random(7); os.makedirs('f',exist_ok=True); N=4000; names=[]
for i in range(N):
    b=bytearray(s)
    for _ in range(rnd.randint(1,4)): b[rnd.randrange(len(b))]=rnd.randrange(256)
    if rnd.random()<.2: b=b[:rnd.randrange(len(b))]
    open(f'f/{i}','wb').write(b); names.append(f'f/{i}')
q=sp.run(['./t']+names,capture_output=True,text=True); print('damaged archives',N,'crash or memory error:',q.returncode!=0,q.stderr[:300],'lines',q.stdout.count('\n'))
P
