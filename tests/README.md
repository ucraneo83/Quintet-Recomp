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
| `play/sbplay.py` | plays Soul Blazer by itself, in the emulator (`emu`) or in our program (`port`); `play/mkplay.py` makes the test copy it needs. Being written: the emulator run has reached the ending, ours is at the third region. The hero's health is refilled, everything else is played |
| `play/dogwalk.py` | the walk with the dog of GreenWood, with one button |
| `pack.py` | makes the packages |
