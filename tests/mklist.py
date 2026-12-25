import json,os
H=os.path.expanduser('~/quintet/runs/'); W=json.load(open(H+'tnwide.json')); J=sorted(int(k) for k in json.load(open(H+'tn_doors.json'))); R=['%x'%s for s in J if s not in (1,4,7,0x22,0x23,0x24,0x25)]; w=['%x'%int(x,16) for x in W]; r=[x for x in R if x not in w][::7]; L=w+r
open(os.path.expanduser('~/quintet/tnlist'),'w').write(''.join('new x %s g%02d\n'%(','.join(L[k::12]),k) for k in range(12)))
