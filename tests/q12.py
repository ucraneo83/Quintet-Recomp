import sys,os,collections
H=os.path.expanduser('~/quintet'); K=[];C=[];last=None;fr=0;end=0;n=0
for l in open(f'{H}/runs/{sys.argv[1]}/log.txt',errors='replace'):
    if not l.startswith('[pl]'): continue
    f=l.split(); n+=1
    if len(f)<4: continue
    try:
        if f[1] in('SE','SD'):
            if len(f)<5: continue
            end=int(f[3])/1024000
            if f[1]=='SE' and f[4]=='4C' and int(f[2],16): K.append(end)
        elif f[1].startswith('C') and len(f)>=4: C.append((l.strip(),end))
    except ValueError: pass
print('lines',n,'sound clock end %.1f'%end); a=125
print('notes per second from',a,[sum(1 for x in K if s<=x<s+1) for s in range(a,int(end)+1)])
w=[c for c in C if ' CW' in c[0] or c[0].split()[1].startswith('CW')]; print('game writes after the save question:'); prev=None
for c,t in w:
    if t<a+13: continue
    k=c.split()[1:3]
    if k!=prev: print('%.2f'%t,c)
    prev=k
    if len(k)>40: break
