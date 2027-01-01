# the real launcher, off-screen, with a virtual controller attached: picture of its controller page
import os,sys,shutil,subprocess,glob
H=os.path.expanduser('~/quintet'); g,exe,tag=sys.argv[1],os.path.expanduser(sys.argv[2]),sys.argv[3]; bd,ex,rom={'sb':('soulblazerecomp','SoulBlazerSNESRecomp','sb_us.sfc'),'tn':('tnrecomp','TerranigmaSNESRecomp','tn_eu.sfc'),'iog':('babel','GaiaSNESRecomp','iog_us.sfc')}[g]
d=f'{H}/runs/lnch3_{g}_{tag}'; shutil.rmtree(d,ignore_errors=True); b=d+'/app'; os.makedirs(b+'/saves')
for x in ('assets','mods','i18n'):
    if os.path.isdir(f'{H}/{bd}/build-rc/{x}'): shutil.copytree(f'{H}/{bd}/build-rc/{x}',f'{b}/{x}')
shutil.copy(exe,b+'/'+ex)
e=dict(os.environ); e.pop('DISPLAY',None); e.pop('WAYLAND_DISPLAY',None); e.update(SDL_VIDEODRIVER='offscreen',SDL_AUDIODRIVER='dummy',HOME=d,SNESRECOMP_OVERLAY_SELFTEST_PAD='60',LNG_TEST_HIDDEN='1',LNG_SCRIPT=f'wait:40;view:controller;wait:20;shot:{d}/ctl.png;view:settings;wait:10;shot:{d}/set.png;quit')
try: rc=subprocess.run([b+'/'+ex],cwd=b,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT,timeout=40).returncode
except subprocess.TimeoutExpired: rc='TIMEOUT'
L=[l for l in open(d+'/log.txt',errors='replace').read().splitlines() if not l.startswith('[pl]')]
print(g,tag,'exit',rc,'| pictures:',[os.path.basename(x) for x in glob.glob(d+'/*.png')],'| settings:',[l.strip() for f in glob.glob(b+'/*.ini') for l in open(f,errors='replace') if 'eadzone' in l],'| log:',[l[:120] for l in L if 'dbg' in l or 'launcher' in l.lower() or 'irtual' in l][:8])
for x in glob.glob(d+'/*.png'): shutil.copy(x,'/tmp/quintet-work/an/lnch_%s_%s_%s'%(g,tag,os.path.basename(x)))
