from lair import *
import lair as L, random, pickle
step('left',90); step(None,40); goto(4,5,200); step('up',20); step('a',5); step(None,130); step('a',5); step(None,60); step('b',5); step(None,40)
# equip: open the item screen (select), look at it
step('select',5); step(None,60); step('b',5); step(None,30); step('b',5); step(None,30)
for k in ('a','a','select','start','x','y'):
    step(k,5); step(None,50); g.append(rfb(e).copy()); print(k,'main screen %02x'%0,w(0x1b5e),w(0x1b60))
    if (g[-1][100:120]!=0).any(2).mean()>.6: print('closed with',k); break
for p in ((4,5),(5,6),(6,6),(6,4),(6,3),(12,3),(12,4),(13,4),(13,6),(13,8),(12,9)): r=goto(*p,lim=150,sw=True); print(p,r,pos()); 
g.append(rfb(e).copy()); random.seed(1); last=w(0x314),w(0x316)
for k in range(60):
    x,y=pos(); step(random.choice(['b','b','left+b','right+b','up+b','down+b']),6); step(random.choice(['left','right','down','up',None]),10)
    if k%8==0: g.append(rfb(e).copy())
print(pos(),w(0x316)); sheet([g[i:i+6] for i in range(0,len(g),6)],W+'lair.png'); e.save_state(H+'/runs/lair1.st'); json.dump(LOG,open(H+'/runs/lair1.json','w'))
