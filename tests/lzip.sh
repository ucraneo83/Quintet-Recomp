A=/tmp/quintet-work; Z=$A/ziproms
python3 - <<'P'
import zipfile
Z='/tmp/quintet-work/ziproms/'; R='/tmp/quintet-repo/roms/'
a=open(R+'soulblazer/Soul Blazer (USA).sfc','rb').read(); b=open(R+'gaia/Illusion of Gaia (USA).sfc','rb').read()
with zipfile.ZipFile(Z+'two games.zip','w',zipfile.ZIP_DEFLATED) as z: z.writestr('a.sfc',a); z.writestr('b.sfc',b)
P
shot(){ t=$1; src=$2; exe=$3; rom=$4; d=~/quintet/ziptest/l_$t; rm -rf ~/quintet/ziptest/l_$t; cp -r ~/quintet/$src/build-rc $d; cd $d; echo "$rom" > rom.cfg; HOME=$d SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=x11 LNG_SHOT=$d/s.ppm timeout 40 ./$exe --launcher > log.txt 2>&1; ls -la s.ppm 2>&1 | cut -c20-60; grep -iE 'rom|zip' log.txt | head -4 | cut -c1-200; }
shot sb soulblazerecomp SoulBlazerSNESRecomp $Z/sb.zip & shot iog babel GaiaSNESRecomp $Z/iog.zip ; wait; shot tn tnrecomp TerranigmaSNESRecomp $Z/tn.zip & shot wrong soulblazerecomp SoulBlazerSNESRecomp $Z/iog.zip ; wait; shot two soulblazerecomp SoulBlazerSNESRecomp "$Z/two games.zip" & wait
python3 - <<'P'
import numpy as np,os,sys
sys.path.insert(0,'/tmp/quintet-work/an')
from port import png
H=os.path.expanduser('~/quintet/ziptest/l_'); L=[]
for t in ('sb','iog','tn','wrong','two'):
    p=H+t+'/s.ppm'
    if not os.path.exists(p): print('no picture',t); continue
    b=open(p,'rb').read(); q=b.split(b'\n',3); w,h=map(int,q[1].split()); L.append(np.frombuffer(q[3],np.uint8)[:w*h*3].reshape(h,w,3)); print(t,w,h)
h=min(x.shape[0] for x in L); w=min(x.shape[1] for x in L); png('/tmp/quintet-work/an/lzip.png',np.concatenate([x[:h,:w] for x in L],0))
P
