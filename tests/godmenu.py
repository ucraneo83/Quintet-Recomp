"""The GOD MODE row: open GAME OPTIONS, go down to it, switch it on, look at the picture and at the stored setting; a second start must keep it.
python3 godmenu.py OUT.png   (WSL, needs qt.py's saves and the programs in build-rc)"""
import sys,re; import qt; from PIL import Image
ROWS={'sb':2,'iog':0,'tn':1}          # presses of DOWN from the first row to GOD MODE; headings are skipped
def go(g):
    f=qt.seed(g); out=[]
    for tag,script in (('god','DDDDDDA.s'+'D'*ROWS[g]+'.sA.s'),('god2','DDDDDDA.'+'D'*ROWS[g]+'.s')):
        if tag=='god2': f=dict(f,**{('sb_menu.ini' if g=='sb' else 'menu.ini'):kept})
        rc,d,o=qt.run(g,tag,qt.LOAD%200,files=f,env={'QM_OPEN':'90','QM_SCRIPT':script}); kept=open(d+'/app/'+('sb_menu.ini' if g=='sb' else 'menu.ini')).read(); out+=qt.panels(d); print(g,tag,'exit',rc,re.findall('godmode=.',kept),'pictures',len(qt.panels(d)))
    return out
if __name__=='__main__':
    R=[go(g) for g in ('sb','iog','tn') if g in (sys.argv[2:] or qt.G)]; n=max(map(len,R)); o=Image.new('RGB',(n*256,len(R)*224))
    for y,P in enumerate(R):
        for x,i in enumerate(P): o.paste(i,(x*256,y*224))
    o.save(sys.argv[1])
