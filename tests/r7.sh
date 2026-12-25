cd /tmp/quintet-work/an; export KEEP=1; rm -rf ~/quintet/runs/tnw_r7_*
grep "^new" ~/quintet/tnlist | sed "s/^new/r7/" | nice xargs -P4 -L1 sh -c 'python3 tnw.py x "$0" "$2" "$3"' 2>&1 | grep -v Map_
python3 tnd2.py r7 fin; python3 seam3.py r7 | head -3 | cut -c1-700; echo R7DONE
