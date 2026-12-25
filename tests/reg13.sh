cd /tmp/quintet-work/an
for k in 0 1 2; do nice python3 audsb.py $k 2>&1 | grep -v Map_ & done; wait
python3 -c "
import json,os
H=os.path.expanduser('~/quintet/runs/'); R=sum((json.load(open(H+f'aw_{k}.json')) for k in range(3)),[]); print('sb maps',len(R),'native part differs <1%:',sum(1 for r in R if r[1]<1))"
echo SBREG
cd ~/quintet/runs; rm -rf goamold; mkdir goamold; mv goam_* goamold/ 2>/dev/null; cd - > /dev/null
seq 0 11 | nice xargs -P4 -n1 python3 goam.py | tr "\n" " "; python3 goamc.py; echo IOGREG
rm -rf ~/quintet/tnw_r9 ~/quintet/runs/tnw_r9_*; mkdir ~/quintet/tnw_r9; cp -r ~/quintet/tnrecomp/build-rc/{assets,mods,TerranigmaSNESRecomp} ~/quintet/tnw_r9/; export KEEP=1
sed -n '1p;4p;7p;10p' ~/quintet/tnlist | sed "s/^new/r9/" | nice xargs -P4 -L1 sh -c 'python3 tnw.py x "$0" "$2" "$3"' 2>&1 | grep -v Map_
python3 tnd2.py r9 r8; echo REGDONE
