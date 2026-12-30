# Quintet Recomp

Soul Blazer, Illusion of Gaia and Terranigma as programs for Windows, Linux, the Steam Deck and Android. The pixel art stays as it was; widescreen, save states, rewind and other comforts are added. An unofficial fan project, free, not for sale.

**There are no games here.** You need your own ROMs. The programs contain no code and no data from the games, and none translated from them either: they read your file and run the game's own code from it, step by step, as an emulator does. (The framework, snesrecomp, can also translate a game into a program beforehand; the packages here are built with that switched off.)

| Game | Version | ROM you need |
|---|---|---|
| Soul Blazer | 1.2.0-rc24 | USA |
| Illusion of Gaia | 1.1.0-rc20 | USA |
| Terranigma | 0.2.0-rc19, 60 pictures a second (50 as an option) | Europe, English |

These are release candidates. Every map was visited by script and compared with an emulator. Soul Blazer and Illusion of Gaia were also played by script from New Game to the end, with the hero's health refilled; Terranigma not yet. No person has reported a full playthrough. People play them on the Steam Deck. On Windows a player tried an early build; the current ones were run on a Windows PC by script only. The Android apps have not been run on a real Android device yet.

## AI disclosure

What this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

## Play

1. Get the package for your system from [Releases](../../releases/latest).
2. Unpack it, start the game, choose your ROM once, press PLAY.
3. Steam Deck: do that in Desktop Mode, then add the program to Steam as a non-Steam game.
4. Android (7 or newer, 64-bit ARM): install the .apk and choose your ROM at the first start. Controllers work at once and every button can be changed in the menu; without one there is a pad on the screen. See `release/Android-README.txt`.

Controller, in all three games: **Select + L3** opens the settings, **Select + R** the save states, **Select + R3** rewinds.

Each game's `README.txt` in [`release/`](release) lists its builds and changes; `TESTING.md` says what is worth trying.

## What we added to the original ports

- Widescreen that works on the maps the ports left narrow or broken, fitted to the Steam Deck's 16:10
- Unmodified US and European cartridge ROMs, also inside a zip file
- Freezes, crashes and hanging music fixed
- A stick that behaves like a D-pad
- One settings menu for all three games, over the paused game, in the colours of each game's title screen
- A testing mode with God mode (off by default, on the menu's GAME OPTIONS page): no damage and no death, for quicker test runs
- Reduced flashing (off by default, on the menu's ACCESSIBILITY page): calms repeated flashing of the whole picture; no guarantee of safety
- Music packs (MSU-1) in all three games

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

The ports are by [NineKain](https://github.com/NineKain/soulblazerecomp) (Soul Blazer), [mrOt4](https://github.com/mrOt4/babel-recomp) (Illusion of Gaia) and [Benexdrake](https://github.com/Benexdrake/Terranigma-Recomp) (Terranigma), built with [snesrecomp](https://github.com/RetroPortingToolKit/snesrecomp) and [recomp-ui](https://github.com/mstan/recomp-ui). Every tool and part we use is listed in [`CREDITS.md`](CREDITS.md).

## How our code was made

What this project adds was built with Claude, from Anthropic, under the maintainer's supervision. The original ports, the tools and the games belong to their authors.

## Licence

- `patches/`, `shared/` and the packages: [PolyForm Noncommercial 1.0.0](LICENSE), the licence of the original ports. Free to use, change and share, not to be sold.
- Our own scripts and notes (`tests/`, `docs/`): [MIT](LICENSE-MIT). Free for everything.
