import json,glob,os,sys
H=os.path.expanduser('~/quintet/runs/'); g=sys.argv[1]; R=[];W=[];bad=0
for f in sorted(glob.glob(H+f'aud_{g}_*.json')):
    j=json.load(open(f)); R+=j['res']; W+=j['want']; bad+=j['rc']!=0
miss=len(W)-len(R); px=sorted(R,key=lambda r:-r['px']); eq=sum(1 for r in R if r['px']<0.5); m0=sum(1 for r in R if r['mem']==0); wrong=[r['tag'] for r in R if r.get('maps') and r['maps'][0]!=r['maps'][1]]
print(g,'moments wanted',len(W),'compared',len(R),'runs with a bad exit',bad,'| picture equal (<0.5%% of pixels):',eq,'| memory identical:',m0,'| other scene than the original:',len(wrong))
print('  largest picture differences:',[(r['tag'],round(r['px'],1),r['mem']) for r in px[:14]])
import collections; print('  memory difference sizes:',sorted(collections.Counter(min(r['mem'],1000)//50*50 for r in R).items())[:12])
