# finished Terranigma package with a tone pack: title music. $1 = win | lin
A=/tmp/quintet-work; R=/tmp/quintet-repo/release; export SDL_VIDEODRIVER=dummy SDL_RENDER_DRIVER=software SDL_AUDIODRIVER=disk
if [ $1 = win ]; then A=/c/${A#/mnt/c/}; R=/d/${R#/mnt/d/}; W=$A/t10/win; p(){ cygpath -w "$1"; }; else W=~/quintet/t10; p(){ echo "$1"; }; fi
d=$W/tnmsu; mkdir -p $d; cd $d; if [ $1 = win ]; then unzip -qo $R/Terranigma-Windows.zip; cd Terranigma-Windows; x=TerranigmaSNESRecomp.exe; else tar xzf $R/Terranigma-SteamDeck.tar.gz; cd Terranigma-SteamDeck; x=TerranigmaSNESRecomp; fi
mkdir -p msu1; cp $A/an/tnpack/*.pcm msu1/
SDL_DISKAUDIOFILE="$(p $d/audio.raw)" timeout 200 ./$x --no-launcher --rom "$(p $A/ziproms/tn.zip)" --script "$(p $A/an/tpk.txt)" > ../log.txt 2>&1; echo "$1 exit $? | $(grep -c "\[msu1\] song" ../log.txt) songs started | $(grep -m1 host_report ../log.txt | cut -c14-60)"
