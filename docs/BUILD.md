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
- Packages: `tests/pack.py`. It also checks that no ROM data is inside.

The scripts expect the folders described in `tests/README.md`.
