from port import *
r=open(H+'/roms/tn_eu.sfc','rb').read(); w=lambda o:r[o]|r[o+1]<<8; T={}; bad=0
def add(m,k,ls,X,Y):
    if 0<m<0x456 and X<8192 and Y<8192: T.setdefault(m,[]).append((X,Y,ls,k))
for i in range(1110):
    p=w(0x18000+2*i)
    if p<0x8000: continue
    o=0x10000+p; n=0
    while r[o]!=0xff and n<60:
        m=w(o+4)
        if m&0x8000:
            q=0x10000+m
            for _ in range(12):
                if w(q)==0xffff: break
                add(w(q+2)&0x7fff,r[q+4],r[q+5],w(q+6),w(q+8))
                if w(q)==0: break
                q+=10
        else: add(m,r[o+6],r[o+7],w(o+8),w(o+10))
        o+=12; n+=1
print('maps with an entrance',len(T),[('%x'%k,T[k][0]) for k in list(sorted(T))[:6]]); json.dump({str(k):v for k,v in T.items()},open(H+'/runs/tn_doors.json','w'))
