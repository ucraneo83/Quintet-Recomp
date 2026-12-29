# the update from 40% to 30%: what the launcher shows and what the game stores, for values nobody chose and values the player chose
from dz3 import *
CASES={'default 40':(prof+'Deadzone = 40\n',13107,30),'chosen 40':(prof+'Deadzone = 40\nDeadzoneSet = 1\n',13108,40),'chosen 20':(prof+'Deadzone = 20\nDeadzoneSet = 1\n',6553,20),'old 10':(prof+'Deadzone = 10\n',3277,30)}
def one5(j):
    g,c=j; pr,raw,want=CASES[c]; d=D5[j]; open(d+'/app/config.ini','w').write(base%raw+pr); r=run(d,g,None,shot(d,'p'),2); v=val(d+'/p.png',g) if os.path.exists(d+'/p.png') else None
    return j,v,want,[l for l in dzs(d) if l.startswith('GamepadD') or l.startswith('Deadzone =')]
if __name__=='__main__':
    J=[(g,c) for g in ('iog','tn') for c in CASES]; D5={}
    for j in J: D5[j]=mk('dz5_%s'%j[1].replace(' ','_'),j[0]); shutil.copy(NEW(j[0]),D5[j]+'/app/'+G[j[0]][1])
    bad=0
    with T(3) as p:
        for j,v,w,l in p.map(one5,J): ok=v is not None and abs(v-w)<1.5; bad+=not ok; print(*j,'| slider',v,'wanted',w,'ok' if ok else 'WRONG',l,flush=True)
    print('ok' if not bad else 'FAILED')
