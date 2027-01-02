"""The ROM list of the start screen: OTHER DRIVES, UP ONE FOLDER, and a ROM on a pretend memory card (a folder named in a list of mounts, as the Steam Deck writes it).
python3 drives.py OUT_DIR TERRANIGMA_ROM   (WSL; compiles the start screen alone; seconds)"""
import os,subprocess,sys,shutil,glob
H=os.path.expanduser('~/quintet'); R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=os.path.abspath(sys.argv[1]); rom=os.path.abspath(sys.argv[2]); shutil.rmtree(O,ignore_errors=True); os.makedirs(O); N=H+'/tnrecomp/snesrecomp/runner/src'
card=O+'/run/media/deck/My SD Card'; os.makedirs(card+'/Emulation/roms/snes'); shutil.copy(rom,card+'/Emulation/roms/snes/tn.sfc'); home=O+'/home/deck'; os.makedirs(home+'/Downloads'); os.makedirs(home+'/Empty')
open(O+'/mounts','w').write(f'tmpfs /run/media/none tmpfs rw 0 0\n/dev/mmcblk0p1 {card} ext4 rw 0 0\n'.replace('My SD Card','My\\040SD\\040Card')+f'/dev/mmcblk0p1 {card} ext4 rw 0 0\n'.replace('My SD Card','My\\040SD\\040Card')+'/dev/gone /run/media/deck/Gone ext4 rw 0 0\n')
src=open(R+'/shared/start_screen.c',encoding='utf-8').read(); a='strncmp(path, "/run/media/", 11)'; assert src.count(a)==1 and src.count('"/proc/mounts"')==1
open(O+'/start_screen.c','w').write(src.replace(a,f'strncmp(path, "{O}/run/media/", {len(O)+11})').replace('"/proc/mounts"',f'"{O}/mounts"'))
inc=[f'-I{R}/shared',f'-I{N}',f'-I{N}/desktop']+[f'-I{os.path.dirname(x)}' for x in glob.glob(H+'/tnrecomp/snesrecomp/runner/**/host_api.h',recursive=True)]; c=lambda x:subprocess.run(['sdl2-config',x],capture_output=True,text=True).stdout.split()
open(O+'/stub.c','w').write('#include <stdint.h>\n#include "keep_place.h"\nvoid KeepPlace_Game(uint32_t c,const char*v){(void)c;(void)v;}\nint KeepPlace_There(void){return 0;}\nvoid KeepPlace_Take(int t){(void)t;}\nint Qm_TouchScreen(void){return 0;}\n')
b=subprocess.run(['gcc','-O1','-g','-fsanitize=address,undefined','-w','-DROM_ZIP_CRC=0x974523FFu','-DSNESRECOMP_SDL3=0',*inc,*c('--cflags'),O+'/start_screen.c',R+'/shared/save_files.c',N+'/snes_overlay_draw.c',R+'/shared/update.c',R+'/tests/start_unit.c',O+'/stub.c','-o',O+'/u',*c('--libs')],capture_output=True,text=True)
if b.returncode: print(b.stderr[-1500:]); sys.exit(1)
bad=0
def go(name,script,want,start=None,home=home):
    global bad; d=f'{O}/{name}'; os.makedirs(d); e=dict(os.environ,HOME=home,SDL_VIDEODRIVER='dummy',START_SCRIPT=script,START_SHOTS=d,START_SIZE='1280x800',ASAN_OPTIONS='detect_leaks=0')
    r=subprocess.run([O+'/u','0']+([start] if start else []),cwd=d,env=e,capture_output=True,text=True,timeout=40); good=want in r.stdout and 'ERROR' not in r.stderr and 'runtime error' not in r.stderr; bad+=not good; print('ok  ' if good else 'BAD ',name,'|',r.stdout.strip()[:150],r.stderr[-600:] if not good else '')
# CHOOSE ROM is marked when no ROM is there. Without a ROM the list opens with the places: home folder, SD CARD (its name), whole computer. In a folder the mark is on the first
# thing in it, SD CARD / OTHER DRIVES and UP ONE FOLDER are above it
CARD='..A.s'+'DsA'+'sA'+'sA'+'sA'+'sA'+'.sA'
go('card',CARD,f'rom {card}/Emulation/roms/snes/tn.sfc')
go('back','..A.s'+'As'+'UUAs'+'DAs'+'AAAA'+'.sA',f'rom {card}/Emulation/roms/snes/tn.sfc')      # into the home folder, from there by the top line back to the places, then the card
go('up','..A.A'+'DA.s'+'UA.s..',"rom  ")            # the first folder (Downloads) or the next one is empty: UP ONE FOLDER from there
go('whole','..A.DDAs'+'UAs'+'BB..','rom  ')     # the whole computer, from there OTHER DRIVES, back out
go('again','.sA',f'rom {card}/Emulation',start=card+'/Emulation/roms/snes/tn.sfc')
print('faults:',bad); sys.exit(bad>0)
