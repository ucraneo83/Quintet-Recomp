mkdir -p ~/quintet/tools/debs ~/quintet/tools/rust && cd ~/quintet/tools/debs
P=$(apt-get -s install cargo 2>/dev/null | awk '/^Inst/{print $2}'); echo "$P" | tr '\n' ' '
timeout 200 apt-get download $P 2>&1 | tail -2
ls -la *.deb | awk '{print $5,$9}'
# verify against the signed apt index before unpacking
for d in *.deb; do n=$(dpkg-deb -f $d Package); v=$(dpkg-deb -f $d Version); w=$(apt-cache show $n=$v | awk '/^SHA256:/{print $2;exit}'); h=$(sha256sum $d | cut -d' ' -f1); [ "$w" = "$h" ] && echo "ok $n" || { echo "BAD $n"; exit 1; }; dpkg-deb -x $d ../rust; done
cat > ~/quintet/env.sh <<'X'
R=$HOME/quintet/tools/rust/usr
export PATH=$R/lib/rust-1.93/bin:$R/bin:$PATH LD_LIBRARY_PATH=$R/lib/x86_64-linux-gnu:$R/lib/rust-1.93/lib CARGO_HOME=$HOME/quintet/tools/cargo-home CARGO_BUILD_JOBS=3
X
. ~/quintet/env.sh; rustc --version; cargo --version
cd ~/quintet/soulblazerecomp && time nice -n 15 bash tools/regen.sh --rom ~/quintet/roms/sb_us.sfc --no-verify > ~/quintet/regen.log 2>&1; tail -25 ~/quintet/regen.log
ls -la src/gen | head; ls src/gen | wc -l; du -sh src/gen; git status --short
