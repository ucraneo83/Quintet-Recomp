cd /tmp/quintet-work/an; rm -f ~/quintet/runs/aud_*.json
export SUB=2; seq 0 11 | nice xargs -P4 -I{} python3 audfull.py tn tnrecomp/build-rc {} 12 2>&1 | grep -v Map_; unset SUB; python3 audsum.py tn; echo TNDONE
seq 0 5 | nice xargs -P4 -I{} python3 audfull.py iog babel/build-rc {} 6 2>&1 | grep -v Map_; python3 audsum.py iog; echo IOGDONE
for k in 0 1 2; do nice python3 audsb.py $k 2>&1 | grep -v Map_ & done; wait
python3 -c "
import json,os
H=os.path.expanduser('~/quintet/runs/'); R=sum((json.load(open(H+f'aw_{k}.json')) for k in range(3)),[]); print('sb maps',len(R),'native part differs <1%:',sum(1 for r in R if r[1]<1),'worst',sorted(R,key=lambda r:-r[1])[:8])"
echo SBDONE
nice python3 vic3.py ~/quintet/soulblazerecomp/build-rc/SoulBlazerSNESRecomp ~/quintet/runs/norm_new.sav a9 2>&1 | grep -v Map_ | cut -c1-330; echo AUDDONE
