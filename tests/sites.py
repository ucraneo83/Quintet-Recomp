# every comparison with the old picture width (+ sprite border) in the code of the three games
import os,re
H=os.path.expanduser('~/quintet/')
KN={'sb':{0x85de,0x85f3,0x87ed,0x88a6},'iog':{0x3c619,0x3c62c,0x3c8e4,0x3c9c1,0x3c7bd},'tn':{0xecba-3,0xed21-3,0xeea3-3,0xef2e-3,0xefbb-3,0xf048-3,0xeb3e,0xeb49}}
for g,f,lo in (('sb','sb_us.sfc',1),('iog','iog_us.sfc',0),('tn','tn_eu.sfc',0)):
    r=open(H+'roms/'+f,'rb').read(); out=[]
    for m in re.finditer(rb'[\xc9\xe0\xc0](\x00\x01|\x10\x01|\x20\x01|\x08\x01|\x40\x01|\x30\x01)[\x90\xb0\x10\x30]',r):
        o=m.start(); a=(o>>15<<16)|(o&0x7fff)|0x8000 if lo else o; w=r[max(0,o-24):o]
        # x compared after taking the camera away? (SBC of the camera word or of a base in the direct page)
        cam={'sb':(b'\xed\x3a\x03',b'\xe5\x52',b'\x65\x16'),'iog':(b'\xed\x8a\x06',b'\xe5\x1a',b'\x65\x16'),'tn':(b'\xed\x1e\x08',b'\xe5',b'\x65')}[g]
        out.append((a,r[o+1]|r[o+2]<<8,any(c in w for c in cam)))
    print(g,len(out),'sites; with the camera in reach:',[('%06x'%a,'%x'%v,'handled' if a in KN[g] or (a&0xffff) in KN[g] and a<0x10000 else '') for a,v,c in out if c][:60])
