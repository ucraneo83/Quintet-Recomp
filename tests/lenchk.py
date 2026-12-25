# is every text of the settings menu short enough, in English and in Gaia's Spanish? 30 letters a line, label + "< value >" 27
import re,os
H=os.path.expanduser('~/quintet/'); m=open(H+'babel/src/quintet_menu.c',encoding='utf-8').read(); g=open(H+'babel/src/iog_settings.c',encoding='utf-8').read(); s=open(H+'soulblazerecomp/src/sb_menu.c').read(); t=open(H+'tnrecomp/src/main.c',encoding='utf-8').read()
S=lambda x:re.findall(r'"((?:[^"\\]|\\.)*)"',x); ES=dict(re.findall(r'\{"([^"]*)", "([^"]*)"\}',g[g.index('kEs[][2]'):g.index('Translate(')])); es=lambda x:ES.get(x,x)
arr=lambda src,n:S(re.search(r'\b'+n+r'\[[^=]*= *\{(.*?)\};',src,re.S).group(1))
bad=0
def line(x,src):
    global bad
    for L,v in (('en',x),)+((('es',es(x)),) if src=='g' else ()):
        if len(v)>30: bad+=1; print('LINE',L,len(v),v)
def pair(l,vals,src):
    global bad
    for v in vals:
        for L,a,b in (('en',l,v),)+((('es',es(l),es(v)),) if src=='g' else ()):
            if len(a)+len(b)+4>27: bad+=1; print('ROW',L,len(a)+len(b)+4,a,'|',b)
for x in re.findall(r'static const char \*const help\[.*?\};',m,re.S)+re.findall(r'TextC\([^;]*;',m)+re.findall(r'Footer\([^;]*;',m):
    for y in S(x): line(y,'g')
for a in ('SMOOTHING','FRAME BLEND','FPS COUNTER'): pair(a,['ON','OFF'],'g')
pair('DISPLAY',['FULL SCREEN','WINDOW'],'g'); pair('WINDOW SIZE',['2560x1600'],'g'); pair('VSYNC',['ADAPTIVE'],'g'); pair('SPRITE LIMIT',['REMOVED','ORIGINAL'],'g'); pair('CRT FILTER',['AFTER RESTART'],'g'); pair('SHAPE',arr(m,'kShapeName'),'g'); pair('STICK DEAD ZONE',['60%'],'g')
for l in ('SCANLINES','BLUR','GLOW','PHOSPHOR MASK','BRIGHTNESS'): pair(l,['100%'],'g')
for l,h,a in re.findall(r'AddChoice\("([^"]*)", "([^"]*)", \w+, \w+, (\w+),',g): pair(l,arr(g,a),'g'); line(h,'g')
for l,h in re.findall(r'Add\(kQm_Toggle, "([^"]*)", "([^"]*)"',g): pair(l,['OFF'],'g'); line(h,'g')
for l,h,a in re.findall(r'kQm_Choice, "([^"]*)", "([^"]*)", \w+, \w+, (\w+),',s): pair(l,arr(s,a),'s'); line(h,'s')
for l,h in re.findall(r'kQm_Toggle, "([^"]*)", "([^"]*)"',s): pair(l,['OFF'],'s'); line(h,'s')
for l,h,a in re.findall(r'kQm_Choice, "([^"]*)", "([^"]*)", \w+, \w+, (\w+),',t): pair(l,arr(t,a),'t'); line(h,'t')
for a,b in re.findall(r'\{ "([A-Z ]+)", "(SELECT [^"]+)" \}',m):
    for x in (a,es(a)):
        if len(x)+len(b)>25: bad+=1; print('SHORTCUT',x,b)
used=set(y for x in re.findall(r'static const char \*const (?:help|name|cut)\[.*?\};',m,re.S)+re.findall(r'(?:TextC|Footer|RowAt)\([^;]*;',m) for y in S(x))|{x for l,h,a in re.findall(r'AddChoice\("([^"]*)", "([^"]*)", \w+, \w+, (\w+),',g) for x in (l,h)}|{x for y in re.findall(r'Add\(kQm_\w+, "([^"]*)", "([^"]*)"',g) for x in y}
print('not translated:',sorted(x for x in used if x and x not in ES and not re.search(r'SELECT|%|START|^[ABXYLR]$|HD|>>|kQm',x)))
print('too long:',bad)
