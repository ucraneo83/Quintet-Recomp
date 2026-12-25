import glob,os,numpy as np
H=os.path.expanduser('~/quintet/runs/')
def hist(pat):
    h=np.zeros(24,int); n=0
    for p in glob.glob(H+pat):
        o=np.fromfile(p,np.uint8); n+=1; seen=set()
        if o.size<544: continue
        for i in range(128):
            y=int(o[4*i+1]); hi=int(o[512+i//4])>>(2*(i%4))&3; x=int(o[4*i])|(hi&1)<<8; x=x-512 if x>=400 else x
            if 40<=y<200 and -64<=x<320: h[(x+64)//16]+=1
    return n,h
for g,pat in (('Gaia','goam_*/dump/*.oam.bin'),('Terranigma','tnw_new_g*/dump/*.oam.bin')):
    n,h=hist(pat); print(g,n,'dumps; sprites per 16 columns from -64:',h.tolist())
