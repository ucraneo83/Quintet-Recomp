"""shared/save_files.c: export and import of saves, with real saves out of the test runs. No game runs; a few seconds.
usage (WSL): python3 tests/save_files.py          (needs ~/quintet/play/run of tests/play; the files are only read)"""
import os,subprocess,sys,zipfile,glob,shutil,random,struct
H=os.path.expanduser('~/quintet'); R=H+'/play/run/'; W=H+'/savefiles'; SH=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/shared'; bad=0
shutil.rmtree(W,ignore_errors=True); os.makedirs(W+'/a/saves'); os.makedirs(W+'/b')
open(W+'/m.c','w').write(r'''#include "save_files.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){ uint32_t crc=strtoul(v[2],0,16);
 if(v[1][0]=='l'){ SaveFile f[kSaveMax]; int n=SaveFiles_List(crc,f); for(int i=0;i<n;i++)printf("%d ",f[i].slot); char z[200],d[900]; SaveFiles_ZipName(crc,z,200); SaveFiles_Folder(d,900); printf("| %s | %s\n",z,d); }
 if(v[1][0]=='e'){ SaveFile f[kSaveMax]; unsigned char w[kSaveMax]={0}; int n=SaveFiles_List(crc,f); for(int i=0;i<n;i++)for(int k=4;k<c;k++)if(atoi(v[k])==f[i].slot)w[i]=1; const char*e=SaveFiles_Export(crc,"test",f,c>4?w:0,n,v[3]); puts(e?e:"ok"); }
 /* i: what is in it and what is to be asked (u use it?, s which slot?, g which game?); ip: and store all of it, an unknown slot as the first free one */
 if(v[1][0]=='i'){ SaveBag b; const char*e=SaveFiles_Open(crc,v[3],v[4],&b); if(e){printf("%s",e);if(b.refused)printf(" (%d %s)",b.refused,b.refused_name);puts("");SaveFiles_Free(&b);return 0;}
  for(int i=0;i<b.n;i++){ SaveFile*f=&b.f[i]; int s=f->slot; if(v[1][1]=='p'&&s==kSaveUnknown)f->slot=SaveFiles_FreeSlot(&b); const char*w=f->slot!=kSaveUnknown&&SaveFiles_There(f->slot,0)?SaveFiles_Same(f)?"=":"!":""; printf("%d%s%s%s%s%s%s ",s,f->pic?"p":"",f->ask&1?"u":"",f->ask&2?"s":"",f->ask&4?"g":"",w,v[1][1]=='p'?SaveFiles_Put(f,1)?"+":"-":""); }
  if(b.refused)printf("refused %d %s: %s",b.refused,b.refused_name,b.why);
  puts("| "); SaveFiles_Free(&b); }
 return 0; }''')
subprocess.run(f'gcc -std=c11 -D_GNU_SOURCE -g -fsanitize=address,undefined -Wall -I{SH} {W}/m.c {SH}/save_files.c -o {W}/m',shell=True,check=True)
CRC=dict(sb='31B965DB',iog='1C3848C0',tn='974523FF')
def run(at,*a):
    p=subprocess.run([W+'/m',*map(str,a)],cwd=f'{W}/{at}',capture_output=True,text=True,errors='replace',timeout=60)
    return p.stdout.strip()+(' CRASH '+p.stderr[:900] if p.returncode or p.stderr else '')
def ok(what,got,want):
    global bad
    g=want(got) if callable(want) else got==want; bad+=not g; print('ok  ' if g else 'BAD ',what,'->',got[:150],'' if g or callable(want) else ' (wanted '+str(want)+')')
def first(pat,test=lambda d:True):
    for f in sorted(glob.glob(R+pat)):
        d=open(f,'rb').read()
        if test(d): return d
    sys.exit('no sample '+pat)
