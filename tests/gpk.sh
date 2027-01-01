A=/tmp/quintet-work; R=/tmp/quintet-repo/release; export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_RENDER_DRIVER=software
if [ $1 = win ]; then A=/c/${A#/mnt/c/}; R=/d/${R#/mnt/d/}; W=$A/t10/win; p(){ cygpath -w "$1"; }; else W=~/quintet/t10; p(){ echo "$1"; }; fi
rm -rf "$W/iog"; mkdir -p $W/iog/dump; cd $W/iog; if [ $1 = win ]; then unzip -q $R/IllusionOfGaia-Windows.zip; cd IllusionOfGaia-Windows; x=GaiaSNESRecomp.exe; else tar xzf $R/IllusionOfGaia-SteamDeck.tar.gz; cd IllusionOfGaia-SteamDeck; x=GaiaSNESRecomp; fi
SNESRECOMP_DUMP_DIR="$(p $W/iog/dump)" timeout 280 ./$x --no-launcher --rom "$(p $A/ziproms/iog.zip)" --script "$(p $A/an/gpk.txt)" > ../log.txt 2>&1; echo "$1 iog exit $? | $(ls ../dump | wc -l) dumps | deadzone $(grep -h GamepadDeadzone config.ini)"
