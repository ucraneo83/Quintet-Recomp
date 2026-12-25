from gw import *
W=lambda m,a:int(m[a])|int(m[a+1])<<8
rows=[]; names=[]
P=places('iog')
for k in range(24):
    for p in P[k::24]:
        for c in 'c':
            t=f'{p[0]:03x}{c}'; d=f'{H}/runs/gw0_{k}'; f=f'{d}/dump/{t}.wram.bin'
            if not os.path.exists(f): continue
            m=np.fromfile(f,np.uint8); a=wide(d,t); lo,hi,cam,sz=W(m,0x6d6),W(m,0x6da),W(m,0x68a),W(m,0x692)
            if a is None: continue
            if (hi<sz and hi-cam-256<26) or (lo>0 and cam-lo<26): rows.append(a); names.append((t,cam,lo,hi,sz))
print(names); 
if rows: sheet([rows[i:i+5] for i in range(0,len(rows),5)],OUT+'lim.png')
