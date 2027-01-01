A=/tmp/quintet-work; Z=$A/ziproms; mkdir -p $Z; cd $Z
python3 - <<'P'
import zipfile,os
R='/tmp/quintet-repo/roms/'; q={'sb':('soulblazer','Soul Blazer (USA)'),'iog':('gaia','Illusion of Gaia (USA)'),'tn':('terranigma','Terranigma (Europe)')}
for k,(d,n) in q.items():
    with zipfile.ZipFile(k+'.zip','w',zipfile.ZIP_DEFLATED) as z: z.write(f'{R}{d}/{n}.sfc',n+'.sfc')
P
l(){ g=$1; src=$2; exe=$3; for r in zip sfc; do d=~/quintet/ziptest/run_${g}_$r; rm -rf ~/quintet/ziptest/run_${g}_$r; mkdir -p $d/dump; ( cd ~/quintet/$src/build-rc; cp -r . $d/app ); rom=$Z/$g.zip; [ $r = sfc ] && rom=$(ls ~/quintet/roms/${4}.sfc); ( cd $d/app; SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_RENDER_DRIVER=software SNESRECOMP_DUMP_DIR=$d/dump HOME=$d timeout 170 ./$exe --no-launcher --rom $rom --script $A/win/run/$g.txt > ../log.txt 2>&1; echo "linux $g $r exit $?" ) & done; wait; for f in a.wram.bin a.fb.bgrx b.wram.bin b.fb.bgrx; do cmp -s ~/quintet/ziptest/run_${g}_zip/dump/$f ~/quintet/ziptest/run_${g}_sfc/dump/$f && echo -n "$f same; "; done; echo; }
l sb soulblazerecomp SoulBlazerSNESRecomp sb_us & l iog babel GaiaSNESRecomp iog_us & l tn tnrecomp TerranigmaSNESRecomp tn_eu & wait; tail -3 ~/quintet/ziptest/run_*_zip/log.txt | cut -c1-160
