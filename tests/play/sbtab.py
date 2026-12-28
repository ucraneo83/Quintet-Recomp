# Soul Blazer tables, read from the player's own ROM
import os,re
R=open(os.path.expanduser('~/quintet/roms/sb_us.sfc'),'rb').read()
class L: pass
def lairs():
    o=[]
    for i in range(420):
        b=0xba0d+0x20*i; r=R[b:b+32]; l=L(); l.i=i; l.act=r[10]; l.map,l.x,l.y=r[11],r[12],r[13]; l.type=r[16]<<8|r[17]; l.n=r[19]; l.rate=r[20]; l.enemy=r[21]; l.ori=r[23]; l.raw=r; o.append(l)
    return o
if __name__=='__main__':
    for l in lairs()[:60]: print(l.i,'act',l.act,'map',hex(l.map),(l.x,l.y),hex(l.type),'n',l.n,'enemy',hex(l.enemy),l.raw.hex())
    print(R[0xa9de:0xaade].hex()); print(R[0xaade:0xac95].hex())
def doors():
    """map id -> [(x,y,w,h, act,sub, dir, destpx,destpy)]"""
    w=lambda a:R[a]|R[a+1]<<8; o={}
    for i in range(0x7f):
        p=w(0xac96+2*i)
        if not 0xad00<=p<0xba00: continue
        a=p; L=[]
        while R[a]!=0xff and len(L)<40: r=R[a:a+11]; L.append((r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7]|r[8]<<8,r[9]|r[10]<<8)); a+=11
        if L: o[i]=L
    return o
def chests():
    w=lambda a:R[a]|R[a+1]<<8; o={}
    for i in range(0x80):
        p=w(0xa9de+2*i)
        if not 0xaade<=p<0xac95: continue
        a=p; L=[]
        while R[a]!=0xff and len(L)<20: r=R[a:a+6]; L.append((r[0],r[1],r[2],r[3],r[4]|r[5]<<8)); a+=6
        if L: o[i]=L
    return o
