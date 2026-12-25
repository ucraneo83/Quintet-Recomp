from port import *
import port as pp
exe=sys.argv[1]; name=sys.argv[2]; pp.EXE=exe
env={'SNESRECOMP_DSP_LOG':'1','SNESRECOMP_PORT_LOG':'1'}
for a in sys.argv[4:]: k,v=a.split('='); env[k]=v
rc,o,t,d=pp.port(name,f'turbo on\nwait {sys.argv[3]}\nquit\n',env=env,timeout=170)
L=[l.split() for l in o.splitlines() if l.startswith('[pl]')]
K=[(int(l[3]),int(l[2],16)) for l in L if l[1]=='SE' and l[4]=='4C' and int(l[2],16)]
print('exit',rc,'%.0fs'%t,'lines',len(L),'note starts',len(K))
json.dump(K,open(f'{H}/runs/{name}.kon','w'))
for i in range(0,min(len(K),96),8): print('  '.join(f'{c/1024000:7.3f}:{v:02x}' for c,v in K[i:i+8]))
W=[l for l in L if l[1]=='SW']; R=[l for l in L if l[1]=='SR']; print('port writes by the sound program',len(W),'reads',len(R),'pcs',__import__('collections').Counter(l[4] for l in R).most_common(8))