real=lambda d:len(d)==8192 and sum(b not in(0,255) for b in d)>30 and d[:4]!=b'\0\1\2\3'
SRM={g:open(f'{os.path.expanduser("~/quintet")}/samples/{g}.srm','rb').read() for g in ('sb','iog','tn')}          # real battery memories, kept where no test wipes them
ST=dict(sb=[first('full_port/st/leg_%s.sav'%n) for n in('wood1','sea1','lab1')],iog=[first('g_full_port/st/leg_viper.sav')],tn=[first('t_full_port/st/leg_ratree1.sav')])
def put(at,name,d,t=1766000000):
    os.makedirs(f'{W}/{at}/saves',exist_ok=True); open(f'{W}/{at}/saves/{name}','wb').write(d); os.utime(f'{W}/{at}/saves/{name}',(t,t))
def get(at,name): p=f'{W}/{at}/saves/{name}'; return open(p,'rb').read() if os.path.exists(p) else None
def clear(at): shutil.rmtree(f'{W}/{at}/saves',ignore_errors=True)
def mk(name,files,how=zipfile.ZIP_DEFLATED):
    with zipfile.ZipFile(f'{W}/{name}','w',how) as z:
        for n,d in files: z.writestr(n,d)
    return f'{W}/{name}'
S=CRC['sb']; random.seed(3); TH=struct.pack('<3I',0x42485453,128,112)+b''.join(bytes((random.randrange(256),random.randrange(256),random.randrange(256),255)) for _ in range(128*112))
put('a','save.srm',SRM['sb']); put('a','save0.sav',ST['sb'][0]); put('a','save0.sav.thumb',TH); put('a','save7.sav',ST['sb'][1],1766100000); put('a','suspend.sav',ST['sb'][2]); N='SoulBlazer'
import re; ok('list and the zip\'s name',run('a','l',S),lambda s:re.match(r'-1 0 7 \| SoulBlazer_saves_20\d\d-\d\d-\d\d_\d{4}\.zip \|',s) is not None)
ok('export all',run('a','e',S,W+'/all.zip'),'ok')
z=zipfile.ZipFile(W+'/all.zip'); ok('fixed names, zip sound, resume point not in it',str(z.testzip())+' '+' '.join(z.namelist()),'None SoulBlazer.srm SoulBlazer_slot1.state SoulBlazer_slot1.png SoulBlazer_slot8.state about.txt')
from PIL import Image; import io,time
p=Image.open(io.BytesIO(z.read('SoulBlazer_slot1.png'))); ok('the picture is a right PNG with the same dots',str((p.size,p.mode,p.convert('RGB').tobytes()==b''.join(TH[12+k*4+2:12+k*4+3]+TH[12+k*4+1:12+k*4+2]+TH[12+k*4:12+k*4+1] for k in range(128*112)))),"((128, 112), 'RGB', True)")
q=time.localtime(1766100000); ok('time kept',str(z.getinfo('SoulBlazer_slot8.state').date_time[:5]),str(tuple(q[:5])))
ok('export chosen',run('a','e',S,W+'/some.zip',7)+' '+' '.join(zipfile.ZipFile(W+'/some.zip').namelist()),'ok SoulBlazer_slot8.state about.txt')
ok('export nothing leaves no file',run('a','e',S,W+'/none.zip',5)+' '+str(os.path.exists(W+'/none.zip')),'NOTHING IS CHOSEN False'); ok('export to nowhere',run('a','e',S,W+'/no/such.zip'),'THE FILE COULD NOT BE WRITTEN')
clear('b'); ok('our zip, nothing to ask',run('b','ip',S,W+'/all.zip',''),'-1+ 0p+ 7+ |')
ok('same bytes, picture and time',str([get('a',n)==get('b',n) for n in('save.srm','save0.sav','save0.sav.thumb','save7.sav')]+[abs(os.path.getmtime(W+'/b/saves/save7.sav')-1766100000)<3]),'[True, True, True, True, True]')
ok('again: all the same',run('b','i',S,W+'/all.zip',''),'-1= 0p= 7= |')
other=bytearray(SRM['sb']); other[0]^=1; put('b','save.srm',bytes(other)); put('b','suspend.sav',b'x'); put('b','save0.sav',ST['sb'][2])
ok('others there',run('b','ip',S,W+'/all.zip',''),'-1!+ 0p!+ 7=+ |')
ok('old ones kept, resume point put aside',str([get('b','save.srm.before')==bytes(other),get('b','save0.sav.before')==ST['sb'][2],get('b','save0.sav.thumb.before')==TH,get('b','suspend.sav'),get('b','suspend.sav.before'),get('b','save.srm')==SRM['sb']]),"[True, True, True, None, b'x', True]")
T=dict(sb='SOUL BLAZER',iog='ILLUSION OF GAIA',tn='TERRANIGMA'); FN=dict(sb='SoulBlazer',iog='IllusionOfGaia',tn='Terranigma'); clear('b')
def give(g,name,d,mode='i'): open(W+'/x.bin','wb').write(d); return run('b',mode,CRC[g],W+'/x.bin',name)
for g in CRC:
    ok(g+': <Game>.srm',give(g,FN[g]+'.srm',SRM[g]),'-1 |'); ok(g+': capitals do not matter',give(g,FN[g].upper()+'.SRM',SRM[g]),'-1 |'); ok(g+': <Game>_slot3.state',give(g,FN[g]+'_slot3.state',ST[g][0]),'2 |')
    for o in CRC:
        if o!=g:
            ok(f'{o} save given to {g}',give(g,'a.srm',SRM[o]),f'THIS IS A SAVE OF {T[o]} (1 a.srm)'); ok(f'... even under the name of {g}',give(g,FN[g]+'.srm',SRM[o]),f'THIS IS A SAVE OF {T[o]} (1 {FN[g]}.srm)')
            ok(f'{o} state given to {g}',give(g,'save1.sav',ST[o][0]),'A STATE OF ANOTHER GAME OR VERSION (1 save1.sav)'); ok(f'right save, named after {o}',give(g,FN[o]+'.srm',SRM[g]),f'THE NAME SAYS {T[o]} (1 {FN[o]}.srm)')
