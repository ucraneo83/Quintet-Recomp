# Credits: where everything comes from

This project stands on other people's work. We changed and tested; they built the ports and the tools.

## The three ports

| Game | Original project | Author | Licence |
|---|---|---|---|
| Soul Blazer | [soulblazerecomp](https://github.com/NineKain/soulblazerecomp) | NineKain | PolyForm Noncommercial 1.0.0 |
| Illusion of Gaia | [babel-recomp](https://github.com/mrOt4/babel-recomp) | mrOt4 | PolyForm Noncommercial 1.0.0 |
| Terranigma | [Terranigma-Recomp](https://github.com/Benexdrake/Terranigma-Recomp) | Benexdrake | PolyForm Noncommercial 1.0.0 |

A small part of Babel Recomp by mrOt4 is in our versions of the other two games as well (see [`patches/licenses`](patches/licenses/README.md)).

Notices these projects ask to pass on:

> Required Notice: Copyright (c) 2026 mr0ta (Babel Recomp, the Illusion of Gaia port)
> Required Notice: Copyright (c) 2026 Matthew Stanley (project scaffold and the snesrecomp framework)

## Our own port

| Game | Project | Author | Licence |
|---|---|---|---|
| ActRaiser | [ActRaiser](https://github.com/ucraneo83/ActRaiser) | this project's maintainer, with Claude; its own list of credits is in its repository and packages | PolyForm Noncommercial 1.0.0 |
| ActRaiser 2 | [ActRaiser2](https://github.com/ucraneo83/ActRaiser2) | this project's maintainer, with Claude; not built on anyone's ActRaiser 2 port | PolyForm Noncommercial 1.0.0 |

It is built on snesrecomp by RetroPortingToolKit and Matthew Stanley. The start screen, the settings menu (grown out of soulblazerecomp's by NineKain) and other shared parts come from this project. Its own list, with recomp-ui, SDL 2 and the fonts, is in its [CREDITS.md](https://github.com/ucraneo83/ActRaiser2/blob/main/docs/CREDITS.md) and, in every package, in `licenses/CREDITS.txt`.

## What the ports are built with

| Part | What it does | Licence |
|---|---|---|
| [snesrecomp](https://github.com/RetroPortingToolKit/snesrecomp) | the framework that runs the game | PolyForm Noncommercial 1.0.0; based on [zelda3](https://github.com/snesrev/zelda3) and [smw](https://github.com/snesrev/smw) by snesrev and LakeSnes by elzo_d (MIT). Its full list is in `THIRD_PARTY_ATTRIBUTION.md` there and in every package |
| [recomp-ui](https://github.com/mstan/recomp-ui) | the launcher | MIT, Copyright (c) 2026 Matthew Stanley; carries stb and tinyfiledialogs with their own licences |
| [Dear ImGui](https://github.com/ocornut/imgui) | the launcher's windows and buttons | MIT |
| [SDL 2](https://www.libsdl.org) | picture, sound, controllers | zlib |
| puff.c from [zlib](https://zlib.net) by Mark Adler | the model for unpacking a zipped ROM and an update (`shared/rom_zip.h`, altered) | zlib |
| Lato (Łukasz Dziedzic), Noto Sans Symbols 2 (The Noto Project Authors), OpenMoji (HfG Schwäbisch Gmünd and contributors) | fonts of the launcher, unchanged | SIL OFL 1.1 (Lato, Noto), CC BY-SA 4.0 (OpenMoji); texts in [`licenses/fonts`](licenses/fonts/FONTS.md) |
| Reduced flashing | recomp-ui's flash guard by Matthew Stanley, unchanged; connected as in the maintainer's U.N. Squadron port; the flicker detector in front of it is ours (`shared/flash_flicker.h`) | MIT; our part PolyForm Noncommercial 1.0.0 |
| Android app (`android/`) | ours, with babel-recomp's Android version by mrOt4 as the model; the on-screen pad comes from the maintainer's Cybernator port; SDL's Java files are added when building | PolyForm Noncommercial 1.0.0; SDL: zlib |
| Settings menu | grown out of soulblazerecomp's by NineKain | PolyForm Noncommercial 1.0.0 |

## What we used to build and test

| Tool | For |
|---|---|
| [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) | building the Windows programs on Linux |
| [CMake](https://cmake.org), [Ninja](https://ninja-build.org), GCC | building |
| [snes9x](https://github.com/snes9xgit/snes9x) (libretro core) | the reference: every map and scene was compared with it |
| Python 3, NumPy, Pillow | the test scripts |
| [terranigma-disasm](https://github.com/verdite-project/terranigma-disasm) by verdite-project | reading how Terranigma works |
| [Claude Code](https://claude.com/claude-code) | wrote our changes, tests and notes, directed and play-tested by the maintainer |

## The games

Soul Blazer, Illusion of Gaia, Terranigma, ActRaiser and ActRaiser 2 were made by Quintet and published by Enix (Terranigma in Europe by Nintendo). All rights to them belong to their holders. This is an unofficial fan project without any connection to them, and it contains nothing taken from the games.
