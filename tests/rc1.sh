. ~/quintet/env.sh; cd ~/quintet; mkdir -p rc
cat > rc/glibc_compat.h <<'H'
/* Lets a build made on a new Linux run on older ones (Steam Deck: SteamOS, glibc 2.41 and
 * lower): binds the few functions that got a newer symbol version to the original one. */
#if defined(__linux__) && defined(__x86_64__) && !defined(__ASSEMBLER__)
__asm__(".symver acosf,acosf@GLIBC_2.2.5");
__asm__(".symver atan2f,atan2f@GLIBC_2.2.5");
__asm__(".symver sqrtf,sqrtf@GLIBC_2.2.5");
__asm__(".symver fmod,fmod@GLIBC_2.2.5");
__asm__(".symver fmodf,fmodf@GLIBC_2.2.5");
__asm__(".symver remainderf,remainderf@GLIBC_2.2.5");
__asm__(".symver remainder,remainder@GLIBC_2.2.5");
__asm__(".symver asinf,asinf@GLIBC_2.2.5");
__asm__(".symver log10f,log10f@GLIBC_2.2.5");
__asm__(".symver __isoc23_strtol,strtol@GLIBC_2.2.5");
__asm__(".symver __isoc23_strtoul,strtoul@GLIBC_2.2.5");
__asm__(".symver __isoc23_strtoll,strtoll@GLIBC_2.2.5");
__asm__(".symver __isoc23_strtoull,strtoull@GLIBC_2.2.5");
__asm__(".symver __isoc23_sscanf,__isoc99_sscanf@GLIBC_2.7");
#endif
H
for g in soulblazerecomp tnrecomp; do
 grep -rn "HAS_GENERATED_CODE\|SETUP_HOST" $g/snesrecomp/runner/src $g/snesrecomp/host $g/src --include=*.c --include=*.h --include=*.cpp | grep -v "^\S*:\s*\*" | cut -c1-150
done | sort -u -t: -k3 | head -20
python3 - <<'P'
import os
for g in ('soulblazerecomp','tnrecomp'):
    H=os.path.expanduser('~/quintet/')+g
    p=H+'/snesrecomp/runner/runner.cmake'; s=open(p).read()
    if 'INTERPRETER_ONLY' not in s:
        a='function(snesrecomp_target_generated_code target gen_dir)\n'; assert s.count(a)==1
        s=s.replace(a,'''option(SNESRECOMP_INTERPRETER_ONLY
    "Playable build with no recompiled code: nothing in it is derived from a ROM" OFF)
'''+a+'''    if(SNESRECOMP_INTERPRETER_ONLY)
        target_sources(${target} PRIVATE
            ${SNESRECOMP_RUNNER_ROOT}/src/setup_host_dispatch.c)
        target_compile_definitions(${target} PRIVATE SNESRECOMP_INTERPRETER_ONLY=1)
        message(STATUS "${target}: INTERPRETER ONLY -- no recompiled code linked")
        return()
    endif()
''',1); open(p,'w').write(s)
    p=H+'/snesrecomp/runner/src/setup_host_dispatch.c'; s=open(p).read()
    if 'INTERPRETER_ONLY' not in s:
        assert '#if !defined(SNESRECOMP_SETUP_HOST)' in s or '#ifndef SNESRECOMP_SETUP_HOST' in s, s[:900]
        s=s.replace('#if !defined(SNESRECOMP_SETUP_HOST)','#if !defined(SNESRECOMP_SETUP_HOST) && !defined(SNESRECOMP_INTERPRETER_ONLY)',1).replace('#ifndef SNESRECOMP_SETUP_HOST','#if !defined(SNESRECOMP_SETUP_HOST) && !defined(SNESRECOMP_INTERPRETER_ONLY)',1); open(p,'w').write(s)
P
F="-include $HOME/quintet/rc/glibc_compat.h"
for g in soulblazerecomp tnrecomp babel; do ( cd $g; cmake -S . -B build-rc -G Ninja -DCMAKE_BUILD_TYPE=Release -DSNESRECOMP_SDL_BACKEND=SDL2 -DSNESRECOMP_SDL3_FETCH=OFF -DSNESRECOMP_INTERPRETER_ONLY=ON "-DCMAKE_C_FLAGS=$F" "-DCMAKE_CXX_FLAGS=$F" -DCMAKE_EXE_LINKER_FLAGS="-static-libgcc" > ../rc/$g.cfg 2>&1; grep -i "interpreter only" ../rc/$g.cfg; nice -n 10 ninja -C build-rc -j3 > ../rc/$g.log 2>&1; echo "$g ninja $?"; grep -E "error|undefined" ../rc/$g.log | head -6; x=$(ls build-rc/*Recomp build-rc/GaiaSNESRecomp 2>/dev/null | head -1); echo "$x highest glibc: $(objdump -T $x | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail -1) $(objdump -T $x | grep -oE 'GLIBCXX_[0-9.]+' | sort -Vu | tail -1)" ); done
