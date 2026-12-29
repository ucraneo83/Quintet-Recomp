"""Do the finished packages hold anything out of a ROM? Compares every position of every file with pieces of 24 bytes taken every
6 bytes of the ROM, and plants a piece to prove that the search finds one. WSL, about half a minute.  python3 rombytes.py [folder]
Known and harmless: alphabet and counting tables (21 22 23 ..., 41 42 43 ...) that SDL2.dll and Terranigma both have."""
import zipfile,tarfile,os,sys,time,numpy as np
H=os.path.expanduser('~/quintet/roms/'); R=(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','release'))+'/'; N=24; t0=time.time()
def win(b):          # every position as one 64-bit number
    a=np.frombuffer(b,np.uint8); return np.ndarray((len(a)-7,),np.uint64,a.tobytes(),strides=(1,))
def scan(d,r,K,O):
    v=win(d); i=np.searchsorted(K,v); i[i==len(K)]=0; h=np.flatnonzero(K[i]==v); out=[]
    for p in h:
        k=i[p]
        while k<len(K) and K[k]==v[p]:
            o=int(O[k])
            if d[p:p+N]==r[o:o+N]: out.append((int(p),o)); break
            k+=1
    return out
for n,rom in (('SoulBlazer','sb_us.sfc'),('IllusionOfGaia','iog_us.sfc'),('Terranigma','tn_eu.sfc')):
    r=open(H+rom,'rb').read(); w=win(r); A=np.frombuffer(r,np.uint8); O=np.arange(0,len(r)-N,6); Q=np.sort(A[O[:,None]+np.arange(8)],1); O=O[(np.diff(Q,axis=1)>0).sum(1)>=5]; Q=np.sort(A[O[:,None]+np.arange(N)],1); O=O[(np.diff(Q,axis=1)>0).sum(1)>=9]; K=w[O]; s=np.argsort(K,kind='stable'); K,O=K[s],O[s]; L=[]
    with zipfile.ZipFile(R+n+'-Windows.zip') as z: L+=[(i.filename,z.read(i)) for i in z.infolist() if not i.is_dir()]
    with tarfile.open(R+n+'-SteamDeck.tar.gz') as t: L+=[(m.name,t.extractfile(m).read()) for m in t.getmembers() if m.isfile()]
    hits=[(name,)+h for name,d in L if len(d)>N for h in scan(d,r,K,O)]; count=[h for h in hits if len({(b-a)&255 for a,b in zip(r[h[2]:h[2]+N],r[h[2]+1:h[2]+N])})==1]; hits=[h for h in hits if h not in count]
    probe=b'\0'*777+r[0x8123:0x8123+40]+b'\0'*99          # does the search find a planted piece?
    print(n,'files',len(L),'MB',round(sum(len(d) for _,d in L)/1e6,1),'pieces',len(K),'found',len(hits),'(and counting tables:',len(count),')',[(a.split('/')[-1],hex(b),hex(c),r[c:c+N].hex()) for a,b,c in hits[:6]],'| planted piece found:',len(scan(probe,r,K,O))>0,round(time.time()-t0,1),'s',flush=True)
