# finished packages: $1 = win | lin
A=/tmp/quintet-work; R=/tmp/quintet-repo/release
export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_RENDER_DRIVER=software
if [ $1 = win ]; then A=/c/${A#/mnt/c/}; R=/d/${R#/mnt/d/}; W=$A/t10/win; p(){ cygpath -w "$1"; }; else W=~/quintet/t10; p(){ echo "$1"; }; fi
rm -rf "$A/t10/win_old"; mkdir -p $W; cd $W
one(){ # name package exe rom tag script [config]
  d=$W/$5; rm -rf "$W/$5"; mkdir -p $d/dump; cd $d; if [ $T = win ]; then unzip -q $R/$2-Windows.zip; cd $2-Windows; x=$3.exe; else tar xzf $R/$2-SteamDeck.tar.gz; cd $2-SteamDeck; x=$3; fi
  [ -n "$7" ] && cp $A/t10/$7 config.ini
  SNESRECOMP_DSP_LOG=1 SNESRECOMP_DUMP_DIR="$(p $d/dump)" $8 timeout 280 ./$x --no-launcher --rom "$(p $A/ziproms/$4.zip)" --script "$(p $6)" > ../log.txt 2>&1; echo "$T $5 exit $? | save files: $(ls -l saves 2>/dev/null | awk 'NR>1{print $5,$NF}' | tr '\n' ' ') | $(grep -c 'written to disk' ../log.txt) disk writes"; }
T=$1
one x SoulBlazer SoulBlazerSNESRecomp sb rest $A/t10/rest.txt sbcfg.ini &
one x SoulBlazer SoulBlazerSNESRecomp sb sb $A/win/run/sb.txt &
one x SoulBlazer SoulBlazerSNESRecomp sb mus $A/t10/mus.txt &
one x IllusionOfGaia GaiaSNESRecomp iog menu $A/t10/menu.txt gmcfg.ini &
one x IllusionOfGaia GaiaSNESRecomp iog iog $A/win/run/iog.txt &
wait
