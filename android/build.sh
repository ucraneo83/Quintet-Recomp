#!/bin/bash
# An Android app of one of the three games. In WSL or Linux, with an Android SDK (platform 34), NDK r27 and the SDL2 source:
#   ANDROID_HOME=... SDL2=... SRC=<patched source of the port> bash build.sh sb|iog|tn OUT.apk        (docs/BUILD.md)
# The result is unsigned unless SIGN names a script that is called as: SIGN in.apk out.apk
set -e
here="$(cd "$(dirname "$0")" && pwd)"; g=$1; out=$(realpath -m "$2"); J=${J:-1}; ABI=${ABI:-arm64-v8a}          # ABI=x86_64: for the Android emulator only
case $g in
 sb)  title="Soul Blazer";      romname="Soul Blazer (USA)";       crc=31B965DB; romfile=rom.sfc; exe=SoulBlazerSNESRecomp; label=E76121; stripe=EF8E21;;
 iog) title="Illusion of Gaia"; romname="Illusion of Gaia (USA)";  crc=1C3848C0; romfile=rom.sfc; exe=GaiaSNESRecomp; label=BD8E31; stripe=CEAE42;;
 tn)  title="Terranigma";       romname="Terranigma (Europe, English)"; crc=974523FF; romfile=rom.sfc; exe=TerranigmaSNESRecomp; label=2120D6; stripe=4A49D6;;
 *) echo "sb, iog or tn"; exit 1;;
esac
NDK=${NDK:-$(ls -d "$ANDROID_HOME"/ndk/27.* | tail -1)}; W=${WORK:-$HOME/quintet/android}/$g; ver=$(tr -d '\r\n ' < "$SRC/VERSION"); mkdir -p "$W"
sdl="$W/SDL2"; [ -d "$sdl" ] || cp -r "$SDL2" "$sdl"
# the game as a library; interpreter only, as in the other packages: no code made from the game
cmake -S "$SRC" -B "$W/native" -G Ninja -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" -DANDROID_ABI=$ABI -DANDROID_PLATFORM=android-24 \
  -DANDROID_STL=c++_static -DCMAKE_BUILD_TYPE=Release -DSNESRECOMP_SDL_BACKEND=SDL2 -DSNESRECOMP_SDL3_FETCH=OFF -DSNESRECOMP_INTERPRETER_ONLY=ON \
  -DSNESRECOMP_TOUCH_PAD=OFF -DRECOMP_PERSISTENCE_ZLIB=BUNDLED "-DCMAKE_C_FLAGS=-ffile-prefix-map=$HOME=." "-DCMAKE_CXX_FLAGS=-ffile-prefix-map=$HOME=." "-DCMAKE_SHARED_LINKER_FLAGS=-Wl,-z,max-page-size=16384" \
  -DSDL2_DIR="$here/sdl2" -DQUINTET_SDL2_SOURCE="$sdl" -DCMAKE_FIND_ROOT_PATH_MODE_PACKAGE=BOTH -DCMAKE_POLICY_VERSION_MINIMUM=3.5 $CMAKE_EXTRA
cmake --build "$W/native" -j"$J"
P="$W/project"; rm -rf "$P"; mkdir -p "$P"; cp -r "$here"/{app,build.gradle,settings.gradle,gradle.properties} "$P"; M="$P/app/src/main"
mkdir -p "$M/jniLibs/$ABI" "$M/res/drawable" "$M/assets"; cp -r "$sdl/android-project/app/src/main/java/org" "$M/java/"
"$NDK"/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip --strip-unneeded -o "$M/jniLibs/$ABI/libmain.so" "$W/native/libmain.so"
cp "$here/icons/$g.xml" "$M/res/drawable/icon_art.xml"; cp "$here/icons/$g.xml" "$M/res/drawable/icon.xml"          # our own drawings; before Android 8 the drawing itself
# what lies beside the program in the other packages (fonts, pictures, shaders, mods): taken from a finished Linux build
for d in assets i18n mods licenses; do [ -d "${DATA:?a finished build folder}/$d" ] && cp -r "$DATA/$d" "$M/assets/$d"; done
cp -r "$here/../licenses/." "$M/assets/licenses/"; cp "$sdl/LICENSE.txt" "$M/assets/licenses/LICENSE-SDL2.txt"
python3 "$here/../tests/licences.py" "$M/assets"
if grep -rIlE '/home/|/mnt/' "$M/assets" | grep -q .; then echo "personal paths in the assets"; exit 1; fi
( cd "$P"; gradle --no-daemon --offline --max-workers=2 --console=plain -q -Pgame=$g -Pver="$ver" -Ptitle="$title" -Promname="$romname" -Promcrc=$crc -Promfile=$romfile -Pexe=$exe -Plabel=$label -Pstripe=$stripe -Pabi=$ABI assembleRelease )
a="$P/app/build/outputs/apk/release/app-release-unsigned.apk"; [ -f "$a" ]; mkdir -p "$(dirname "$out")"
if [ -n "$SIGN" ]; then sh "$SIGN" "$a" "$out"; else cp "$a" "$out"; fi
echo "$out $ver $(stat -c %s "$out") bytes"
