# plays a port from outside, picture by picture (needs a test copy made by mkplay.py)
import os,sys,mmap,struct,subprocess,shutil,json,time
import numpy as np
H=os.path.expanduser('~/quintet')
G={'sb':('SoulBlazerSNESRecomp','sb_us'),'iog':('GaiaSNESRecomp','iog_us'),'tn':('TerranigmaSNESRecomp','tn_eu')}
BT={'b':1,'y':2,'select':4,'start':8,'up':16,'down':32,'left':64,'right':128,'a':256,'x':512,'l':1024,'r':2048}
HDR=16*4; OSTOP=HDR; OPATH=OSTOP+16*16; ODATA=OPATH+512; OW=ODATA+4096; OV=OW+0x20000; OC=OV+0x10000; OO=OC+512; OS=OO+544; OP=OS+0x8000; SIZE=OP+1024*256*4
F=dict(magic=0,op=1,mask=2,frames=3,flags=4,nstop=5,addr=6,len=7,ran=8,reason=9,frame=10,x0=11)
REL={'==':0,'!=':1,'<':2,'>=':3,'~':4}
def mask(b): return sum(BT[x] for x in b.replace('+',' ').split()) if isinstance(b,str) else b
GOD=os.environ.get('GOD','1')!='0'          # playthroughs of our version (god=True) use its own God mode; GOD=0: health refilled from outside instead, as in the emulator
class Dead(Exception): pass
class Eyes:
    """pictures of a playthrough for looking through afterwards (sheets: album.py). Taken in the last picture of a run, so the game notices nothing.
    One for every new place, every page of text (whoever turns pages calls page()), and one now and then; hardly changed ones are left out."""
    def __init__(s,p,place,every=300,sub='eyes'):
        s.p=p; s.place=place; s.every=every; s.d=p.d+'/'+sub; s.due=0; s.at=None; s.why='start'; s.old=None; s.n=0; os.makedirs(s.d,exist_ok=True); p.eyes=s
    def page(s): s.why='text'
    def want(s):
        q=s.place()
        if q!=s.at: s.at=q; s.due=s.p.f+45; s.next='place'          # after the fade
        elif s.p.f>=s.due and not s.why: s.why=getattr(s,'next','')or 'walk'; s.next=''
        return bool(s.why)
    def take(s):
        from PIL import Image
        h=np.frombuffer(s.p.m,np.uint32,4,44); x0,w,hh,pt=map(int,h); i=s.p.a[OP:OP+pt*hh].reshape(hh,w,4)[:,:,2::-1]; k=i[4::16,4::16].astype(np.int16)
        why,s.why=s.why,''; s.due=s.p.f+s.every
        if s.old is not None and k.shape==s.old.shape and why=='walk' and (np.abs(k-s.old).max(2)>24).mean()<.06: return
        s.old=k; s.n+=1; Image.fromarray(np.ascontiguousarray(i)).save('%s/%07d_%03x_%s.png'%(s.d,s.p.f,s.at,why))
