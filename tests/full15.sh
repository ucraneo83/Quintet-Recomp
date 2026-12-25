# full map comparisons of the published builds, started when the machine is free, with long time limits
cd /tmp/quintet-work/an; n=0; t0=$(date +%s)
while [ $n -lt 3 ]; do l=$(cut -d. -f1 /proc/loadavg); if [ $l -lt 6 ]; then n=$((n+1)); else n=0; fi; [ $n -lt 3 ] && sleep 60; done
echo "free after $(( ($(date +%s)-t0)/60 )) min, $(date +%H:%M)"
cmp ~/quintet/tnw_r9/TerranigmaSNESRecomp ~/quintet/tnrecomp/build-rc/TerranigmaSNESRecomp && echo "terranigma program is the published one"
export KEEP=1; sed 's/timeout=600/timeout=3000/' tnw.py > tnw_long.py; rm -rf ~/quintet/runs/tnw_r9_g*
sed "s/^new/r9/" ~/quintet/tnlist | nice -n 19 xargs -P3 -L1 sh -c 'python3 tnw_long.py x "$0" "$2" "$3"' 2>&1 | grep -v Map_
python3 tnd2.py r9 r7; echo "TNFULL $(date +%H:%M)"
sed 's/timeout=500/timeout=3000/' goam.py > goam_long.py; rm -rf ~/quintet/runs/goam_*
seq 0 11 | nice -n 19 xargs -P3 -n1 python3 goam_long.py | tr "\n" " "; python3 goamc.py; echo "IOGFULL $(date +%H:%M)"
sed 's/timeout=300)/timeout=3000)/' wide2.py > wide2b.py
cat > sbfull.py <<'P'
import sys,os,port as pp
pp.EXE=os.path.expanduser('~/quintet/soulblazerecomp/build-rc/SoulBlazerSNESRecomp')
import wide2b; wide2b.main(int(sys.argv[1]),3,'ay')
P
rm -f ~/quintet/runs/ay_*.json; for k in 0 1 2; do nice -n 19 python3 sbfull.py $k 2>&1 | grep -v Map_ & done; wait
python3 - <<'P'
import json,os
H=os.path.expanduser('~/quintet/runs/'); L=lambda t:{r[0]:r[1] for k in range(3) for r in json.load(open(H+f'{t}_{k}.json'))}
a,b=L('ay'),L('aw'); d=[(i,b.get(i),a[i]) for i in a if abs(a[i]-b.get(i,-99))>0.5]
print('sb maps',len(a),'| under 1 % against the original:',sum(1 for v in a.values() if v<1),'before',sum(1 for v in b.values() if v<1),'| changed by more than 0.5:',len(d),d)
P
echo "FULLDONE $(date +%H:%M)"
