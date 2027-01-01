S=/tmp/quintet-work; mkdir -p ~/quintet/final && cd ~/quintet/final
for x in "sb SoulBlazer SoulBlazerSNESRecomp sb_us" "iog IllusionOfGaia GaiaSNESRecomp iog_us" "tn Terranigma TerranigmaSNESRecomp tn_eu"; do set -- $x; tar xzf /tmp/quintet-repo/release/$2-SteamDeck.tar.gz; mkdir -p d_$1; ( cd $2-SteamDeck; SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_RENDER_DRIVER=software SNESRECOMP_DUMP_DIR=$HOME/quintet/final/d_$1 timeout 120 ./$3 --no-launcher --rom ~/quintet/roms/$4.sfc --script $S/win/run/$1.txt > ../$1.log 2>&1; echo "linux $2 exit $? glibc $(objdump -T $3 | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1)" ) & done; wait
python3 - <<'P'
import numpy as np,os
S='/tmp/quintet-work/final3/dump/'; H=os.path.expanduser('~/quintet/final/d_')
for g in ('sb','iog','tn'):
    print(g,{f'{t}.{x}':int((np.fromfile(f'{S}{g}/{t}.{x}',np.uint8)!=np.fromfile(f'{H}{g}/{t}.{x}',np.uint8)).sum()) for t in 'ab' for x in ('wram.bin','fb.bgrx')},'(bytes that differ between Windows and Linux)')
P
P=/tmp/quintet-repo; mkdir -p $P/patches $P/tests $P/docs
for x in "soulblazerecomp SoulBlazer" "babel IllusionOfGaia" "tnrecomp Terranigma"; do set -- $x; cd ~/quintet/$1; b=$(git rev-parse --short origin/HEAD); git diff origin/HEAD -- . ':!snesrecomp' > $P/patches/$2.patch; [ -e snesrecomp/.git ] && { git -C snesrecomp diff > $P/patches/$2-snesrecomp.patch; git -C recomp-ui diff > $P/patches/$2-recomp-ui.patch; } || git diff origin/HEAD -- snesrecomp >> $P/patches/$2.patch; git status --short | grep '^??' | grep -v build | head -5; echo "$2 upstream commit $b, patch lines $(cat $P/patches/$2*.patch | wc -l)"; done
cp ~/quintet/rc/glibc_compat.h ~/quintet/tools/win/toolchain.cmake $P/patches/; cp $S/an/{port,start,boss_lib,tour,acc,wide2,w2rep,g,tour2,rep2,tndoors,iogng,iogfz,fz2,pngr,pack,winscripts}.py $S/an/{cmp.cpp,rc1.sh,win1.sh,getrust.sh,t2.sh} $P/tests/; ls $P $P/release $P/patches
