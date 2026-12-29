"""God mode (GAME OPTIONS, TESTING MODE): with it on the hero must never lose health or die, with it off the game must be as before.
usage: run.sh god.py sites | walk sb|iog|tn [state ...] | same sb|iog|tn [state ...]
 sites  every address that God mode hooks really holds the instruction that writes the hero's health (ROM only, no game)
 walk   the same blind walk among enemies with the option off and on; also with a hero who has 1 health in all, so that every blow kills
 same   option off against an older build (VARIANT-style folder play/<game>_pre): the game's memory after the walk must be equal
walk fails unless the hero is hurt with the option off: a walk that meets nobody proves nothing."""
import sys,os,shutil,random
SITES={'sb_us':(0,{0x008EF3:'8d881b',0x00DDE1:'8d881b'}),
       'iog_us':(1,{0x00C3B8:'8dce0a',0x03C47B:'8dce0a',0x03BBC4:'adce0a'}),
       'tn_eu':(1,{a:'8d5d06' for a in (0x05E09E,0x04D511,0x0E93BC,0x0EDF86,0x0EEA5E,0x0FD546,0x0FD5C7)})}
G_={'sb':dict(hp=0x1b88,mx=0x1b8a,w=1,ini='sb_menu.ini',run='full_port',st=['leg_valley','leg_wood1','leg_sea1']),
    'iog':dict(hp=0xace,mx=0xaca,w=2,ini='menu.ini',run='g_full_port',st=['leg_ruins1','leg_mine1','leg_garden1']),
    'tn':dict(hp=0x65d,mx=0x657,w=2,ini='menu.ini',run='t_full_port',st=['leg_foes1','leg_foes2','leg_foes3'])}
def sites():
    bad=0
    for rom,(hi,S) in SITES.items():
        R=open(os.path.expanduser(f'~/quintet/roms/{rom}.sfc'),'rb').read()
        for a,want in S.items():
            o=a if hi else (a>>16)*0x8000+(a&0x7fff); got=R[o:o+3].hex(); bad+=got!=want; print(rom,'%06x'%a,got,'ok' if got==want else 'WRONG, expected '+want)
    return bad
def start(g,god,st,tag,variant=''):
    from play import Play,H
    c=G_[g]; os.environ['VARIANT']=variant
    p=Play(g,'god_'+g+tag,files={c['ini']:f'godmode={god}\n'}); os.makedirs(p.d+'/st',exist_ok=True)
    for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{c["run"]}/st/{st}{x}',p.d+'/st/x'+x)
    p.run('',300); p.load('x'); p.run('',30); return p
def walk(p,c,frames,seed,one=False,quick=True):
    r=random.Random(seed); hurt=0; low=9999; zero=0; val=(lambda a:p.b(a)) if c['w']==1 else p.w; n0=p.f
    while p.f-n0<frames:
        if one and val(c['hp'])>1:
            for a in (c['mx'],c['hp']): p.poke(a,[1]+[0]*(c['w']-1))
        b=r.choice(('up','down','left','right')); left=r.randint(15,60)
        while left>0:
            h=val(c['hp']); f=p.f; k=p.run(b,left,[(c['hp'],'<',h,c['w'])]); left-=max(1,p.f-f)
            if k: hurt+=1; low=min(low,val(c['hp'])); zero+=val(c['hp'])==0
            if zero and quick: return hurt,low,zero
    return hurt,low,zero
def main():
    if sys.argv[1]=='sites': return sites()
    g=sys.argv[2]; c=G_[g]; S=sys.argv[3:] or c['st']; bad=0; met=0
    for st in S:
        if sys.argv[1]=='same':
            m=[]
            for v,tag in (('_pre','_o'),('','_n')):
                p=start(g,0,st,tag,v); walk(p,c,1500,5,quick=False); m.append(bytes(p.ram[:0x20000])); p.quit()
            d=sum(a!=b for a,b in zip(*m)); print(g,st,'off against the older build: bytes that differ',d,flush=True); bad+=d>0; continue
        out=[]
        for god in (0,1):
            p=start(g,god,st,'_%d'%god); a=walk(p,c,2400,5); p.load('x'); p.run('',30); b=walk(p,c,2400,5,one=True); z=None
            if g=='iog': p.load('x'); p.run('',30); p.poke(c['hp'],[0,0]); p.run('',5); z=p.w(c['hp'])          # what the two scripts do
            out.append((a,b,z)); p.png(p.d+f'/{st}.png'); p.quit()
        (a0,b0,z0),(a1,b1,z1)=out; m=a0[0]>0; met+=m
        ok=a1[0]==0 and b1[0]==0 and (g!='iog' or (z0==0 and z1>0)); bad+=not ok
        print(g,st,'OFF hurt',a0[0],'lowest',a0[1],'| 1 health: died',b0[2],'|| ON hurt',a1[0],'| 1 health: hurt',b1[0],'| health put to 0: off',z0,'on',z1,'->','ok' if ok else 'WRONG','' if m else '(met nobody)',flush=True)
    if sys.argv[1]=='walk' and not met: print('nobody was met: proves nothing'); bad+=1
    return bad
if __name__=='__main__': sys.exit(1 if main() else 0)
