# every page of Gaia's menu in Spanish
from qt import *
f=seed('iog')
rc,d,o=run('iog','es',LOAD%200,files=f,env={'QM_OPEN':'60','QM_SPANISH':'1','QM_SCRIPT':'sA.sDDDDDDDA.sB.BDA.sBDDA.sDA.sBBDA.sDDDDDDDDDDD.s'}); p=panels(d); o=Image.new('RGB',(5*256,2*224)); [o.paste(x,(i%5*256,i//5*224)) for i,x in enumerate(p)]; o.save(A+'an/qt_es.png'); print('Spanish pages',len(p))
