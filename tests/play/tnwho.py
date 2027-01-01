"""Terranigma: who stands on which map, and where in the program do they live? Every town map entered by the game's change of maps; for each figure the address of its script.
tnwho.py FROM TO [...]   (hex map numbers; result run/tn_who.json: map -> [[x, y, script], ...]; for the marks that a talk sets, see tnflags.py)"""
import sys,os,json,shutil
ARG=[int(x,16) for x in sys.argv[1:]]; sys.argv=['tnplay.py']
import tnplay as G0
from play import *
from tn import *
OUT=f'{H}/play/run/tn_who.json'; B=json.load(open(OUT)) if os.path.exists(OUT) else {}; SRC=f'{H}/play/run/t_full_port/st/'; DOORS=json.load(open(H+'/runs/tn_doors.json'))
p=Play('tn','tnwho',god=True); s=G0.s=TN(p); G0.p=p; os.makedirs(p.d+'/st',exist_ok=True); p.run('',60); START=next(n for n in ('leg_goblet','leg_pond','leg_japan','leg_hole') if os.path.exists(SRC+n+'.json')); le=lambda v:bytes((v&255,v>>8&255))
for e in ('.sav','.json'): shutil.copy(SRC+START+e,p.d+'/st/x'+e)
for a,b in zip(ARG[::2],ARG[1::2]):
    for m in range(a,b+1):
        if str(m) not in DOORS or '%x'%m in B: continue
        try:
            p.load('x'); p.run('',5); X,Y,ls=DOORS[str(m)][0][:3]
            p.poke(0x65d,b'\x1c\x00'); p.run('',2); p.poke(0x484,b'\0\0'); p.run('',2); p.poke(0x490,bytes(((ls>>4) or (ls&15),0))+le(X)+le(Y)); p.run('',2); p.poke(0x47c,le(m)); p.run('',170)
            if s.map!=m: B['%x'%m]=['went to %x'%s.map]; continue
            B['%x'%m]=[[int(o['t'][0]),int(o['t'][1]),'%06x'%int(o['pc'])] for o in s.objects() if 'pc' in o]
        except Exception as e: B['%x'%m]=[repr(e)[:80]]
        json.dump(B,open(OUT,'w'))
    print('%x-%x'%(a,b),len(B),'maps',flush=True)
p.quit()
