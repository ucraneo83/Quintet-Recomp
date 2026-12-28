# the lettering of the stumps: talks to everybody on GreenWood's map and keeps a picture of the first page. usage: stump.py emu|port
import sys; W=sys.argv[1]; os_=__import__('os'); os_.environ['RUN']='stump_'+W; sys.argv=['sbplay.py',W,'x']
import shutil
src=open('sbplay.py').read().split('if __name__')[0].replace("fresh=first is None)","fresh=True,files={'sb_menu.ini':'aspect=1\\nswapab=0\\n'})"); exec(src)
os.makedirs(p.d+'/st',exist_ok=True)
for x in ('.sav','.json'): shutil.copy(f"{H}/play/run/full_{W}/st/leg_wood2{x}",p.d+'/st/')
p.load('leg_wood2'); s.settle(); print(s.info(),hex(s.mid),{hex(k):v for k,v in s.people().items()})
ims=[]; names=[]
def pages(k):
    P=s.people()
    if k not in P: return
    r=s.reachto(P[k])
    if r!='ok': return r
    for _ in range(3):
        s.face(s.people()[k]); p.tap('b',5,30)
        if s.boxed(): break
    if not s.boxed(): return 'silent'
    p.run('',90); im=p.pic(); x=(im.shape[1]-256)//2; ims.append(im[100:215,x:x+256]); names.append((hex(k),P[k],''.join('%04x '%v for v in p.vram[0x5800+17*32+5:0x5800+17*32+13]))); s.text()
s.explore([0x15,0x16],sweep=False,stop=lambda:s.mid==0x15)
T=[(hex(o['pc']),(o['x']//16,o['y']//16-1)) for o in s.objs() if 0x3c800<=o['pc']&0x3ffff<0x3cb00 or 0x3be00<=o['pc']&0x3ffff<0x3bf40 or 0x3c340<=o['pc']&0x3ffff<0x3c560]
print(T)
for pc,t in T:
    r=s.reachto(t)
    if r=='ok':
        for _ in range(3):
            s.face(t); p.tap('b',5,40)
            if s.boxed(): break
        for _ in range(3):
            if not s.boxed(): break
            p.run('',110); im=p.pic(); x=(im.shape[1]-256)//2; ims.append(im[100:215,x:x+256]); names.append((pc,t,''.join('%04x '%v for v in p.vram[0x5800+17*32+5:0x5800+17*32+13]))); p.tap('b',5,25)
        s.text()
    print(pc,t,r,flush=True)
    if len(ims)>=12: break
print('\n'.join(map(str,names))); sheet(ims,A+f'stump_{W}.png',3,1)
np.save(p.d+'/font.npy',p.vram[0x4000:0x6000].copy()); p.quit()
