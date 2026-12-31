# makes a test copy of a port with the player hook and builds it. usage: mkplay.py sb|iog|tn ...      (VARIANT=_name: beside the usual copy, play/<game>_name)
import os,sys,re,shutil,subprocess
H=os.path.expanduser('~/quintet'); S={'sb':'soulblazerecomp','iog':'babel','tn':'tnrecomp'}; HERE=os.path.dirname(os.path.abspath(__file__))
for g in sys.argv[1:]:
    s=f'{H}/{S[g]}'; d=f'{H}/play/{g}'+os.environ.get('VARIANT',''); os.makedirs(d,exist_ok=True)
    subprocess.run(['rsync','-a','--delete','--exclude=/build*','--exclude=/b','--exclude=.git',s+'/',d+'/'],check=True)
    f=f'{d}/snesrecomp/runner/src/desktop/host_main.c'; t=open(f).read()
    k=open(HERE+'/player_hook.inc').read()
    if 'g_script_controllers' not in t: k=k.replace('  g_script_controllers |= 1u;\n','')
    open(os.path.dirname(f)+'/player_hook.inc','w').write(k)
    t,n=re.subn(r'\nstatic uint32 TickScript\(void\) \{\n','\n#include "player_hook.inc"\nstatic uint32 TickScript(void) {\n  if (PlayerOn()) return PlayerTick();\n',t); assert n==1
    # the player's buttons go in where the pad's do, before the game's own button options (A/B swap in texts)
    x='    inputs |= TickScript();\n'; assert t.count(x)==1; y='    if (game->extra_inputs) {\n'
    if y in t: t=t.replace(x,''); assert t.count(y)==1; t=t.replace(y,x+y)
    # padmap.py: what the program hands to the game, picture by picture
    x=re.search(r'      const uint32 word = [^;]*;\n',t).group(0); t=t.replace(x,x+'      { static FILE *w; static int q; if (!q) { q = 1; const char *e = getenv("PLAY_WORDS"); if (e) w = fopen(e, "w"); } if (w) { fprintf(w, "%x\\n", (unsigned)(word & 0xfff)); fflush(w); } }\n')
    # Gaia decides about drawing after the player's turn: fast running shows every 16th picture only, but one that was asked for must be drawn
    if g=='iog': x='(!g_script_entries && g_turbo && '; assert t.count(x)==1; t=t.replace(x,'(!g_script_entries && !g_pl_shot && g_turbo && ')
    open(f,'w').write(t)
    c=[l.strip().split('=',1) for l in open(f'{s}/build-rc/CMakeCache.txt') if re.match(r'(CMAKE_BUILD_TYPE|CMAKE_C_FLAGS|CMAKE_CXX_FLAGS|SNESRECOMP_\w+|CMAKE_EXE_LINKER_FLAGS|CMAKE_PREFIX_PATH|SDL2_DIR|CMAKE_TOOLCHAIN_FILE):',l)]
    a=[f'-D{k}={v.replace(s+"/",d+"/")}' for k,v in c if 'INTERNAL' not in k and 'STATIC' not in k and v]
    e=dict(os.environ)
    r=subprocess.run(['bash','-c','. ~/quintet/env.sh; exec "$@"','x','cmake','-S',d,'-B',d+'/b','-G','Ninja',*a],capture_output=True,text=True); open(d+'/cfg.log','w').write(r.stdout+r.stderr); print(g,'cfg',r.returncode)
    r=subprocess.run(['bash','-c','. ~/quintet/env.sh; exec nice -n 19 cmake --build "$1" -j1','x',d+'/b'],capture_output=True,text=True); open(d+'/bld.log','w').write(r.stdout+r.stderr); print(g,'build',r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if 'error' in l][:8])
