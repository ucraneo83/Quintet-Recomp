# Illusion of Gaia tables, read from the player's own ROM (HiROM: file offset = bank<<16 | address)
import os
R=open(os.path.expanduser('~/quintet/roms/iog_us.sfc'),'rb').read()
w=lambda a:R[a]|R[a+1]<<8
def warps():
    o={}
    for s in range(256):
        p=w(0x18234+2*s); a=0x10000|p; L=[]
        if not 0x8234<=p<0xa95e: continue
        while R[a]!=0xff and len(L)<40:
            r=R[a:a+12]; L.append(tuple(r)); a+=12
        o[s]=L
    return o
def chests():
    o={}
    for s in range(255):
        p=w(0x1ada8+2*s); a=0x10000|p; L=[]
        if not 0xada8<=p<0xb086: continue
        while not R[a]&0x80 and len(L)<20: L.append(tuple(R[a:a+4])); a+=4
        if L: o[s]=L
    return o
if __name__=='__main__':
    print(R[0x18234:0x18234+64].hex()); a=w(0x18234+2); print(hex(a),R[0x10000|a:(0x10000|a)+140].hex())
    print(R[0x1ada8:0x1ada8+40].hex()); print(chests())
