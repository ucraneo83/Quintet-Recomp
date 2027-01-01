import os,json
r=open(os.path.expanduser('~/quintet/roms/tn_eu.sfc'),'rb').read(); w=lambda i:r[i]|r[i+1]<<8
S=dict(line.split() for line in '''09b cb9ee8
0b6 cbc1e6
0d9 cbbadb
0dc caca22
0e3 caf3f0
0ea ccd840
207 cbbd5d
209 cbacec
20b cb824d
20d ccf125
20e cbe335
20f cba1eb
210 c9e3ca
211 caca4c
212 cafbca
213 cba249
214 cbaf77
215 caf647
216 cae04f
217 cbe348
218 cccbde
22a cbaac4
250 d4f8a0
251 d4f8bc
252 d4f8d8
2a5 cb87c5'''.split('\n'))
T=json.load(open(os.path.expanduser('~/quintet/play/run/tn_who.json'))); PC=sorted({int(o[2],16)&0x3fffff for v in T.values() for o in v})
for n,a in S.items():
    a=int(a,16)&0x3fffff; lo=max([p for p in PC if p<=a and p>>16==a>>16 and a-p<0x500] or [a-0x90]); lo=min(lo,a-0x60); out=[]; i=lo
    while i<a+60:
        if r[i]==2 and r[i+1] in (7,8,9):
            c=r[i+1]; j=i+2; L=[]
            while 1:
                v=w(j); j+=2; L.append(v)
                if c!=9 or v&0x8000 or len(L)>12: break
            if all((v&0xfff)<0x600 for v in L):
                t={7:'SET ' if L[0]&0x8000 else 'clear ',8:'if ',9:'if all '}[c]+','.join(('%03x'%(v&0xfff))+('' if c==7 else {0:'',1:'!',2:'',3:'!',8:'',9:'!',10:''}.get(v>>12,'?%x'%(v>>12))) for v in L)+('' if c==7 else '->%04x'%w(j))
                out.append('%04x:%s'%(i&0xffff,t)); i=j if c==7 else j+2; continue
        i+=1
    print(n,'(from %06x)'%(lo|0xc00000),' | '.join(out)[:420])
