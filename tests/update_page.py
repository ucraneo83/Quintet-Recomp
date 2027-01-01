"""The page UPDATE of the start screen against a pretend GitHub, with pictures: there is one (taken, goes on as the new program), none, no connection, broken off; Deck, phone sideways and upright.
python3 update_page.py OUT_DIR     (WSL, no window; half a minute)"""
import sys,os,glob,re; sys.argv,O=[sys.argv[0]],os.path.abspath(sys.argv[1])
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'update.py')).read(); src=src[:src.index('with ThreadPoolExecutor(2)')]+src[src.index('def pack('):src.index('def tree(')]
src=re.sub(r"^new=.*\n",'',src,flags=re.M).replace("GOOD={'Game':new,",'GOOD={'); exec(src)
from PIL import Image
shutil.rmtree(O,ignore_errors=True); os.makedirs(O); H=os.path.expanduser('~/quintet'); N=H+'/tnrecomp/snesrecomp/runner/src'; inc=[f'-I{R}/shared',f'-I{N}',f'-I{N}/desktop']+[f'-I{os.path.dirname(x)}' for x in glob.glob(H+'/tnrecomp/snesrecomp/runner/**/host_api.h',recursive=True)]
open(O+'/stub.c','w').write('#include <stdint.h>\n#include "keep_place.h"\nvoid KeepPlace_Game(uint32_t c,const char*v){(void)c;(void)v;}\nint KeepPlace_There(void){return GOON;}\nvoid KeepPlace_Take(int t){(void)t;}\nint Qm_TouchScreen(void){return 0;}\n')
def exe(a):
    out,own,goon=a; u=open(R+'/tests/start_unit.c').read().replace('"1.3.0"',f'"{own}"').replace('int main(int c, char **v) {',f'const char kV[]="\\0" "{own}";\nint main(int c, char **v) {{ printf("RUNNING %s\\n",kV+1); fflush(stdout); if (c < 2) return 0;'); open(out+'.c','w').write(u)
    r=sh('gcc','-O1','-g','-w','-fsanitize=address,undefined','-DROM_ZIP_CRC=0x974523FFu','-DSNESRECOMP_SDL3=0',f'-DGOON={goon}',*inc,*sh('sdl2-config','--cflags').stdout.split(),out+'.c',R+'/shared/start_screen.c',R+'/shared/update.c',R+'/shared/save_files.c',N+'/snes_overlay_draw.c',O+'/stub.c','-o',out,*sh('sdl2-config','--libs').stdout.split()); assert not r.returncode,r.stderr[-1500:]
with ThreadPoolExecutor(3) as e: list(e.map(exe,[(O+'/old','1.3.0',0),(O+'/oldg','1.3.0',1),(O+'/new','1.4.0',0)]))
GOOD['Game']=open(O+'/new','rb').read(); rom=H+'/roms/tn_eu.sfc'; NEWS='<!-- update: UPDATE FROM THE START SCREEN | NO SLOWDOWN | MORE THINGS -->'
w='.'*14; D='DDD'
# with a ROM the mark is on PLAY: three lines down is CHECK FOR UPDATE
CASES=[('deck_there','old','1280x800',0,D+'s'+'A'+w+'s'+'B'+'s',dict(body=NEWS)),('deck_take','old','1280x800',0,D+'A'+w+'A'+'.....s'+'.'*60+'sA'+w,dict(body=NEWS,slow=60000)),('deck_latest','old','1280x800',0,D+'A'+w+'sA.s',dict(tag='v1.3.0')),('deck_none','old','1280x800',0,D+'A'+w+w+'s',None),
 ('deck_broken','old','1280x800',0,D+'A'+w+'A'+w+w+'sDA.s',dict(cut=50000)),('deck_goon','oldg','1280x800',0,'s'+D+'D'+'s',dict()),('phone_side','old','2340x1080',1,'s'+D+'A'+w+'s',dict(body=NEWS)),('phone_up','old','1080x2340',1,'s'+D+'A'+w+'s',dict(body=NEWS))]
def go(a):
    n,ex,size,touch,script,k=a; d=f'{O}/{n}'; os.makedirs(d); shutil.copy(f'{O}/{ex}',d+'/Game'); v,seen=start(n,**k) if k is not None else (None,[]); port=v.server_address[1] if v else 1
    e=dict(os.environ,HOME=d,SDL_VIDEODRIVER='dummy',START_SCRIPT=script+'..',START_SHOTS=d,START_SIZE=size,UPDATE_TEST_SERVER=f'http://127.0.0.1:{port}',ASAN_OPTIONS='detect_leaks=0'); e.update({'START_TOUCH':'1'} if touch else {})
    r=subprocess.run([d+'/Game','0',rom],cwd=d,env=e,capture_output=True,text=True,timeout=60); v and v.shutdown(); good='ERROR' not in r.stderr and 'runtime error' not in r.stderr
    if n=='deck_take': good=good and r.stdout.count('RUNNING')==2 and 'RUNNING 1.4.0' in r.stdout
    print('ok  ' if good else 'BAD ',n,r.stdout.replace('\n',' | ')[:150],'' if good else r.stderr[-900:]); return good
with ThreadPoolExecutor(3) as e: bad=list(e.map(go,CASES)).count(False)
L=[(n,f) for n,*_ in CASES for f in sorted(glob.glob(f'{O}/{n}/start_*.ppm'))]; S=Image.new('RGB',(4*480,((len(L)+3)//4)*310),(90,0,90))
for k,(n,f) in enumerate(L): i=Image.open(f); i.thumbnail((470,300)); S.paste(i,(k%4*480,k//4*310))
S.save(O+'/sheet.png'); print(len(L),'pictures, faults:',bad); sys.exit(bad>0)
