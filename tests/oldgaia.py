"""Illusion of Gaia without the features only it had: a start over an older version's folder, every one of its mods switched on, must run as if they were not there
(memory the same as without them), and a save state of the older program must go on.   python3 oldgaia.py [older program]   (WSL, qt.py's saves)"""
import sys,tarfile,io; from qt import *
f=seed('iog'); L=subprocess.run(['git','-C',H+'/babel','ls-tree','-r','--name-only','HEAD','mods/preloaded/packages','i18n'],capture_output=True,text=True,check=True).stdout.split()
old={x:subprocess.run(['git','-C',H+'/babel','show','HEAD:'+x],capture_output=True,check=True).stdout for x in L}; S='format_version = 1\n'; n=0
for x,t in old.items():
    if x.endswith('manifest.toml'):
        pk=x.split('/')[3]; S+=f'\n[[package]]\nid = "{pk}"\nversion = "1.0.0"\n'
        for b in t.decode().split('[[feature]]')[1:]: n+=1; S+=f'\n[[feature]]\npackage_id = "{pk}"\nid = "{re.search(chr(105)+"d *= *.([a-z0-9_]+)",b).group(1)}"\nenabled = true\n'
P='wait 30\nloadstate 2\nwait 80\npress right 30\nwait 200\ndump a\nquit\n'; R=[]
def one(a):
    tag,x,env=a; rc,d,o=run('iog','old_'+tag,P,files=dict(f,**x),env=env); p=d+'/dump/a.wram.bin'; return tag,rc,np.fromfile(p,np.uint8) if os.path.exists(p) else None
J=[('plain',{},None),('all_on',dict(old,**{'mods/preloaded/state.toml':S,'language.txt':'es'}),None)]+([('before',{},{'OLDEXE':sys.argv[1]})] if sys.argv[1:] else [])
with T(2) as ex: R={t:(rc,m) for t,rc,m in ex.map(one,J)}
bad=0; a=R['plain'][1]; print(n,'features switched on in the old folder')
for t,(rc,m) in R.items():
    d=-1 if m is None or a is None else int((m!=a).sum()); good=m is not None and (d==0 or t=='before' and d<0x200); bad+=not good; print('ok   ' if good else 'FAULT',t,'exit',rc,'bytes unlike the plain start',d,'scene %02x'%m[0x644] if m is not None else '')
print('faults:',bad); sys.exit(bad>0)
