cd /tmp/quintet-work/an; export KEEP=1
sed 's/timeout=600/timeout=2400/' tnw.py > tnw_long.py; rm -rf ~/quintet/runs/tnw_r9_*
L=$(sed -n '1p' ~/quintet/tnlist | awk '{print $3}' | cut -d, -f1-14)
python3 tnw_long.py x r9 $L g00 2>&1 | grep -v Map_; python3 tnd2.py r9 r8; echo TNREG
sed 's/timeout=300)/timeout=2400)/' wide2.py > wide2b.py
python3 - <<'P'
import sys,os,json,port as pp
pp.EXE=os.path.expanduser('~/quintet/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'); H=pp.H
import wide2b
old={r[0]:r for k in range(3) for r in json.load(open(H+f'/runs/aw_{k}.json'))} if 0 else {}
P
python3 - <<'P'
import sys,os,json,port as pp
pp.EXE=os.path.expanduser('~/quintet/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'); H=pp.H
base={}
for k in range(3):
    for r in json.load(open(H+f'/runs/aw_{k}.json')): base[r[0]]=r[1]
import wide2b
wide2b.main(0,6,'ax'); R=json.load(open(H+'/runs/ax_0.json'))
print('sb maps',len(R),'| same result as build 10 (within 0.5):',sum(1 for r in R if abs(r[1]-base.get(r[0],-99))<=0.5),'|',[(r[0],r[1],base.get(r[0])) for r in R])
P
echo REG2DONE
