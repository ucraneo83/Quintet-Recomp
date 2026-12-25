cd /tmp/quintet-work/an; unset KEEP
N=~/quintet/tnrecomp/build-rc/TerranigmaSNESRecomp; O=~/quintet/old/tn_rc8
for v in "$N n1" "$N n2" "$O o1" "$O o2"; do set -- $v; (nice python3 tnw.py $1 m$2 19c g 2>&1 | grep -v Map_) & done; wait
python3 - <<'P'
import glob,os,numpy as np
H=os.path.expanduser('~/quintet/runs/'); R={v:np.fromfile(glob.glob(H+f'tnw_{v}/dump/19cc.wram.bin')[0],np.uint8) for v in ('mn1_g','mn2_g','mo1_g','mo2_g')}
R['full run, build 9']=np.fromfile(glob.glob(H+'tnw_r9_g06/dump/19cc.wram.bin')[0],np.uint8); R['full run, build 7']=np.fromfile(glob.glob(H+'tnw_r7_g06/dump/19cc.wram.bin')[0],np.uint8)
for k,m in R.items(): print(k,'slot 14:',[int(x) for x in m[0xa38:0xa3c]],'| bytes differing from build 7:',int((m!=R['full run, build 7']).sum()))
P
