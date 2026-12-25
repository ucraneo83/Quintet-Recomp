# Soul Blazer: reach the "Rest well" screen, save a state there, load it, press a button: does the game go back to the title?
import sys,os,numpy as np
import port as pp
exe,tag=os.path.expanduser(sys.argv[1]),sys.argv[2]; pp.EXE=exe; A='/tmp/quintet-work/'
L=open(A+'t10/rest.txt').read().split('\n'); i=L.index('dump tune'); scr='\n'.join(L[:i+1]+['savestate 2','wait 30','loadstate 2','wait 60','dump loaded','press start 5','wait 500','dump after','quit'])+'\n'
rc,out,tm,d=pp.port('restst_'+tag,scr,files={'config.ini':open(A+'t10/sbcfg.ini').read()},timeout=280)
def at(n):
    m=np.fromfile(f'{d}/dump/{n}.wram.bin',np.uint8); rest=any(m[a+0x36]==0 and 0xF74E<=(int(m[a+0x18])|int(m[a+0x19])<<8)<0xF764 for a in range(0x800,0x1c00,0x40)); return 'map %d,%d%s'%(m[0x314],m[0x316],', on the rest screen' if rest else '')
print(tag,'exit',rc,round(tm),'| at the screen:',at('tune'),'| after loading the state:',at('loaded'),'| after a button:',at('after'))