class Play:
    def __init__(s,g,name=None,ini=None,files=None,srm=None,fresh=True,god=False):
        s.g=g; ex,rom=G[g]; bd=f'{H}/play/{g}'+os.environ.get('VARIANT','')+'/b'; s.d=d=f'{H}/play/run/{name or g}'; b=d+'/app'
        if fresh: shutil.rmtree(b,ignore_errors=True)
        os.makedirs(b+'/saves',exist_ok=True); shutil.copy(f'{bd}/{ex}',b)
        for x in ('assets','mods','i18n'):
            if os.path.isdir(f'{bd}/{x}') and not os.path.exists(f'{b}/{x}'): shutil.copytree(f'{bd}/{x}',f'{b}/{x}',symlinks=True)
        files=dict(files or {}); s.god=god and GOD
        if srm is not None: files['saves/save.srm']=srm
        if s.god: k='sb_menu.ini' if g=='sb' else 'menu.ini'; files[k]=files.get(k,'')+'godmode=1\n'
        for k,v in files.items(): os.makedirs(os.path.dirname(b+'/'+k),exist_ok=True); open(b+'/'+k,'wb').write(v if isinstance(v,bytes) else v.encode())
        for p in ('in','out','shm'):
            if os.path.exists(d+'/'+p): os.remove(d+'/'+p)
        os.mkfifo(d+'/in'); os.mkfifo(d+'/out'); open(d+'/shm','wb').truncate(SIZE)
        f=open(d+'/shm','r+b'); s.m=mmap.mmap(f.fileno(),SIZE); s.a=np.frombuffer(s.m,np.uint8); s.h=np.frombuffer(s.m,np.uint32,16)
        s.st=np.frombuffer(s.m,np.uint32,64,OSTOP).reshape(16,4)
        s.ram=s.a[OW:OV]; s.vram=np.frombuffer(s.m,np.uint16,0x8000,OV); s.cgram=np.frombuffer(s.m,np.uint16,256,OC); s.oam=s.a[OO:OS]; s.sram=s.a[OS:OP]
        e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=d,QUINTET_PLAYER=d); e.pop('DISPLAY',None)
        s.log=open(d+'/log.txt','a')
        s.p=subprocess.Popen(['nice','-n','19',b+'/'+ex,'--no-launcher','--rom',f'{H}/roms/{rom}.sfc'],cwd=b,env=e,stdout=s.log,stderr=subprocess.STDOUT)
        import threading
        t=threading.Timer(30,lambda:(s.p.kill(),os.close(os.open(d+'/out',os.O_WRONLY|os.O_NONBLOCK)) )); t.start()
        s.fo=open(d+'/out','rb',buffering=0); s.fi=open(d+'/in','wb',buffering=0); t.cancel()
        s.hist=[]; s.f=0; s.watch=None; s._wait()
    eyes=None; god=False
    def look(s):
        """a page of text is complete: a picture of it"""
        if s.eyes: s.eyes.page(); s.run('',1)
    def _wait(s):
        if s.fo.read(1)!=b'.': raise Dead(f'the game ended, exit {s.p.wait()}')
    def _go(s): s.fi.write(b'.'); s._wait()
    def _op(s,op): s.h[1]=op; s._go()
    def run(s,b='',n=1,stop=(),shot=False):
        """hold buttons b for n pictures, or until a stop condition (addr,rel,value[,width]). returns 0 or the number of the condition"""
        m=mask(b); see=s.eyes is not None and s.eyes.want(); s.h[2]=m; s.h[3]=n; s.h[4]=int(shot or see); s.h[5]=len(stop)
        for i,c in enumerate(stop):
            c=tuple(c)+(1,)*(4-len(c)); s.st[i]=(c[0],c[3],REL[c[1]],c[2] or 0)
        s._op(0); r=int(s.h[8]); s.f+=r
        if see: s.eyes.take()
        if s.hist and s.hist[-1][0]==m: s.hist[-1][1]+=r
        else: s.hist.append([m,r])
        if s.watch: s.watch(s)
        return int(s.h[9])
    def tap(s,b,n=4,after=8): s.run(b,n); s.run('',after)
    def poke(s,a,v):
        v=bytes(v); s.h[6]=a; s.h[7]=len(v); s.a[ODATA:ODATA+len(v)]=np.frombuffer(v,np.uint8); s._op(3); s.hist.append(['poke',a,v.hex()])
    def event(s,n): s.h[6]=n; s._op(6)          # an SDL event, by its number
    def path(s,n): return f'{s.d}/st/{n}'
    def save(s,n):
        os.makedirs(s.d+'/st',exist_ok=True); s._path(s.path(n)+'.sav'); s._op(1); assert s.h[7]==1,'save failed'
        json.dump({'f':s.f,'hist':s.hist},open(s.path(n)+'.json','w'))
    loads=0
    def load(s,n):
        s.loads+=1
        s._path(s.path(n)+'.sav'); s._op(2); assert s.h[7]==1,'load failed'
        j=json.load(open(s.path(n)+'.json')); s.f,s.hist=j['f'],[list(x) for x in j['hist']]
    def _path(s,p): b=p.encode()+b'\0'; s.a[OPATH:OPATH+len(b)]=np.frombuffer(b,np.uint8)
    def b(s,a): return int(s.ram[a&0x1ffff])
    def w(s,a): a&=0x1ffff; return int(s.ram[a])|int(s.ram[a+1])<<8
    def sw(s,a): v=s.w(a); return v-0x10000 if v&0x8000 else v
    def pic(s,b='',n=1):
        s.run(b,n,shot=True); h=np.frombuffer(s.m,np.uint32,4,44); x0,w,hh,p=map(int,h)
        return s.a[OP:OP+p*hh].reshape(hh,w,4)[:,:,2::-1].copy()
    def png(s,path,b='',n=1,scale=1):
        from PIL import Image
        i=Image.fromarray(np.ascontiguousarray(s.pic(b,n)))
        if scale!=1: i=i.resize((i.width*scale,i.height*scale))
        i.save(path); return path
    def quit(s):
        try: s.h[1]=4; s.fi.write(b'.'); s.p.wait(10)
        except Exception: s.p.kill()
