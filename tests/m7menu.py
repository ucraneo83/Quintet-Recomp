# HD MODE 7 switched off in the menu during the sea scene: does the picture become the plain one?
from qt import *
s='turbo on\nwait 5200\nquit\n'; c=CFG%('OpenGL','opengl')+'[Graphics]\nEnhancedMode7 = 1\n'
go=lambda j:run('iog','m7m'+j[0],s,env=dict({'VGRAB':'1' if 0 else '60'},**j[1]),cfg=j[2],timeout=300)[1]
eq=lambda a:round(float((a[:,1:]==a[:,:-1]).all(2).mean()),3)
with T(3) as p: R=list(p.map(go,[('on',{},c),('off',{},c.replace('EnhancedMode7 = 1','EnhancedMode7 = 0')),('menu',{'QM_OPEN':'4700','QM_SCRIPT':'DDDDADDDDDR'},c)]))
for n,d in zip(('HD on','HD off','switched off in the menu'),R): F=sorted(glob.glob(d+'/win/*.ppm')); print(n,'equal neighbours early and late in the sea scene',[eq(np.asarray(Image.open(F[k]))) for k in (-9,-1)],conf(d,'EnhancedMode7'))
