. ~/quintet/env.sh 2>/dev/null; cd ~/quintet
b(){ ( cd $1 && nice -n 5 cmake --build $2 -j3 > ~/quintet/bld_$1_$2.log 2>&1; echo "$1 $2 exit $?"; grep -E "error|warning: (impl|unused)" ~/quintet/bld_$1_$2.log | head -8 ); }
for g in ${G:-soulblazerecomp babel tnrecomp}; do b $g ${B:-build-rc} & done; wait
