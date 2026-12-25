# the stick's dead zone in the real launcher with a simulated controller: old builds must fail, new ones pass
from dz1 import *
import numpy as np
from PIL import Image
GUID='ff00a96bde280000ff11000000007601'; C='DpadUp, DpadDown, DpadLeft, DpadRight, Back, Start, B, A, Y, X, Lb, Rb'
NEW=lambda g:f'{H}/{G[g][0]}/build-rc/{G[g][1]}'; OLD=lambda g:H+'/old/'+{'sb':'sb_rc11','iog':'iog_rc9','tn':'tn_rc9'}[g]
base='[GamepadMap]\nEnableGamepad1 = true\nGamepadDeadzone = %d\nControls = '+C+'\n'; prof=f'\n[Controller.{GUID}]\nControls = {C}\n'
def val(png,g):   # the blue handle's place inside the slider, as percent of 0..50
    a=np.asarray(Image.open(png).convert('RGB')).astype(int); x0,y=(182,267) if g=='sb' else (131,238); s=a[y-13:y+13,x0:x0+241]; m=(s[:,:,2]>170)&(s[:,:,0]<100)&(s[:,:,2]-s[:,:,0]>90)
    c=np.nonzero(m.sum(0)>8)[0]; return round((c.min()+c.max())/2/240*50,1) if len(c) else None
def one(j):
    g,v,c=j; exe=(OLD if v=='old' else NEW)(g); d=D[j]; app=d+'/app/config.ini'
    if c=='profile10': open(app,'w').write(base%8192+prof+'Deadzone = 10\n')
    if c=='chosen10': open(app,'w').write(base%8192+prof+'Deadzone = 10\nDeadzoneSet = 1\n')
    if c=='profile20': open(app,'w').write(base%8192+prof+'Deadzone = 20\n')
    if c=='rewrite': open(app,'w').write(base%3277)
    if c=='slider':
        open(app,'w').write(base%8192); x,y=(326,267) if g=='sb' else (275,238)
        run(d,g,None,f'wait:40;view:controller;wait:20;click:{x},{y};wait:20;shot:{d}/set.png;quit',1)
    r=run(d,g,None,shot(d,'p'),2); return j,r[0],val(d+'/p.png',g) if os.path.exists(d+'/p.png') else 'no picture',val(d+'/set.png',g) if os.path.exists(d+'/set.png') else ''
if __name__=='__main__':
    CS=['profile10','chosen10','profile20','rewrite','slider']; J=[(g,v,c) for g in G for v in ('old','new') for c in CS]; D={}
    for j in J: D[j]=mk('dz3_%s_%s'%j[1:],j[0]); shutil.copy((OLD if j[1]=='old' else NEW)(j[0]),D[j]+'/app/'+G[j[0]][1])
    with T(5) as p: R={r[0]:r[1:] for r in p.map(one,J)}
    for j in J: print(*j,R[j],[l for l in dzs(D[j]) if l.startswith('Deadzone') or l.startswith('GamepadD')],re.findall(r'SourceP1 = \d',open(D[j]+'/app/config.ini').read()))
    o=Image.new('RGB',(5*330,6*110))
    for i,j in enumerate(J):
        f=D[j]+'/p.png'
        if os.path.exists(f): o.paste(Image.open(f).convert('RGB').crop((20,170,350,280) if j[0]=='sb' else (20,170,350,280)),(i%5*330,i//5*110))
    o.save('/tmp/quintet-work/an/dz3.png')
