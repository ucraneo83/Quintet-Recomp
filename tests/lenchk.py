"""Is every text of the settings menu short enough? 30 letters in a line (help, notes), 27 for a label and its "< value >".   python3 lenchk.py   (no game needed; exit 1 = something is too long)"""
import re,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H=os.path.expanduser('~/quintet/'); m=open(R+'/shared/quintet_menu.c',encoding='utf-8').read(); bad=n=0
S=lambda x:[y.encode().decode('unicode_escape') for y in re.findall(r'"((?:[^"\\\\]|\\\\.)*)"',x)]
def line(x):
    global bad,n; n+=1
    if len(x)>30: bad+=1; print('TOO LONG',len(x),x)
for x in re.findall(r'static const char \*const help\[.*?\};',m,re.S)+re.findall(r'(?:TextC|Footer)\([^;]*;',m)+re.findall(r'M\.note = [^;]*;',m):
    for y in S(x): line(y)
for f in ('soulblazerecomp/src/sb_menu.c','babel/src/iog_menu.c','tnrecomp/src/main.c'):
    s=m+open(H+f,encoding='utf-8').read()
    for l,h in re.findall(r'\.label = "([^"]*)", \.help = "([^"]*)"',s)+re.findall(r'kQm_\w+, "([^"]*)", "([^"]*)"',s): line(h); line(l+' < OFF >'.ljust(3))
    for l,a in re.findall(r'kQm_Choice, "([^"]*)", "[^"]*", \w+, \w+, (\w+),',s)+re.findall(r'kQm_Choice, \.label = "([^"]*)".*?\.choices = (\w+)',s):
        q=re.search(r'\b'+a+r'\[[^=]*= *\{(.*?)\};',s,re.S)
        for v in S(q.group(1)) if q else []:
            n+=1
            if len(l)+len(v)+4>27: bad+=1; print('ROW TOO LONG',l,'|',v)
print(n,'texts, too long:',bad); sys.exit(bad>0 or n<60)
