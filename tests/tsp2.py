# how long does "A voice came from above ... I will record all you have accomplished. Is this okay?" take at each speed? (start: hero walks to the statue)
from start import *
import port as pp
pp.EXE=sys.argv[1]; ts=sys.argv[2]; SAV=open(H+'/runs/norm_new.sav','rb').read(); CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
import tour
o=['turbo on','wait 16','loadstate 1','press up 60']; 
for t in range(70,900,10):
    o+=['wait 9' if (t//10)%6 else 'press b 4' ]; 
    if not (t//10)%6: o+=['wait 5']
    o+=[f'dump t{t:04d}']
o+=['quit']; rc,out,t,d=pp.port('tsp'+ts,'\n'.join(o)+'\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':tour.setini(0,0).replace('textspeed=0','textspeed='+ts)},timeout=100)
P=sorted(glob.glob(d+'/dump/t*.vram.bin')); first=None; L=[]
for p in P:
    v=np.fromfile(p,np.uint16); r=json.load(open(p.replace('.vram.bin','.regs.json'))); b=(r['bgsc'][2]&0xfc)<<8; m=v[b+16*32:b+28*32]; L.append(int((m!=np.bincount(m).argmax()).sum()))
f=[int(os.path.basename(p)[1:5]) for p in P]; box=[t for t,n in zip(f,L) if n>60]; 
print('speed',ts,'exit',rc,'box from',box[:1],'text cells over time',L[:44])
