from port import *
g=sys.argv[1]; J=[json.load(open(p)) for p in glob.glob(f'{H}/runs/{g}_part*.json')]; R=sum([j['res'] for j in J],[]); W=sum(len(j['want']) for j in J); R.sort(key=lambda r:r['tag'])
print('exits',[j['rc'] for j in J],'fps',['%.0f'%(j['n']/j['t']) for j in J],'| checkpoints',W,'compared',len(R))
ok=[r for r in R if (r['maps'][0]&255)==(int(r['tag'][:-1],16)&255)]
print('places really entered',len(set(r['tag'][:-1] for r in ok)),'of',W//3,'| not entered:',' '.join(sorted(set(r['tag'][:-1] for r in R)-set(r['tag'][:-1] for r in ok))))
print('port and emulator on different map:',[(r['tag'],['%x'%m for m in r['maps']]) for r in R if r['maps'][0]!=r['maps'][1]][:20])
print('pixels identical',sum(r['px']==0 for r in R),'| <1%',sum(0<r['px']<1 for r in R),'| 1-10%',sum(1<=r['px']<10 for r in R),'| >10%',sum(r['px']>=10 for r in R),'| memory: median',np.median([r['mem'] for r in R]),'max',max(r['mem'] for r in R))
R.sort(key=lambda r:-r['px']); print('largest:',[(r['tag'],round(r['px'],1),r['mem'],r['poff']) for r in R[:24]])
row=[]
for r in R[:24]:
    z=np.load(f"{H}/runs/{g}_{r['tag']}.npz"); a,b=z['a'],z['b']; v=np.zeros_like(a); v[(np.abs((a&0xf8).astype(int)-(b&0xf8)).max(2)>8)]=[255,60,60]; row.append(np.concatenate([a,b,v])[::2,::2])
sheet([row[:12],row[12:]],f'/tmp/quintet-work/an/{g}_worst.png')
U=[]
for r in sorted(R,key=lambda r:r['tag']):
    if r['tag'][-1]=='b' and (r['maps'][0]&255)==(int(r['tag'][:-1],16)&255): U.append(np.load(f"{H}/runs/{g}_{r['tag']}.npz")['a'][::3,::3])
if U: sheet([U[i:i+18] for i in range(0,len(U),18)],f'/tmp/quintet-work/an/{g}_all.png')

# full-width pictures
if os.environ.get('WIDE')=='1':
    P=sorted(glob.glob(f'{H}/runs/{g}t*/dump/*b.*.wide.bgrx'),key=lambda p:os.path.basename(p)); V=[]; blk=[]
    for p in P:
        w=int(p.split('.')[-3]); a=np.fromfile(p,np.uint8).reshape(-1,w,4)[:224,:,2::-1]; V.append(a[::3,::3])
        m=(w-256)//2; L=(a[40:,:m].max(2)<8).mean(); R_=(a[40:,-m:].max(2)<8).mean(); blk.append((os.path.basename(p)[:3],round(L,2),round(R_,2)))
    print('wide pictures',len(P),'width',{int(p.split('.')[-3]) for p in P},'| both margins fully black:',sum(l>.98 and r>.98 for _,l,r in blk),'| at least one filled:',sum(l<=.98 or r<=.98 for _,l,r in blk))
    for q in range(0,len(V),130): sheet([V[q:q+130][i:i+13] for i in range(0,130,13) if V[q:q+130][i:i+13]],f'/tmp/quintet-work/an/{g}_widesheet{q//130}.png')