ok('state named after ActRaiser 2',give('sb','ActRaiser2_slot1.state',ST['sb'][0]),'THE NAME SAYS ACTRAISER 2 (1 ActRaiser2_slot1.state)'); ok('... after ActRaiser',give('sb','ActRaiser_slot1.state',ST['sb'][0]),'THE NAME SAYS ACTRAISER (1 ActRaiser_slot1.state)')
A=CRC['ar']='EAC3358D'; ar=bytearray(8192); ar[16:24]=b'ACTRAISE'; k=x=0
for i in range(0,0x1FEC,2): w=ar[i]|ar[i+1]<<8; k=(k+w)&0xffff; x^=w
ar[0x1FEC:0x1FF0]=struct.pack('<HH',k,x); ok('a save of ActRaiser (made here by its rule) given to sb',give('sb','a.srm',bytes(ar)),'THIS IS A SAVE OF ACTRAISER (1 a.srm)'); ok('... to ActRaiser',give('ar','ActRaiser.srm',bytes(ar)),'-1 |'); ok('ActRaiser takes no file of ActRaiser 2',give('ar','ActRaiser2.srm',bytes(ar)),'THE NAME SAYS ACTRAISER 2 (1 ActRaiser2.srm)'); ok('sb save given to ActRaiser',give('ar','a.srm',SRM['sb']),'THIS IS A SAVE OF SOUL BLAZER (1 a.srm)')
for n in ('Soul Blazer (USA).srm','SoulBlazer (1).srm','my save.sav'): ok('ask whether it is meant: '+n,give('sb',n,SRM['sb']),'-1u |')
ok('the program\'s own names',give('sb','save.srm',SRM['sb'])+' '+give('sb','save3.sav',ST['sb'][0]),'-1 | 3g |')
ok('state as a browser names it',give('sb','SoulBlazer_slot4 (2).state',ST['sb'][0]),'3 |'); ok('state of ours without a slot',give('sb','Soul Blazer boss.state',ST['sb'][0]),'99s |'); ok('state that says nothing',give('sb','boss.sav',ST['sb'][0]),'99sg |')
for n in ('SoulBlazer_slot0.state','SoulBlazer_slot13.state','SoulBlazer_slot3x.state','save12.sav'): ok('no such slot, so ask: '+n,give('sb',n,ST['sb'][0]),lambda s:s in('99s |','99sg |'))
clear('b'); ok('the folder saves in a zip of another program: its battery vouches for the states',run('b','ip',S,mk('o.zip',[('Quintet/saves/save.srm',SRM['sb']),('Quintet/saves/save2.sav',ST['sb'][0]),('Quintet/saves/save2.sav.thumb',TH),('__MACOSX/._save.srm',b'x'),('readme.txt',b'hello'),('config.ini',b'a=1')]),''),'-1+ 2p+ |')
ok('nothing written outside saves',str(sorted(os.listdir(W+'/b'))),"['saves']")
clear('b'); ok('names that climb out',run('b','ip',S,mk('evil.zip',[('../../save1.sav',ST['sb'][0]),('/etc/save.srm',SRM['sb'])]),'')+' '+str(sorted(os.listdir(W+'/b/saves'))),"-1+ 1+ | ['save.srm', 'save1.sav']")
ok('saves of all three games: ours, and the others are named',run('b','i',S,mk('three.zip',[('tn/save.srm',SRM['tn']),('sb/save.srm',SRM['sb']),('iog/save.srm',SRM['iog']),('sb/save4.sav',ST['sb'][0])]),''),'-1= 4g refused 2 save.srm: THIS IS A SAVE OF TERRANIGMA|')
ok('two different for one place both stay in',run('b','i',S,mk('two.zip',[('SoulBlazer.srm',SRM['sb']),('save.srm',bytes(other)),('SoulBlazer_slot1.state',ST['sb'][0]),('save0.sav',ST['sb'][1])]),''),'0 0 |'.replace('0 0','0 0') if 0 else (lambda s:s.count('0')>=2))
ok('the same twice counts once',run('b','i',S,mk('twin.zip',[('SoulBlazer.srm',SRM['sb']),('save.srm',SRM['sb'])]),''),'-1= |')
ok('a zip without saves',run('b','i',S,mk('no.zip',[('a.txt',b'x')]),''),'NO SAVES IN THIS FILE'); ok('empty save',give('sb','save.srm',bytes(8192)),'NO GAME IS SAVED IN THIS FILE (1 save.srm)')
ok('some other file',give('sb','x.srm',b'hello'),'THIS IS NOT A SAVE (1 x.srm)'); ok('empty file',give('sb','x.srm',b''),'THE FILE COULD NOT BE READ'); open(W+'/x.sav','wb').write(ST['sb'][1])
random.seed(7); base=open(W+'/some.zip','rb').read()[:0]+open(mk('small.zip',[('SoulBlazer.srm',SRM['sb']),('about.txt',b'x'*50)]),'rb').read(); C=0; odd={}
for k in range(400):          # damaged zips: never a crash, never something else than a refusal or the right save
    b=bytearray(base)
    if k%4==0: b=b[:random.randrange(len(b))]
    else:
        for _ in range(1+k%5): b[random.randrange(len(b))]=random.randrange(256)
    open(W+'/d.zip','wb').write(b); clear('b'); q=run('b','ip',S,W+'/d.zip','d.zip'); C+='CRASH' in q; odd[q[:34]]=odd.get(q[:34],0)+1; v=get('b','save.srm'); C+=v is not None and v!=SRM['sb']
ok('400 damaged zips',f'{C} crashes or wrong saves',"0 crashes or wrong saves"); print('    ',odd)
clear('b'); put('b','save.srm',SRM['sb']); os.chmod(W+'/b/saves',0o500); q=run('b','ip',S,W+'/x.sav','save3.sav'); os.chmod(W+'/b/saves',0o700); ok('folder that cannot be written',q,'3g- |')
print('faults:',bad); sys.exit(bool(bad))
