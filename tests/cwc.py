import glob,os,numpy as np
L=os.path.expanduser("~/quintet/runs/cul2new_5/dump/"); O=os.path.expanduser("~/quintet/runs/cul2old_5/dump/"); n=same=mem=sw=sl=so=0
def side(o): return sum(1 for i in range(128) if 40<=o[4*i+1]<200 and (int(o[512+i//4])>>(2*(i%4)))&1 and int(o[4*i])<240)
for p in sorted(glob.glob("cw/run/dump/*.oam.bin")):
    f=os.path.basename(p)
    if not os.path.exists(L+f): continue
    a,b=np.fromfile(p,np.uint8),np.fromfile(L+f,np.uint8); n+=1; same+=(a==b).all(); sw+=side(a); sl+=side(b); so+=side(np.fromfile(O+f,np.uint8))
print("moments",n,"sprite table same on both",same,"| side sprites: windows",sw,"linux",sl,"released build 8",so)
