# tests the finished packages: script pictures, and the music's beat, on Windows and Linux
A=/tmp/quintet-work; F=$A/$1; mkdir -p $F; cd $F; printf 'turbo on\nwait 1500\nquit\n' > mus.txt
cat > lin.sh <<EOF
A=/tmp/quintet-work; D=~/quintet/$1; mkdir -p \$D/d_sb; cd \$D; tar xzf /tmp/quintet-repo/release/SoulBlazer-SteamDeck.tar.gz; cd SoulBlazer-SteamDeck; export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_RENDER_DRIVER=software
SNESRECOMP_DUMP_DIR=\$D/d_sb timeout 150 ./SoulBlazerSNESRecomp --no-launcher --rom \$A/ziproms/sb.zip --script \$A/win/run/sb.txt > ../sb.log 2>&1; echo "linux package exit \$? \$(objdump -T SoulBlazerSNESRecomp | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1)"
SNESRECOMP_DSP_LOG=1 timeout 150 ./SoulBlazerSNESRecomp --no-launcher --rom \$A/ziproms/sb.zip --script \$A/$1/mus.txt > \$A/$1/muslin.log 2>&1
EOF
w(){ mkdir -p d_sb; unzip -q -o /tmp/quintet-repo/release/SoulBlazer-Windows.zip; cd SoulBlazer-Windows; export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy SDL_RENDER_DRIVER=software; Z="$(cygpath -w $A/ziproms/sb.zip)"
 SNESRECOMP_DUMP_DIR="$(cygpath -w $F/d_sb)" timeout 170 ./SoulBlazerSNESRecomp.exe --no-launcher --rom "$Z" --script "$(cygpath -w $A/win/run/sb.txt)" > ../sb.log 2>&1; echo "windows package exit $?"
 SNESRECOMP_DSP_LOG=1 timeout 170 ./SoulBlazerSNESRecomp.exe --no-launcher --rom "$Z" --script "$(cygpath -w $F/mus.txt)" > ../muswin.log 2>&1; }
wsl.exe -e bash -c "bash /tmp/quintet-work/$1/lin.sh" & (w) & wait
cat > mk.py <<'P'
import sys,os
S=os.path.dirname(os.path.abspath(__file__))+'/'
for n in ('win','lin'):
    K=[(int(f[3]),int(f[2],16)) for f in (l.split() for l in open(S+f'mus{n}.log',errors='replace') if l.startswith('[pl] SE')) if f[4]=='4C' and int(f[2],16)]
    b=[c/1024000 for c,v in K if 5.3<c/1024000<20]; beat=.1139; o=[abs((y-x)/beat-round((y-x)/beat)) for x,y in zip(b,b[1:])]; print(n,'music: gaps off the beat',sum(q>.1 for q in o),'of',len(o))
P
wsl.exe -e bash -c "python3 /tmp/quintet-work/$1/mk.py; cd ~/quintet/$1; for f in \$(ls d_sb | grep -E 'wram.bin|fb.bgrx'); do echo \"\$f differing bytes: \$(cmp -l d_sb/\$f /tmp/quintet-work/$1/d_sb/\$f | wc -l)\"; done"
