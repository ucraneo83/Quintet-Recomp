# The test scripts

These are the scripts we really used, kept as a record and for reuse. They are working tools, not a polished suite.

They expect:

- `~/quintet/<project>`: the three ports, built in `build-rc` (Linux) and `build-win` (Windows)
- `~/quintet/roms/{sb_us,iog_us,tn_eu}.sfc`: your own ROMs. Never add them here
- `/tmp/quintet-work`: any empty folder of yours, or a link to one; many scripts put their results there
- `/tmp/quintet-repo`: a link to this repository
- the snes9x libretro core, Python 3 with NumPy and Pillow. `retro.py`, the small Python wrapper around the core, is in our [Final Fantasy IV Ultimate](https://github.com/ucraneo83/Final-Fantasy-IV-Ultimate) repository, folder `test`

Good places to start:

| Script | What it does |
|---|---|
| `port.py` | runs a port with scripted input and reads its memory and picture |
| `start.py` | drives the original in the emulator from a new game to the first playable spot |
| `stick4.py` | the stick with a thumb that is not exact, old code against new |
| `dz3.py`, `dz4.py`, `vpad*.c` | the real launcher and game with a simulated controller |
| `full15.sh` | every map of the three games against an older build |
| `play/sbplay.py` | plays Soul Blazer by itself from New Game to THE END, in our program (`port`) or in the emulator (`emu`), stage by stage; `play/mkplay.py` makes the test copy it needs. Ran to the end on the port on 2026-12-28. The hero's health is refilled |
| `play/credits.py` | staff roll in the wide picture: names must not be cut up at the top (`prep`, then `check`) |
| `play/iogplay.py`, `play/iog.py` | the same for Illusion of Gaia. 58 stages from New Game to THE END, played through in the emulator and in our program (the hero's HP is refilled, nothing else is changed) |
| `stick6.py` | the stick code cut out of the source, driven by an inexact thumb: how easily a diagonal is reached, how often a straight walk goes wrong (`babel` or `tnrecomp`) |
| `play/stickrun.py` | Illusion of Gaia running, a simulated controller pushed at 22 angles: which directions does the game get? Build 13 fails at four of them |
| `dz5.py` | the dead zone after the update: 40 % gives way to 30 % unless the player chose it |
| `play/statejump.py` | a save state loaded after playing on for two minutes: no standstill, same sound memory as without loading |
| `play/dogwalk.py` | the walk with the dog of GreenWood, with one button |
| `play/god.py` | God mode: a walk among enemies with it off and on; off against an older build |
| `godmenu.py` | the GOD MODE row in the menu, and that it is kept |
| `suspend.py` | the program put to sleep for 20 seconds and woken, as on a Steam Deck: pace, picture, sound |
| `rombytes.py` | looks for pieces of the ROMs in the packages |
| `licences.py` | does every font in a finished package come with its licence text (also run by `pack.py` and `android/build.sh`) |
| `menu_unit.sh`, `menu_unit.c` | the settings menu without a game: holding a direction, saving on a full disk (`menu_unit.sh <port source>`, a few seconds) |
| `play/padmap.py` | a simulated controller without any setup: all twelve buttons, then two changed in the menu with the controller alone, then again after a restart |
| `play/aside.py` | the app goes to the background and is ended there: the next start goes on from the same place |
| `../android/check_apk.py` | what is in a finished Android app: entry points, signature, no pieces of the ROM, no personal paths |
| `pack.py` | makes the packages |