SHAPES={'sb':(1,2,3,4),'iog':(1,2,3),'tn':(1,2,3)}          # 1 4:3, 2 16:9, 3 16:10, 4 21:9 (Soul Blazer only)
def origin(wide,old):          # the column of the wide picture where the old one (the same moment in 4:3) begins: the middle, but at a room's end, where the view stops
    w=wide.shape[1]
    if w<=256 or old.shape[1]!=256: return max(0,(w-256)//2)
    a,b=wide[50:188:7],old[50:188:7,::3]; c=[(float((a[:,o:o+256:3]!=b).mean()) if a.ndim==2 else float((a[:,o:o+256:3]!=b).any(2).mean()))+.00002*abs(o-(w-256)//2) for o in range(w-255)]
    o=int(np.argmin(c)); return o if c[o]<.4 else (w-256)//2
def shapefiles(g,a,opt=''):
    """the settings files for a picture shape. In Gaia and Terranigma 4:3 is "wide picture off", a setting of its own"""
    if g=='sb': return {'sb_menu.ini':f'aspect={a}\n'+opt}
    f={'menu.ini':f'aspect={a}\n'+opt}
    if g=='iog': f['config.ini']=f'[Graphics]\nWidescreen = {int(a!=1)}\n'
    elif a==1: f['menu.ini']+='wide=0\nwidebase=1\n'
    return f
def sheet(ims,path,cols=4,scale=1):
    from PIL import Image
    w=max(i.shape[1] for i in ims); h=max(i.shape[0] for i in ims); o=Image.new('RGB',(cols*(w+4),(len(ims)+cols-1)//cols*(h+4)),(90,90,90))
    for k,i in enumerate(ims): o.paste(Image.fromarray(np.ascontiguousarray(i)),(k%cols*(w+4),k//cols*(h+4)))
    if scale!=1: o=o.resize((int(o.width*scale),int(o.height*scale)))
    o.save(path)
class Emu(Play):
    """the original in the emulator, with the same handles: fast, for finding the way"""
    def __init__(s,g,name=None,**k):
        os.environ.setdefault('FF4_SAVE_FILL','0x60'); sys.path.insert(0,os.environ.get('RETRO_PY',os.path.expanduser('~/ff4/test'))); import retro    # a small libretro frontend (Final-Fantasy-IV-Ultimate, test/retro.py)
        s.g=g; s.d=f'{H}/play/run/{name or "e_"+g}'; os.makedirs(s.d+'/sys',exist_ok=True)
        s.R=retro.BUTTONS; s.e=retro.Retro('/usr/lib/x86_64-linux-gnu/libretro/snes9x_libretro.so',f'{H}/roms/{G[g][1]}.sfc',s.d+'/sys'); s.e.skip_film=False; s.e.flat=False
        s.hist=[]; s.f=0; s.watch=None; s.e.run(); s._sync()
    def _sync(s):
        import ctypes as C
        if not hasattr(s,'_p'):
            f=s.e.lib.retro_get_memory_data; s._p=np.ctypeslib.as_array(C.cast(f(2),C.POINTER(C.c_uint8)),(0x20000,)); s.ram=s._p
            s.vram=np.ctypeslib.as_array(C.cast(f(3),C.POINTER(C.c_uint8)),(0x10000,)).view(np.uint16)
    def run(s,b='',n=1,stop=(),shot=False):
        m=mask(b); s.e.held={s.R[k] for k,v in BT.items() if m&v}; ram=s.ram; r=0; why=0
        val=lambda c:int(ram[c[0]])|(int(ram[c[0]+1])<<8 if len(c)>3 and c[3]==2 else 0)
        old=[val(c) for c in stop]
        while r<n:
            s.e.run(); r+=1
            for i,c in enumerate(stop):
                v=val(c); k=c[2]
                if (v==k if c[1]=='==' else v!=k if c[1]=='!=' else v<k if c[1]=='<' else v>=k if c[1]=='>=' else v!=old[i]): why=i+1; break
            if why: break
        s.f+=r
        if s.hist and s.hist[-1][0]==m: s.hist[-1][1]+=r
        else: s.hist.append([m,r])
        if s.watch: s.watch(s)
        return why
    def poke(s,a,v): v=bytes(v); s.ram[a:a+len(v)]=np.frombuffer(v,np.uint8); s.hist.append(['poke',a,v.hex()])
    def save(s,n):
        os.makedirs(s.d+'/st',exist_ok=True); s.e.save_state(s.path(n)+'.sav'); json.dump({'f':s.f,'hist':s.hist},open(s.path(n)+'.json','w'))
    loads=0
    def load(s,n):
        s.loads+=1
        s.e.load_state(s.path(n)+'.sav'); j=json.load(open(s.path(n)+'.json')); s.f,s.hist=j['f'],[list(x) for x in j['hist']]
    def pic(s,b='',n=1):
        s.run(b,n); w,h,p=s.e.rgb(); return np.frombuffer(p,np.uint8).reshape(h,w,3).copy()
    def quit(s): pass
