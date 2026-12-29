"""Suspend and wake (what a Steam Deck does to a running game): the Linux program plays at its real speed, is stopped for a while with
SIGSTOP and goes on with SIGCONT. Afterwards the game must run at its usual pace (no fast forward to catch up), the picture must go
on, and the sound must neither stop nor repeat one piece.   python3 suspend.py [seconds asleep] [sb iog tn]   (WSL, needs qt.py's saves)"""
import sys,os,re,time,signal,glob,subprocess,shutil
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import qt
NAP=float(sys.argv[1]) if len(sys.argv)>1 else 20; STEPS=24
def one(g):
    qt.seed(g); bd,ex,rom=qt.G[g]; hz=60          # pictures a second of the host, Terranigma's mod included
    run0=subprocess.run; got={}
    def spy(cmd,**k):          # qt.run starts the program with subprocess.run: here it naps on the way
        if '--script' not in cmd: return run0(cmd,**k)
        k.pop('timeout',None); q=subprocess.Popen(cmd,**k); got['p']=q; d=got['d']; t=time.time()
        while len(glob.glob(d+'/dump/*z05*'))==0 and time.time()-t<60: time.sleep(.02)
        kid=subprocess.run(['pgrep','-P',str(q.pid)],capture_output=True,text=True).stdout.split() or [str(q.pid)]
        if q.poll() is None:
            for x in kid+[str(q.pid)]: os.kill(int(x),signal.SIGSTOP)
            got['a']=time.time(); time.sleep(NAP); got['b']=time.time()
            for x in [str(q.pid)]+kid: os.kill(int(x),signal.SIGCONT)
        try: q.wait(90)
        except subprocess.TimeoutExpired: q.kill(); q.returncode='TIMEOUT'
        return q
    got['d']=f'{qt.H}/runs/qt_{g}_nap'; subprocess.run=spy
    try: rc,d,o=qt.run(g,'nap','wait 30\nloadstate 2\nwait 60\n'+''.join(f'wait 60\ndump z{i:02d}\n' for i in range(STEPS))+'quit\n',files=qt.seed(g),gl=0,env={'SDL_AUDIODRIVER':'disk','SDL_DISKAUDIOFILE':got['d']+'/sound.raw'})
    finally: subprocess.run=run0
    T={}
    for f in glob.glob(d+"/dump/*z[0-9][0-9]*"): k=re.search(r"z\d\d",os.path.basename(f))[0]; T[k]=min(T.get(k,9e99),os.path.getmtime(f))          # several files a picture
    t=sorted(T.values()); gaps=[(b-a) for a,b in zip(t,t[1:])]
    before=[x for a,x in zip(t,gaps) if a<got['a']-1.2][1:]; after=[x for a,x in zip(t,gaps) if a>got['b']]
    s=np.fromfile(d+'/sound.raw',np.int16).astype(np.int32) if os.path.exists(d+'/sound.raw') else np.zeros(1); w=s[:len(s)//8192*8192].reshape(-1,8192); loud=np.abs(w).mean(1); rep=sum(bool((a==b).all()) and np.abs(a).max()>50 for a,b in zip(w,w[1:]))
    ok=rc==0 and len(T)>=STEPS-1 and after and min(after)>.8*np.median(before) and np.median(after)<1.25*np.median(before) and rep==0
    print(g,'OK' if ok else 'LOOK','exit',rc,'pictures',len(T),'| 60 frames took before',np.round(np.median(before),2),'s, after the nap',np.round(after[:4],2).tolist(),'... median',np.round(np.median(after),2),'| sound blocks',len(w),'silent',int((loud<5).sum()),'repeated',rep,flush=True); return ok
if __name__=='__main__':
    R=[one(g) for g in (sys.argv[2:] or ('sb','iog','tn'))]; sys.exit(0 if all(R) else 1)
