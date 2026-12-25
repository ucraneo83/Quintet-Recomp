# Terranigma: 4:3 chosen in the menu against the widescreen mod switched off in the launcher
from qt import *
f=seed('tn'); st='format_version = 1\n\n[[package]]\nid = "terranigma.widescreen"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "terranigma.widescreen"\nid = "widescreen"\nenabled = false\n'
L=LOAD%200
def go(j): t,fl,en=j; rc,d,o=run('tn',t,L,files=dict(f,**fl),env=en,gl=0); return d,o
R=dict(zip(('menu','off','wide'),map(go,[('m43',{},{'QM_OPEN':'60','QM_SCRIPT':'DAR'}),('moff',{'mods/preloaded/state.toml':st},{}),('mwide',{},{})])))
g=lambda k,x:np.fromfile(glob.glob(R[k][0]+'/dump/'+x)[0],np.uint8)
print('files',{k:sorted(os.path.basename(x) for x in glob.glob(R[k][0]+'/dump/a.*')) for k in R})
for k in ('off','wide'): print('menu 4:3 against',k,'picture bytes',int((g('menu','a.fb.bgrx')!=g(k,'a.fb.bgrx')).sum()),'memory bytes',int((g('menu','a.wram.bin')!=g(k,'a.wram.bin')).sum()))
