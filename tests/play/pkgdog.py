# a finished Steam Deck package: a state inside the dog's locked conversation (from dogwalk.py), one button of a simulated controller. usage: pkgdog.py <folder with the program> <0 = B, 1 = A> <option>
import os,sys,shutil,subprocess,numpy as np
from PIL import Image
H=os.path.expanduser('~/quintet'); src,btn,opt=sys.argv[1:4]; d=f'{H}/runs/pkgdog'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(src,d+'/app',symlinks=True); os.makedirs(d+'/app/saves',exist_ok=True); os.makedirs(d+'/dump')
shutil.copy(f'{H}/play/run/walk_start/locked.sav',d+'/app/saves/save3.sav'); open(d+'/app/sb_menu.ini','w').write(f'aspect=1\nswapab={opt}\n')
N=9; open(d+'/s.txt','w').write('wait 20\nloadstate 3\nwait 120\ndump p0\n'+''.join(f'wait 78\ndump p{k}\n' for k in range(1,N+1))+'quit\n')
e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=d,SNESRECOMP_DUMP_DIR=d+'/dump',LD_PRELOAD=f'{H}/tools/vpad.so:{H}/tools/vseq.so',VSEQ=','.join(f'{t}:{btn}' for t in range(3300,3300+N*1300,1300))); e.pop('DISPLAY',None)
r=subprocess.run([d+'/app/SoulBlazerSNESRecomp','--no-launcher','--rom',H+'/roms/sb_us.sfc','--script',d+'/s.txt'],cwd=d+'/app',env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=80)
P=[np.fromfile(f'{d}/dump/p{k}.fb.bgrx',np.uint8).reshape(-1,256,4)[:,:,2::-1] for k in range(N+1)]; w=lambda k,a:int(np.fromfile(f'{d}/dump/p{k}.wram.bin',np.uint8)[a:a+2].view(np.uint16)[0])
o=Image.new('RGB',(5*258,2*226))
for k,x in enumerate(P): o.paste(Image.fromarray(np.ascontiguousarray(x)),(k%5*258,k//5*226))
o.save(os.environ.get('QUINTET_WORK','/tmp/quintet-work')+f'/an/pkgdog_{btn}{opt}.png'); print('button','BA'[int(btn)],'option',opt,'exit',r.returncode,'| lock at the start %04x, at the end %04x'%(w(0,0x326),w(N,0x326)),'->','goes on' if w(N,0x326)==0 else 'STUCK',flush=True)
