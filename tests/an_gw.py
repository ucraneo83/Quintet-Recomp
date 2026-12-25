from gw import *
K=24; done=[k for k in range(int(sys.argv[2]) if len(sys.argv)>2 else K) if all(os.path.exists(f'{H}/runs/gw{o}_{k}/dump') for o in (0,1))]
P=places('iog'); n=nat=0; bad=[]; ch=[]; miss=0
for k in done:
    for p in P[k::K]:
        for c in 'abc':
            t=f'{p[0]:03x}{c}'; a,b=(wide(f'{H}/runs/gw{o}_{k}',t) for o in (0,1))
            if a is None or b is None or a.shape!=b.shape: miss+=1; continue
            n+=1; l=(a.shape[1]-256)//2; d=(a!=b).any(2); q=int(d[:,l:l+256].sum()); m=int(d.sum())-q
            if q: bad.append((t,q))
            if m: ch.append((m,t,k))
ch.sort(reverse=True); print('scenes',len(done)*len(P)//K,'pictures',n,'missing',miss,'| native part changed in',len(bad),bad[:10],'| side strips corrected in',len(ch),'pictures of',len({t[:3] for _,t,_ in ch}),'scenes',[(t,m) for m,t,_ in ch[:12]])
rows=[]; seen=set()
for m,t,k in ch:
    if t[:3] in seen: continue
    seen.add(t[:3]); rows.append(np.concatenate([wide(f'{H}/runs/gw1_{k}',t),np.full((224,6,3),255,np.uint8),wide(f'{H}/runs/gw0_{k}',t)],1))
    if len(rows)>=int(sys.argv[1]): break
if rows: sheet([rows[i:i+3] for i in range(0,len(rows),3)],OUT+'gw.png')
