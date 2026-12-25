import sys; sys.argv=['x','~/x',sys.argv[1],'2']; 
exec(open('/tmp/quintet-work/an/cul2.py').read().split('rc,out,t,d=')[0].replace('exe=os.path','exe=os.path'))
W=lambda m,a:int(m[a])|int(m[a+1])<<8
S=lambda v:v-65536 if v>32767 else v
d=H+'/runs/cul2'+tag
import re
for t in ('2_1_1160_520','2_2_200_520','2_2_520_520','2_2_840_840','3_2_1160_200','2_1_200_520'):
  for k in (0,3):
    m=np.fromfile(f'{d}/dump/{t}_{k}.wram.bin',np.uint8); r=json.load(open(f'{d}/dump/{t}_{k}.regs.json')); cam,cy=S(W(m,0x33a)),S(W(m,0x33c)); q=W(m,0x6a8); n=0; L=[]
    print(t,k,'cam',cam,cy,'mapw',W(m,0x342),'tm %x bright %s'%(r['tm'],r.get('inidisp')),'scroll',r['hscroll'][:2])
    act=[]
    while q and n<80:
        n+=1; x,y=S(W(m,q))-cam,S(W(m,q+2))-cy; act.append(q)
        if (-110<x<0 or 250<x<370) and 0<y<224: L.append(('%x'%q,x,y,'f %04x g %04x blink %04x spr %02x:%04x'%(W(m,q+0x16),W(m,q+0x1a),W(m,q+0x26),m[q+0x24],W(m,q+0x28)),'listed' if any(W(m,0x1900+2*i)==q for i in range(80)) else ''))
        q=W(m,q+0x3c)
    print('  ',L)
