from port import *
import port as pp,collections
from concurrent.futures import ThreadPoolExecutor
pp.EXE=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'
def one(a):
    n,t0,t1=a; lo,hi=int(t0*1024000),int(t1*1024000)
    rc,o,t,d=pp.port('spc_'+n,'turbo on\nwait 660\nquit\n',env={'SNESRECOMP_SPC_EXEC_LOG':f'{lo}-{hi}','SNESRECOMP_DSP_LOG':'1'},timeout=150)
    E=[]; D=collections.Counter()
    for l in o.splitlines():
        if l.startswith('[sx]'): f=l.split(); E.append((int(f[1],16),int(f[2]),f[3],f[4],f[5],f[6],f[7]))
        elif l.startswith('[pl] S') and l.split()[1] in('SE','SD'):
            f=l.split(); c=int(f[3])
            if lo<=c<=hi: D[f[1]+f[4]]+=1
    return n,E,D
R=list(ThreadPoolExecutor(2).map(one,[('norm',5.62,5.82),('slow',6.45,6.65)]))
for n,E,D in R:
    cyc=collections.Counter(); 
    for a,b in zip(E,E[1:]): cyc[a[0]>>4]+=b[1]-a[1]
    tot=sum(cyc.values()); print(n,'opcodes',len(E),'cycles',tot); print('  busiest 16-byte blocks:',[('%03x0'%k,'%.0f%%'%(100*v/tot)) for k,v in cyc.most_common(16)]); print('  dsp',D.most_common(14))
    c2=collections.Counter(a[0] for a in E); print('  loops per address',[('%04x'%k,v) for k,v in c2.most_common(12)])
    json.dump(E,open(f'{H}/runs/spc_{n}.ex','w'))
# disassembly-ish listing of the code seen in the slow part
code={}
for n,E,D in R:
    for a in E: code[a[0]]=a[2:5]
json.dump({k:v for k,v in code.items()},open(f'{H}/runs/spc_code.json','w'))
