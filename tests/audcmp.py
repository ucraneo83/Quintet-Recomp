import json,glob,os,time
H=os.path.expanduser('~/quintet/runs/')
new={r['tag']:r for f in glob.glob(H+'aud_iog_*.json') for r in json.load(open(f))['res']}
for pat in ('iog_part*.json',):
    F=sorted(glob.glob(H+pat)); old={}
    for f in F:
        j=json.load(open(f)); old.update({r['tag']:r for r in j['res']})
    print(pat,len(F),'files, written',time.strftime('%m-%d %H:%M',time.localtime(os.path.getmtime(F[0]))) if F else '', 'moments',len(old))
    both=[t for t in new if t in old]; worse=[(t,round(old[t]['px'],1),round(new[t]['px'],1)) for t in both if new[t]['px']>old[t]['px']+1]; better=[(t,round(old[t]['px'],1),round(new[t]['px'],1)) for t in both if new[t]['px']<old[t]['px']-1]
    print(' in both',len(both),'| differing pictures then',sum(1 for t in both if old[t]['px']>=.5),'now',sum(1 for t in both if new[t]['px']>=.5),'| worse now',len(worse),worse[:12],'| better now',len(better),better[:6])
    print(' memory bytes differing, median then',sorted(old[t]['mem'] for t in both)[len(both)//2],'now',sorted(new[t]['mem'] for t in both)[len(both)//2])
print('other scene:',[(t,r['maps']) for t,r in new.items() if r.get('maps') and r['maps'][0]!=r['maps'][1]])
