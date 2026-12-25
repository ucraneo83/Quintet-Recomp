# Finished Steam Deck package: does it end when told to, whatever happens to the output of the program that started it?
import os,sys,subprocess,time,signal,shutil,tarfile
H=os.path.expanduser('~/quintet/'); nm=sys.argv[1]; tgz=sys.argv[2]; rom,ex={'IllusionOfGaia':('iog_us.sfc','babel-recomp'),'SoulBlazer':('sb_us.sfc','SoulBlazerSNESRecomp'),'Terranigma':('tn_eu.sfc','TerranigmaSNESRecomp')}[nm]
root=H+'runs/exitq_'+nm+sys.argv[3]; shutil.rmtree(root,ignore_errors=True); os.makedirs(root); tarfile.open(tgz).extractall(root); b=f'{root}/{nm}-SteamDeck'; exe=b+'/'+ex
def one(kind,secs,how):
    env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=root); env.pop('DISPLAY',None)
    args=[exe,'--no-launcher','--rom',H+'roms/'+rom]; r=w=None
    if kind=='file': out=open(root+'/o.txt','w')
    else:
        r,w=os.pipe()
        if kind=='full':                       # the reader has stopped and the pipe is full
            os.set_blocking(w,False)
            try:
                while 1: os.write(w,b'x'*4096)
            except BlockingIOError: pass
            os.set_blocking(w,True)
        out=w
    p=subprocess.Popen(args,cwd=b,env=env,stdout=out,stderr=out)
    if w is not None: os.close(w)
    if kind=='closed': os.close(r); r=None
    time.sleep(secs); alive=p.poll() is None; t=time.time(); p.send_signal(how)
    try: rc=p.wait(12); res='ended after %.1f s, code %s'%(time.time()-t,rc)
    except subprocess.TimeoutExpired:
        res='HANGS: '+str([open(f'/proc/{p.pid}/task/{x}/comm').read().strip()+':'+open(f'/proc/{p.pid}/task/{x}/wchan').read() for x in os.listdir(f'/proc/{p.pid}/task')]); p.kill(); p.wait()
    if r is not None: os.close(r)
    print(nm,kind,how.name,'alive before',alive,'|',res,flush=True)
for kind in ('file','pipe','closed','full'):
    for how in (signal.SIGTERM,signal.SIGINT): one(kind,5,how)
