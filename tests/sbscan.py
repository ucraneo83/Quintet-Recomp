# all Soul Blazer maps at 1280x800 from a normal play state, three moments each, with registers and video memory
from boss_lib import *
import tour, port as pp, tnbg, collections
from concurrent.futures import ThreadPoolExecutor
pp.EXE=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'
CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read()
K=6
def go(k):
    ev,tags,end=tour.events(tour.SP[k::K]); rc,o,t,d=pp.port(f'ss_{k}','turbo on\nwait 16\nloadstate 1\n'+tour.script(ev)+'wait 5\nquit\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':tour.setini(0,3)},timeout=100); return k,rc,round(t)
print(list(ThreadPoolExecutor(4).map(go,range(K))))
n,mc,hit=tnbg.scan(H+'/runs/ss_*/dump/*.regs.json'); print('dumps',n,dict(mc)); c=collections.defaultdict(list)
for t,s,oc,f in hit: c[t[:2]].append((t[2],s,oc))
print('text layer reaching both sides:',dict(c))
