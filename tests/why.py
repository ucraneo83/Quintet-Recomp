from still import *
def two(j):
    a,tag,side=j; i,side,rc,F=go(a,tag,side); mid=len(F)//2; G=F.astype(np.int16); A=G[mid-34:mid+34]; B=np.concatenate([G[mid-65:mid-56],G[mid+57:mid+66]])
    nv=lambda P,Q:((P<Q.min(0)-20)|(P>Q.max(0)+20)).any(3).mean(0)>.5
    m=nv(A,B)|nv(B,A); return '%02x%s'%(i,side[0]),F[mid],F[mid-60],np.repeat(m[...,None]*np.uint8(255),3,2)
pp.EXE=H+'/old/'+sys.argv[1]; J=[]
for q in sys.argv[3:]:
    a=[a for a in SP if a[2]==int(q[:2],16)][0]; J.append((a,'why','left' if q[2]=='l' else 'right'))
with ProcessPoolExecutor(5,mp_context=__import__("multiprocessing").get_context("fork")) as p: R=list(p.map(two,J))
rows=[]
for k in range(0,len(R),2): rows.append(sum([[r[1],r[2],r[3]] for r in R[k:k+2]],[]))
sheet(rows,sys.argv[2]); print([r[0] for r in R])
