from port import *
code={int(k):v for k,v in json.load(open(f'{H}/runs/spc_code.json')).items()}
print('listing'); 
for a in sorted(code):
    if 0x4a0<=a<=0x5e0 or 0x430<=a<=0x462: print('%04x %s'%(a,' '.join(code[a])),end=' | ')
print()
for n in ('norm','slow'):
    E=json.load(open(f'{H}/runs/spc_{n}.ex')); print(n)
    runs=[];cur=0
    for i,a in enumerate(E):
        if a[0]==0x576: cur+=1
        elif not 0x570<=a[0]<=0x57f and cur: runs.append((cur,E[i][1])); cur=0
    import collections; print(' turns per visit',[r[0] for r in runs[:64]])
    i=[k for k,a in enumerate(E) if a[0]==0x570 or a[0]==0x56e][:3]
    k=next((k for k,a in enumerate(E) if a[0]==0x572),0); print('\n'.join('  %04x %s %s %s %s %s'%(a[0],a[2],a[3],a[4],a[5],a[6]) for a in E[max(0,k-14):k+14]))
