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
| `play/jewels.py` | Illusion of Gaia: fetches the 50 Red Jewels one by one from the nearest saved places, or along the recorded playthrough (`along`) |
| `play/tnchests.py`, `play/tnchestjump.py` | Terranigma: the chests the playthrough left closed, walked to from the nearest saved place; every one of the 132 chests opened on our version and in the emulator, text, gems and mark compared |
| `play/tntowns.py` | Terranigma: the grown towns, every house and everybody in them, on our version and in the emulator, texts compared |
| `play/jewels_last.py` | Illusion of Gaia: the last seven Red Jewels, among them Snake Panic and Ann's three apples |
| `play/mansion.py` | Illusion of Gaia: the jeweller's rewards, his mansion and its boss |
| `play/film.py` | a whole recorded playthrough once more in a wide shape: pictures of text boxes and strong enemies in every place, and whether the recording stays in step |
| `play/stickrun.py` | Illusion of Gaia running, a simulated controller pushed at 22 angles: which directions does the game get? Build 13 fails at four of them |
| `dz5.py` | the dead zone after the update: 40 % gives way to 30 % unless the player chose it |
| `play/statejump.py` | a save state loaded after playing on for two minutes: no standstill, same sound memory as without loading |
| `play/dogwalk.py` | the walk with the dog of GreenWood, with one button |
| `play/god.py` | God mode: a walk among enemies with it off and on; off against an older build |
| `oldgaia.py` | Illusion of Gaia without the features only it had: over an older version's folder with every one of them on, memory the same to the byte; a save state of the older program goes on |
| `godmenu.py` | the GOD MODE row in the menu, and that it is kept |
| `suspend.py` | the program put to sleep for 20 seconds and woken, as on a Steam Deck: pace, picture, sound |
| `rombytes.py` | looks for pieces of the ROMs in the packages |
| `licences.py` | does every font in a finished package come with its licence text (also run by `pack.py` and `android/build.sh`) |
| `menu_unit.sh`, `menu_unit.c` | the settings menu without a game: holding a direction, saving on a full disk (`menu_unit.sh <port source>`, a few seconds) |
| `play/padmap.py` | a simulated controller without any setup: all twelve buttons, then two changed in the menu with the controller alone, then again after a restart |
| `play/shapes.py` | every picture shape (4:3, 16:9, 16:10, 21:9) at many places of a played game, alone and with other options; sheets of the whole pictures and of the left and right edges while walking. To be looked at after every change that reaches a build |
| `play/scroll.py` | walks in all directions, picture by picture, in every shape: the margins must move with the middle, no late or jumping columns, the same steps as in 4:3 |
| `play/ends.py` | the left end, the right end and the way between, of every place that scrolls, in every wide shape; each place once more after all the others (what is left over from another map) |
| `fast.py` | fast forward in the finished program: every speed, toggle and hold, key and pretend controller, off after a state, pictures of the pages |
| `play/oldstate.py` | an older save state must never cost a newer save made in the game |
| `save_files.py` | the export and import of saves by itself: real, foreign, damaged ones (seconds, no game runs) |
| `menu_button.py` | the MENU button for touch screens in the finished program: clicks open and close, hidden and back, every shape, no touch screen; an old choice of the CRT filter is dropped (`GL=1`: through OpenGL) |
| `continue.py` | CONTINUE: leave, be killed, go on, PLAY from the title, the older place after a damaged file, switching it off |
| `clear_sound.py` | CLEARER SOUND changes only what is heard: memory the same with it off and on |
| `deck_package.py` | the finished Steam Deck packages through their own installer: every file there, the installed program starts, an update keeps saves |
| `m7sign.py` | HD MODE 7: is the sign in the corner still there over the fine ground |
| `lenchk.py` | is every menu text short enough for its line |
| `update.py`, `update_page.py`, `update_game.py`, `update_server.py` | CHECK FOR UPDATE against a pretend GitHub on this machine: the part alone, its page with pictures, the finished packages, a server for trying it by hand |
| `drives.py` | the ROM list: OTHER DRIVES, a pretend memory card as on the Steam Deck, UP ONE FOLDER |
| `deck_install.sh` | the Steam Deck installer in a pretend home folder with a pretend Steam: first time, update, saves kept, one entry |
| `save_pages.py` | the pages EXPORT / IMPORT SAVES in the finished program, with pictures and a look at the files |
| `play/transit.py` | Soul Blazer: after doors, dreams and rescues the video memory must hold the map the game has in its memory |
| `play/shapes_menu.py` | every shape on a phone, the Steam Deck and a PC, with the settings menu open and in play: is a dot as wide as it should be? |
| `play/touch_status.py` | the status line beside the buttons of a phone, in every wide shape |
| `sharp_unit.c` | `shared/sharp_scale.h` without a game: lines and columns of the picture have the same thickness on any screen |
| `start_unit.c` | the start screen without a game: a script presses its buttons and pictures of it are kept (`START_SCRIPT`, `START_SHOTS`, `START_SIZE`, `START_TOUCH`; see the top of `shared/start_screen.c`) |
| `play/states_menu.py` | the menu's page SAVE STATES worked with buttons and taps in the finished program: save, walk on, save elsewhere, load; pictures of the pages |
| `play/ui_shots.py` | the start and every page of the settings menu from the finished Steam Deck packages, at 1280 x 800 as they reach the screen |
| `play/statescene.py` | save states of many scenes loaded one after another, forwards and backwards: nothing of the scene before may stay in the picture |
| `play/aside.py` | the app goes to the background and is ended there: the next start goes on from the same place |
| `../android/check_apk.py` | what is in a finished Android app: entry points, signature, no pieces of the ROM, no personal paths |
| `pack.py` | makes the packages |
