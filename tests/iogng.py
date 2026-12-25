from g import *
# doors: scene_warps at 0x018234..0x01A95E (bank $81), a word pointer per scene then lists
r=open(H+'/roms/iog_us.sfc','rb').read(); base=0x18234; end=0x1a95e; w=lambda o:r[o]|r[o+1]<<8
ptr=[];o=base;mn=1<<30
while o<mn and o<end: p=0x10000+w(o); ptr.append(p); mn=min(mn,p) if base<p<end else mn; o+=2
print('pointers',len(ptr)); T={}
for s,p in enumerate(ptr):
    if not base<p<end: continue
    while p<end and r[p]!=0xff:
        x,y,ww,hh,sc=r[p:p+5]; X,Y=w(p+5),w(p+7); d=r[p+9]; b=w(p+10)
        T.setdefault(sc,[]).append((X,Y,d,b)); p+=12
print('scenes with an entrance',len(T)); print(' '.join(f'{s:02x}:{T[s][0][0]:x},{T[s][0][1]:x},{T[s][0][2]:x},{T[s][0][3]:x}' for s in sorted(T))[:900])
json.dump({str(k):v for k,v in T.items()},open(H+'/runs/iog_doors.json','w'))
e=emu('iog'); g=[]; last=None; h={}
seq=[(1100,'start',5)]+[(f,'a',5) for f in range(1240,11000,40)]
for f,b,n in seq:
    for k in range(n): h.setdefault(f+k,set()).add(BUTTONS[b])
for f in range(11000):
    e.held=h.get(f,set()); e.run()
    if f%10==0:
        m=e.wram(); k=m[0x644]|m[0x645]<<8
        if k!=last: print(f,'scene %x'%k,'hp',m[0xace],'pos',m[0x9a2]|m[0x9a3]<<8,m[0x9a4]|m[0x9a5]<<8,'actor',hex(m[0x9aa]|m[0x9ab]<<8)); last=k
    if f%370==369: g.append(rfb(e)[::2,::2].copy())
sheet([g[i:i+10] for i in range(0,len(g),10)],OUT+'iogng.png')
