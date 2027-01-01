"""Terranigma: when did the recorded playthrough set the marks by which the towns grow (and any others)?   python3 tnflags.py [mark ...]     (hex; reads the saved states' work memory, plays nothing but loads them)"""
import sys,glob,os,json
W=[int(x,16) for x in sys.argv[1:]] or [0x78,0x79,0x404,0x405,0x407,0xeb,0xec,0x415,0x416]; sys.argv=['x']
from play import *
SRC=f'{H}/play/run/t_full_port/st/'; L=[os.path.basename(f)[:-5] for f in sorted(glob.glob(SRC+'leg_*.json'),key=os.path.getmtime)]
p=Play('tn','tnflags',god=True); p.run('',30); os.makedirs(p.d+'/st',exist_ok=True); was={}; rows=[]
def at(n):
    for e in ('.sav','.json'): shutil.copy(SRC+n+e,p.d+'/st/x'+e)
    p.load('x'); return bytes(p.ram[0x6c0:0x6c0+0x100]),p.w(0x47e)
# each mark: halving, as marks stay once set; the end first
end,_=at(L[-1]); print(len(L),'saved points; at the end',L[-1])
for n in W:
    on=lambda r: r[n>>3]>>(n&7)&1
    if not on(end): print('mark %03x: never set'%n); continue
    a,b=0,len(L)-1
    while a<b:
        m=(a+b)//2; r,_=at(L[m])
        if on(r): b=m
        else: a=m+1
    r,mp=at(L[b]); print('mark %03x: set at %s (map %03x), stage %d of %d'%(n,L[b],mp,b,len(L)))
p.quit()
