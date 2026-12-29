"""A save state loaded after playing on must sound as if nothing had happened in between.
usage: run.sh statejump.py [game] [state of a full run] [pictures played in between] [any: show where the state differs]; fails on Gaia rc12 (the frame clock was missing from the state)"""
import sys,time,os,re,shutil
from play import *
g=sys.argv[1] if len(sys.argv)>1 else 'iog'; src=sys.argv[2] if len(sys.argv)>2 else {'iog':'g_full_port/st/leg_dao','sb':'full_port/st/auto','tn':''}[g]
AWAY=int(sys.argv[3] if len(sys.argv)>3 else 7200)
open(f'{H}/play/run/statejump/log.txt','w').close() if os.path.exists(f'{H}/play/run/statejump/log.txt') else None          # the messages of this run only
p=Play(g,'statejump'); os.makedirs(p.d+'/st',exist_ok=True)
for x in ('.sav','.json') if src else (): shutil.copy(f'{H}/play/run/{src}{x}',p.d+'/st/old'+x)
log=lambda:open(p.d+'/log.txt').read().count('sync timed out')
def after():          # ten seconds on: the slowest picture, and what the game and its sound driver's answers look like
    n0=log(); worst=0; w=[]
    for i in range(600):
        t=time.time(); p.run('',1); worst=max(worst,time.time()-t)
        if i%60==59: w.append(hash(bytes(p.ram[:0x20000]))&0xffffffff)
    p.save('cmp'); x=open(p.path('cmp')+'.sav','rb').read()          # the whole machine, sound memory and voices too
    return worst,w,log()-n0,x
p.run('',300 if src else 1500)
if not src: p.save('old')
p.load('old'); p.run('',120); bad=0
print('state of an older build: timeouts',log())
p.save('new'); a=after(); print('straight on : slowest picture %.0f ms, timeouts %d'%(a[0]*1e3,a[2]))
for what,st in (('new state',"new"),('older state','old')):
    p.run('',AWAY); n=log(); p.load(st)
    if st=='old': p.run('',120)
    b=after(); same=sum(x==y for x,y in zip(a[1],b[1])); n=log()-n; diff=sum(x!=y for x,y in zip(a[3][:65536],b[3][:65536]))          # CPU and the sound chip's memory; behind it lies the queue to the sound card, which is the host's
    print('%-12s: slowest picture %.0f ms, timeouts %d, memory equal at %d of 10 points, %d of 65536 bytes of the sound memory differ'%(what,b[0]*1e3,n,same,diff))
    bad+=n>0 or b[0]>max(.25,a[0]*4) or same<10 or diff>0
if len(sys.argv)>4:
    d=[i for i,(x,y) in enumerate(zip(a[3],b[3])) if x!=y]; r=[]
    for i in d:
        if r and i-r[-1][1]<64: r[-1][1]=i; r[-1][2]+=1
        else: r.append([i,i,1])
    print('differences at',r[:24])
print('FAILED' if bad else 'ok'); p.quit(); sys.exit(bad>0)
