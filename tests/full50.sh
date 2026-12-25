cd /tmp/quintet-work/an/rc
export TERRA_SPEED=50 WIDE=1 SUB=1; bash ../t2.sh tn 32 6 2>&1 | grep -v " exit 0" | cut -c1-1500
