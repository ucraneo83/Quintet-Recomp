from tour2 import *
import start
W='/tmp/quintet-work/win/run/'
S={'sb':([(f,'press',b,n) for f,b,n in start.new_game_inputs() if f<3000]+[(3100,'dump','a')]+[(3103,'poke',0x1b88,'28002800'),(3106,'poke',0x37c,'0002000200'),(3109,'poke',0x318,'0205'),(3300,'press','right',60),(3370,'dump','b')]),
 'iog':intro('iog')[0]+[(3700,'dump','a')]+warp('iog',3703,[p for p in places('iog') if p[0]==0x4c][0])+[(3950,'press','right',40),(4000,'dump','b')],
 'tn':intro('tn')[0]+[(4000,'dump','a')]+warp('tn',4003,[p for p in places('tn') if p[0]==0x4e][0])+[(4250,'press','right',40),(4300,'dump','b')]}
for g,ev in S.items():
    t='turbo on\n'+script(ev)+'quit\n'; open(W+g+'.txt','w').write(t); rc,o,tt,d=run(g,'lin_'+g,t); print(g,'linux exit',rc,'%.0fs'%tt,os.path.exists(d+'/dump/b.wram.bin'))
