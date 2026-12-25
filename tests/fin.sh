# final Terranigma program through the 340 maps, then flicker test
cd /tmp/quintet-work/an
rm -rf ~/quintet/tnw_fin ~/quintet/runs/tnw_fin_*; mkdir ~/quintet/tnw_fin; cp -r ~/quintet/tnrecomp/build-rc/{assets,mods,TerranigmaSNESRecomp} ~/quintet/tnw_fin/; export KEEP=1
grep "^new" /tmp/tnlist | sed "s/^new/fin/" | nice xargs -P4 -L1 sh -c 'python3 tnw.py x "$0" "$2" "$3"' 2>&1 | grep -v Map_
python3 tnd.py old fin; python3 seam3.py fin
for j in "0 147,192,1d4" "1 78,a3,108" "2 1a8,1f2,23a" "3 1c0,4e,254"; do set -- $j; python3 flickt.py $1 $2 & done; wait; echo FINDONE
