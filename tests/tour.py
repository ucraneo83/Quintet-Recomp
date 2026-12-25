from start import *
BASE=3100; T=300
SP=[a for a in json.load(open(H+'/runs/spots.json')) if a[2] not in(0xf,0x10,0x11,0x12,0x13)]
def le(v): return '%02x%02x'%(v&255,v>>8&255)
def events(maps,t0=20):
    ev=[];tags=[]
    for j,a in enumerate(maps):
        n,s,i,_,_,x,y=a[:7]; t=t0+j*T
        ev+=[(t,'poke',0x1b88,'28002800',1),(t+3,'poke',0x37c,le(x*16)+le(y*16)+'00',1),(t+6,'poke',0x318,'%02x%02x'%(s,n),1),(t+150,'dump',f'{i:02x}a'),
         (t+152,'press','right',40),(t+195,'press','down+b',30),(t+228,'dump',f'{i:02x}b'),(t+230,'poke',0x1b88,'28002800',1),(t+233,'press','left+b',30),(t+265,'press','up',25),(t+293,'dump',f'{i:02x}c')]
        tags+=[f'{i:02x}{c}' for c in 'abc']
    return ev,tags,t0+len(maps)*T
def script(ev,start=0):
    o=[];cur=start      # cur = first frame the next entry can start at
    for e in ev:
        g=e[0]-cur; assert g>=0,e; o.append(f'wait {g}')
        if e[1]=='poke': o.append(f'poke {e[2]:x} {e[3]}'); cur=e[0]+2
        elif e[1]=='press': o.append(f'press {e[2]} {e[3]}'); cur=e[0]+e[3]+1
        elif e[1]=='dump': o.append(f'dump {e[2]}'); cur=e[0]
        elif e[1] in('savestate','loadstate'): o.append(f'{e[1]} {e[2]}'); cur=e[0]+2
    return '\n'.join(o)+'\n'
def intro_events(): return [(f,'press',b,n) for f,b,n in new_game_inputs() if f<3000]
def setini(d,aspect):  # sb_menu.ini beside the exe
    return f'aspect={aspect}\nedges=0\nactors=1\nhud=1\ntextspeed=0\nswapab=0\n'
