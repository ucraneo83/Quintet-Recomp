# Building the packages

Built in Ubuntu (WSL). Each game: clone the original at the commit below with its submodules, apply the patches, build.

| Game | Repository | Commit | Patches |
|---|---|---|---|
| Soul Blazer | NineKain/soulblazerecomp | e6947ba7c411b2047f251a3e818600c7d5ab228f | `SoulBlazer.patch` |
| Illusion of Gaia | mrOt4/babel-recomp | ef85e99ba4a958cde13c70c74dcf6365b977d780 | `IllusionOfGaia.patch` |
| Terranigma | Benexdrake/Terranigma-Recomp | c3ad0059ba024f303d7f514e373832b97dd2968f | `Terranigma.patch`; `Terranigma-snesrecomp.patch` inside `snesrecomp` (cead4ca); `Terranigma-recomp-ui.patch` inside `recomp-ui` (544c5c3) |

All patches were checked against clean copies of these commits.

- Linux and Steam Deck: see `tests/rc1.sh`. The important options are `SNESRECOMP_INTERPRETER_ONLY=ON` (no code made from a ROM in the program) and `patches/glibc_compat.h` (runs on systems with glibc 2.35 or newer). `tests/pack.py` stops when a program asks for more: `objdump -T PROGRAM | grep 'GLIBC_2\.\(3[6-9]\|4\)'` names the functions, and each needs a line in that header.
- Windows: see `tests/win1.sh`, with llvm-mingw and `patches/toolchain.cmake`.
- Android: `android/build.sh sb|iog|tn OUT.apk`, with an Android SDK (platform 34), NDK 27, Gradle and the source of SDL 2.32.10. It compiles the patched port to a library (arm64, interpreter only; `ABI=x86_64` for the emulator), adds SDL's Java files, the icon and what lies beside the program in a finished Linux package (`DATA`), and checks for personal paths. `ICON` is a png (Terranigma's: `python3 android/icons/terranigma.py OUT.png`). `SIGN` names your own signing script. No ROM is inside: the app asks for the player's own at the first start and checks its CRC32.
- Packages: `tests/pack.py`. It also checks that no ROM data is inside. It asks for the picture tests of that version first (`tests/play/shapes.py`, `scroll.py`) and puts our own drawings in the place of recomp-ui's console mark and controller: when you build without it, run `python3 shared/launcher_art.py BUILD/assets/img LABEL STRIPE`.

The scripts expect the folders described in `tests/README.md`.
