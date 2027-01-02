# Quintet Recomp

Soul Blazer, Illusion of Gaia, Terranigma, ActRaiser and ActRaiser 2 as programs for Windows, Linux, the Steam Deck and Android. The pixel art stays as it was; widescreen, save states, rewind and other comforts are added. An unofficial fan project, free, not for sale.

**There are no games here.** You need your own ROMs. The programs contain no code and no data from the games, and none translated from them either: they read your file and run the game's own code from it, step by step, as an emulator does. (The framework, snesrecomp, can also translate a game into a program beforehand; the packages here are built with that switched off.)

| Game | Version | ROM you need | The port |
|---|---|---|---|
| Soul Blazer | v1.5.0 | USA | by NineKain, with our changes |
| Illusion of Gaia | v1.5.0 | USA | by mrOt4, with our changes |
| Terranigma | v1.5.0, 60 pictures a second (50 as an option) | Europe, English | by Benexdrake, with our changes |
| ActRaiser | v0.12.0 ([its own releases](https://github.com/ucraneo83/ActRaiser/releases/latest)) | USA (CRC32 EAC3358D) | our own: [ActRaiser](https://github.com/ucraneo83/ActRaiser) |
| ActRaiser 2 | v0.20.1 ([its own releases](https://github.com/ucraneo83/ActRaiser2/releases/latest)) | USA (CRC32 4901F718) | our own: [ActRaiser2](https://github.com/ucraneo83/ActRaiser2) |

They are still being worked on. ActRaiser and ActRaiser 2 were played by script from start to ending with God mode on and compared with Snes9x. In the other three every map was visited by script and compared with an emulator, and all three were played by script from New Game to the ending, with the hero's health refilled or GOD MODE on. They are being played on a Steam Deck and on an Android phone; the Windows programs are opened and checked on Windows 11 before each release. The notes of each release say what was tested in it.

## AI disclosure

What this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

## Play

1. Get the package for your system from [Releases](../../releases/latest).
2. Unpack it, start the game, choose your ROM once, press PLAY.
3. Steam Deck: unpack it in Desktop Mode and open "Install on Steam Deck" in the folder. It installs or updates the game and adds it to Steam. **Set the Steam Deck's frame limit to 60, that is the minimum: press the ... button, Performance.**
4. Android (7 or newer, 64-bit ARM): install the .apk and choose your ROM at the first start. Controllers work at once and every button can be changed in the menu; without one there is a pad on the screen. See `release/Android-README.txt`.

Controller, in all three games: **Select + L3**, or Select + Start held for a second, opens the settings, **Select + R** the save states, **Select + R3** rewinds, **R2** is fast forward. With a touch screen, MENU is at the top left.

Each game's `README.txt` in [`release/`](release) lists its builds and changes; `TESTING.md` says what is worth trying.

ActRaiser keeps the game's own battery save; widescreen works in its stages and towns. ActRaiser 2 has passwords and no battery save: write the password down or make a save state.

## What we added to the three original ports

- A run button in Illusion of Gaia: hold Y with a direction (Terranigma has it by itself)
- Widescreen, 16:9, that works on the maps the ports left narrow or broken; on first start the picture takes 16:9 or 4:3, whichever fits the screen better
- Unmodified US and European cartridge ROMs, also inside a zip file
- Freezes, crashes and hanging music fixed
- A stick that behaves like a D-pad
- One settings menu for all three games, over the paused game, in the colours of each game's title screen
- Saves and save states in one zip file, out and in again, between Windows, the Steam Deck and Android
- CHECK FOR UPDATE on the start screen: fetches the latest version and updates the game; nothing goes to the internet before you press it
- CONTINUE: go on exactly where you left off, also after the program was ended the hard way
- CLEARER SOUND (off by default): less muffled than on the console
- Fast forward (2, 3, 4 times or as fast as it goes)
- A testing mode with God mode (off by default, on the menu's GAME OPTIONS page): no damage and no death, for quicker test runs
- Reduced flashing (off by default, on the menu's ACCESSIBILITY page): calms repeated flashing of the whole picture; no guarantee of safety
- Music packs (MSU-1) in Soul Blazer and Terranigma

The full list is in [`docs/STATUS.md`](docs/STATUS.md).

## Take part

Reports, tests and changes are welcome: see [`CONTRIBUTING.md`](CONTRIBUTING.md).

- `patches/`: our changes to the original projects
- `shared/`: the settings menu, the same in all three games (the patches contain it too)
- `docs/BUILD.md`: how to build the packages
- `docs/MUSIC-PACKS.md`: how to use other music
- `docs/STATUS.md`, `docs/AUDIT.md`: what was tested, what was not
- `tests/`: the scripts that compare the ports with an emulator

## Whose work this is

The ports are by [NineKain](https://github.com/NineKain/soulblazerecomp) (Soul Blazer), [mrOt4](https://github.com/mrOt4/babel-recomp) (Illusion of Gaia) and [Benexdrake](https://github.com/Benexdrake/Terranigma-Recomp) (Terranigma), built with [snesrecomp](https://github.com/RetroPortingToolKit/snesrecomp) and [recomp-ui](https://github.com/mstan/recomp-ui). ActRaiser 2 is our own port on snesrecomp, not built on anyone's ActRaiser 2 port. Every tool and part we use is listed in [`CREDITS.md`](CREDITS.md).

The original ports, the tools and the games belong to their authors.

## Licence

- `patches/`, `shared/` and the packages: [PolyForm Noncommercial 1.0.0](LICENSE), the licence of the original ports, of ActRaiser and of ActRaiser 2. Free to use, change and share, not to be sold. It covers only what this project adds. In the packages the parts of others keep their own licences: recomp-ui and Dear ImGui MIT, SDL 2 zlib, the fonts SIL OFL 1.1 and CC BY-SA 4.0; their texts are in the folder `licenses` of every package. Also not under it: what the patches quote and change of recomp-ui and of the console core inside snesrecomp stays under its own licence, mostly MIT (texts in [`patches/licenses`](patches/licenses/README.md)); the unpacking in `shared/rom_zip.h` follows Mark Adler's puff.c, zlib licence.
- Our own scripts and notes (`tests/`, `docs/`): [MIT](LICENSE-MIT). Free for everything.
