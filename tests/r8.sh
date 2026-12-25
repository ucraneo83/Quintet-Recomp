. ~/quintet/env.sh 2>/dev/null; cd ~/quintet/tnrecomp; echo -n 0.2.0-rc8 > VERSION
for b in build-rc build-win; do cmake $b > /dev/null 2>&1; nice cmake --build $b -j5 > ~/quintet/bld_tnrecomp_$b.log 2>&1; echo "tn $b exit $?"; done
cd /tmp/quintet-work/an
# without a pack the game must be as build 7: four groups of maps against the build 7 run
rm -rf ~/quintet/tnw_r8 ~/quintet/runs/tnw_r8_*; mkdir ~/quintet/tnw_r8; cp -r ~/quintet/tnrecomp/build-rc/{assets,mods,TerranigmaSNESRecomp} ~/quintet/tnw_r8/; export KEEP=1
sed -n '1p;4p;7p;10p' ~/quintet/tnlist | sed "s/^new/r8/" | nice xargs -P4 -L1 sh -c 'python3 tnw.py x "$0" "$2" "$3"' 2>&1 | grep -v Map_
python3 tnd2.py r8 r7
# tracks.txt: song 4 from track 20, once
python3 - <<'P'
import re
s=open('tmsu.py').read(); s=s.replace("PL={p[0]:p for p in places('tn')}","open(b+'/msu1/tracks.txt','w').write('# test\\n4 20 once\\n')\nPL={p[0]:p for p in places('tn')}",1); open('tmsu_t.py','w').write(s)
P
python3 tmsu_t.py tr ~/quintet/tnrecomp/build-rc/TerranigmaSNESRecomp 147 2>&1 | grep -v Map_ | cut -c1-700; echo R8DONE
