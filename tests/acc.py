from tour import *
k=int(sys.argv[1]); K=8
M=SP[k::K]; ev,tags,end=events(M); name=f't{k}'; d=f'{H}/runs/{name}'
sv=H+'/runs/base/app/saves/'
if not os.path.exists(f'{d}/done'):
    rc,o,t,d=port(name,'turbo on\nloadstate 1\n'+script(ev,2)+'quit\n',files={'saves/save1.sav':open(sv+'save1.sav','rb').read(),'sb_menu.ini':setini(0,1)},timeout=400)
    open(d+'/done','w').write(json.dumps([rc,t,end]))
e=Retro(CORE,ROM,H+f'/runs/s9x'); e.run(3); e.load_state(H+'/runs/base.st')
P={x[0]:x for x in ev if x[1]=='poke'}; I={}
for x in ev:
    if x[1]=='press':
        for f in range(x[0],x[0]+x[3]): I[f]={BUTTONS[b] for b in x[2].split('+')}
D={x[0]:x[2] for x in ev if x[1]=='dump'}; near={}
for f,t in D.items():
    for j in range(-5,6): near[f+j]=(f,t)
best={}; port_={}
for f in range(end+6):
    if f in near:
        g,t=near[f]
        if t not in port_ and os.path.exists(f'{d}/dump/{t}.wram.bin'): port_={t:(np.fromfile(f'{d}/dump/{t}.wram.bin',np.uint8),pfb(d,t).copy())}
        if t in port_:
            w,a=port_[t]; m=np.frombuffer(e.wram(),np.uint8); im=rfb(e); dm=int((m!=w).sum()); px=float((np.abs((a&0xf8).astype(int)-(im&0xf8)).max(2)>8).mean()*100)
            b=best.setdefault(t,dict(tag=t,mem=1<<30,px=1e9))
            if dm<b['mem']: b.update(mem=dm,moff=f-g,maps=[int(w[0x1c6a]),int(m[0x1c6a])],pos=[int(w[0x378]),int(w[0x37a]),int(m[0x378]),int(m[0x37a])])
            if px<b['px']: b.update(px=px,poff=f-g); np.savez_compressed(f'{H}/runs/cmp_{t}.npz',a=a,b=im)
    if f in P: e.poke(P[f][2],bytes.fromhex(P[f][3]))
    e.held=I.get(f,set()); e.run()
json.dump(dict(run=json.load(open(d+'/done')),want=tags,res=list(best.values())),open(f'{H}/runs/acc{k}.json','w'))
