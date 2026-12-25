W=~/mgs/mgsone-recomp/.local/windows-sdk; mkdir -p ~/quintet/tools/win; cd ~/quintet/tools/win
[ -d llvm-mingw ] || cp -r $W/toolchain/llvm-mingw-* llvm-mingw; [ -d sdl2 ] || cp -r $W/target sdl2; ls sdl2 sdl2/bin sdl2/lib | head -20; du -sh .
cat > toolchain.cmake <<T
set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR x86_64)
set(R $HOME/quintet/tools/win/llvm-mingw)
set(CMAKE_C_COMPILER \${R}/bin/x86_64-w64-mingw32-clang)
set(CMAKE_CXX_COMPILER \${R}/bin/x86_64-w64-mingw32-clang++)
set(CMAKE_RC_COMPILER \${R}/bin/x86_64-w64-mingw32-windres)
set(CMAKE_FIND_ROOT_PATH $HOME/quintet/tools/win/sdl2 \${R}/x86_64-w64-mingw32)
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
T
cd ~/quintet; for g in soulblazerecomp tnrecomp babel; do ( cd $g; cmake -S . -B build-win -G Ninja -DCMAKE_TOOLCHAIN_FILE=$HOME/quintet/tools/win/toolchain.cmake -DCMAKE_PREFIX_PATH=$HOME/quintet/tools/win/sdl2 -DCMAKE_BUILD_TYPE=Release -DSNESRECOMP_SDL_BACKEND=SDL2 -DSNESRECOMP_SDL3_FETCH=OFF -DSNESRECOMP_INTERPRETER_ONLY=ON -DCMAKE_EXE_LINKER_FLAGS="-static" > ../rc/$g.win.cfg 2>&1 || tail -8 ../rc/$g.win.cfg; nice -n 10 ninja -C build-win -j3 -k 0 > ../rc/$g.win.log 2>&1; echo "$g windows ninja $?"; grep -E "error:|undefined" ../rc/$g.win.log | sort -u | head -8; ls -la build-win/*.exe build-win/*.dll 2>/dev/null ); done
