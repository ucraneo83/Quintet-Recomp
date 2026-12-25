# STATS BOOST after a restart, and every page of Gaia's menu in Spanish
from qt import *
f=seed('iog'); w=lambda d:(lambda m:(int(m[0xade]),int(m[0xadc]),int(m[0xaca])))(np.fromfile(d+'/dump/a.wram.bin',np.uint8))
P='wait 30\nloadstate 2\nwait 80\npoke ade 0100\nwait 1\npoke adc 0000\nwait 1\npoke aca 0a00\nwait 40\ndump a\nquit\n'
rc,d,o=run('iog','st',P,files=f,env={'QM_OPEN':'60','QM_SCRIPT':'DDDDA'+'D'*10+'R'}); a=w(d); rc,d,o=run('iog','st',P,keep=1); b=w(d); rc,d,o=run('iog','st',P,env={'QM_OPEN':'60','QM_SCRIPT':'DDDDA'+'D'*10+'R'},keep=1); print('strength, defence, max HP: switched on',a,'| after a restart',b,'| switched off again',w(d))
rc,d,o=run('iog','es',LOAD%200,files=f,env={'QM_OPEN':'60','QM_SPANISH':'1','QM_SCRIPT':'sA.sDDDDDDDA.sB.BDA.sBDDA.sDA.sBBDA.sDDDDDDDDDDD.s'}); p=panels(d); o=Image.new('RGB',(5*256,2*224)); [o.paste(x,(i%5*256,i//5*224)) for i,x in enumerate(p)]; o.save(A+'an/qt_es.png'); print('Spanish pages',len(p))
