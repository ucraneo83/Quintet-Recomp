from port import *
tag=sys.argv[1]; R=sum([json.load(open(f'{H}/runs/{tag}_{k}.json')) for k in range(3)],[]); R.sort()
print(len(R),'maps | native area identical (<1%):',sum(r[1]<1 for r in R),'| 1-5%:',sum(1<=r[1]<5 for r in R),'| worse:',[('%02x'%r[0],r[1]) for r in R if r[1]>=5])
row=[]
for r in sorted(R,key=lambda r:-r[1])[:24]:
    z=np.load(f'{H}/runs/{tag}_{r[0]:02x}.npz'); b=np.full_like(z['a'],60); s=int(z['sh']); b[:,s:s+256]=z['b']; row.append(np.concatenate([z['a'],b])[::2,::2])
sheet([row[i:i+8] for i in range(0,len(row),8)],f'/tmp/quintet-work/an/{tag}.png')
