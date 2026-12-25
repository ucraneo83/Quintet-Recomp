# Soul Blazer with a music pack whose every track is a tone of its own pitch (300 Hz + 15 Hz * track number):
# which track sounds when?  usage: msut2.py <program> <tag> rest|boss|title
import sys,os,struct,glob,numpy as np
from vic3 import *
exe,tag,what=os.path.expanduser(sys.argv[1]),sys.argv[2],sys.argv[3]; pp.EXE=exe
t=np.arange(44100)/44100
def pcm(n): s=(np.sin(2*np.pi*(300+15*n)*t)*12000).astype('<i2'); return b'MSU1'+struct.pack('<I',0)+np.repeat(s,2).tobytes()
files={f'msu1/sb_msu1-{n}.pcm':pcm(n) for n in range(256)}; A='/tmp/quintet-work/'
if what=='rest': scr=open(A+'t10/rest.txt').read(); files['config.ini']=open(A+'t10/sbcfg.ini').read()
elif what=='title': scr='wait 1500\nquit\n'
else:
    nm='Solid Arm'; n,s,x,y=B[nm]; o=['turbo on','wait 16','loadstate 1','wait 20','poke 1b88 28002800','poke 37c '+le(x)+le(y)+'00','wait 3','poke 318 %02x%02x'%(s,n),'turbo off','wait 420']; a=MAIN[nm]
    o+=[f'poke {a+0x36:x} 00',f'poke {a+0x25:x} 00',f'poke {a+0x18:x} 10aa',f'poke {a+0x14:x} 0000',f'poke {a+0x16:x} 0004']; c=0
    for f in range(500,1700,40):
        o+=[f'wait {f-c}','press b 4']; c=f+5
        if f%200==100: o.append(f'dump v{f:05d}')
    scr='\n'.join(o+['quit'])+'\n'; files['saves/save1.sav']=open(H+'/runs/norm_new.sav','rb').read(); files['config.ini']=CFG
rc,out,tm,d=pp.port(f'msu2_{tag}_{what}',scr,env={'SDL_AUDIODRIVER':'disk','SDL_DISKAUDIOFILE':'@/audio.raw'},files=files,timeout=570)
a=np.fromfile(d+'/audio.raw','<i2')[::2].astype(float); n=8000; S=[]
for k in range(len(a)//n):
    w=a[k*n:(k+1)*n]; f=np.abs(np.fft.rfft(w*np.hanning(n))); p=int(f[70:1100].argmax())+70; loud=int(np.sqrt((w**2).mean())); pure=f[p-2:p+3].sum()/max(f.sum(),1)
    S.append('--' if loud<150 else '%02x'%round((p*4-300)/15) if pure>.5 else '??')
runs=[]
for x in S:
    if runs and runs[-1][0]==x: runs[-1][1]+=1
    else: runs.append([x,1])
songs=[]
for p in sorted(glob.glob(d+'/dump/*.wram.bin'),key=os.path.getmtime):
    m=np.fromfile(p,np.uint8); v='%02x'%m[0x2a]
    if not songs or songs[-1]!=v: songs.append(v)
print(tag,what,'exit',rc,round(tm),'s | sound in quarter seconds (track, how long):',' '.join(f'{x}x{c}' for x,c in runs if c>1 or x!='??'),'| song numbers the game asked for:',songs,flush=True)
for f in glob.glob(d+'/app/msu1/*.pcm'): os.remove(f)
