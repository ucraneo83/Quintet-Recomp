# Audit of all work, 2026-12-24

Note of 2026-12-25: ActRaiser has since been removed from the project; the lines about it are kept as the record of that day.

State audited: Soul Blazer build 9 (1.2.0-rc9), Illusion of Gaia build 7 (1.1.0-rc7), Terranigma build 6 (0.2.0-rc6), ActRaiser Builder v0970; GitHub release rc10.

How: three independent readers went through all our code changes (one for Soul Blazer, one for the shared host and launcher code, one for Gaia and Terranigma). Their main claims were then checked by a run or a measurement. The final builds were compared with the original games again, and the published files with the local ones.

## Fixed after the audit: Soul Blazer build 10, Gaia build 8, Terranigma build 7 (release rc11)

| Fault | Fix | Test |
|---|---|---|
| 1. Stick | Launcher default 25 % (`snes_pad_binds.h`); the lower limit (now 80 %) holds only for the direction already held | `tests/stick3.py`: fails on the builds before, passes now, for a dead zone of 25 % and of 10 %. The launcher with a controller connected could not be run here (no controller can be attached to it in the test machine); its controller page is the check on a Deck: Deadzone 25 % |
| 2. Terranigma bars | Width from the pixel shape in use: 308 columns at 1280x800, 342 at 1920x1080; window base width to match | Frame widths read from the runs; viewport computed with the host's function: 1280x800 and 1920x1080 filled. 340 maps at 308 columns: all 694 pictures and the game memory equal to build 6 in the original part (`tests/tnd2.py`) |
| 3. Soul Blazer music packs | The lost line is back in `SbMsuNmi` | `tests/msut2.py`, a pack whose tracks are tones of different pitch: title, boss, the song after the defeat and the save-and-quit sequence play in order; the build before is silent. Windows package: title track plays |
| 4. Soul Blazer 21:9 | At most 496 columns | `tests/u21.py`: no strip at the left edge at three camera positions on four maps. A 21:9 screen now has narrow bars left and right |

## The smaller faults, fixed in Soul Blazer build 11, Gaia build 9, Terranigma build 9 (release rc13)

| Fault | Fix | Test |
|---|---|---|
| Gaia: "game finished" mark lost if the game dies right after the ending | The save is written before the reset the game asks for | Read from the code; not run (it needs the ending) |
| Gaia: save file written in place | Written beside the old one and swapped in one step, as in the other two | Exit run: one save file of the right size, no leftover (`tests/smallfix.py`) |
| Output pipe switched to non-blocking for everybody | The game opens the pipe once more for itself; a socket is left alone | `tests/smallfix.py`: our end stays blocking (before: switched), the game still ends in 0.2 s on a full pipe |
| Forced end always reported success | After a quit signal it reports 128 + signal | Read from the code |
| Quit signal while the in-game launcher is open (Soul Blazer, Terranigma) | The signal sets a flag the main loop obeys, whatever happened to the quit event | Read from the code; the launcher cannot be driven with a signal in a test here |
| Zip named .sfc loaded as it is | The loader looks at the content too | `tests/smallfix.py`: the ROM inside is loaded in all three (before: the zip's bytes) |
| Soul Blazer: state loaded on the "Rest well" screen | The screen is recognised from the game's memory after a load | `tests/restst.py`: a button leads to the title (before: stays) |
| Soul Blazer: 4:3 test differed for very wide objects | Without margins the game's own test runs | Read from the code |
| Terranigma: two sprite lists judged 16 pixels off at room edges | Plain position for those two | Full map run, see below: no visible change on any map |
| Gaia: camera 1 pixel outside the room limits | Limits kept up to 16 pixels outside | Full scene run, see below: nothing else changed. No scene with such a shake was found, so the fix itself was not seen at work |

Full runs of these builds, 2026-12-25 (`tests/full15.sh`; the programs are the published ones):

- Terranigma build 9 against build 7: 694 whole pictures at 308 columns, all equal; game memory equal but for 3 bytes on map 19C. They are a sprite list entry behind the ones in use, left by an earlier picture, and come from the change to the two sprite lists; all 198 pictures around that moment are equal in builds 8 and 9 (`tests/m19e.py`).
- Illusion of Gaia build 9 against build 7: 594 of 594 pictures and the whole game memory equal. (The shorter run before the release was also against build 7, not build 8 as first reported; build 8 changed only the stick.)
- Soul Blazer build 11 against the original: 69 scrolling maps, 56 with less than 1 % difference, every map as in build 10.

Left as they are: Windows has no quit signal to guard (the guard starts when the main loop ends); the remarks without a known scene (Soul Blazer's second-layer continuation, Terranigma's last-row and side-colour thresholds, a state made at 50 and loaded at 60 pictures a second).

## Faults in the published builds (as audited, rc10)

### 1. Stick: the calmer setting does not reach the player, and letting go can misfire (all three games)

- **The 25 % dead zone is not in effect when the game is started through the launcher with a controller connected**, which is the normal case on a Steam Deck. On the first start the launcher binds the controller and gives it its own default, 10 % (`recomp-ui/src/common/launcher_binds.c`, `RUI_SNES_PAD_DEFAULT_DEADZONE_PCT`), replacing the 25 % from `config.h`. Found by two readers independently; not run. The readme texts of build 9 / 6 say 25 %: that is wrong for launcher starts. Soul Blazer has had this since the original port.
- **The new hold logic can keep a direction or reverse it.** Once a direction is held, any direction counts down to 60 % of the dead zone. Measured with the code cut out of the source (`tests/stick2.py`): push right, let the stick rest at 0.8 of the dead zone: still walking. Let go with a swing-back to 0.8 on the other side: one step left. The older code stops in both cases. With the 10 % the launcher really sets, a stick resting 6 to 10 % off centre keeps the hero walking.
- Fix: launcher default 25; lower limit only for the direction already held, and nearer the dead zone (about 80 %).

### 2. Terranigma shows black bars above and below on a 16:10 screen

- `TerranigmaPrepareFrame` computes the width for square pixels (358 columns at 1280x800), but the picture is presented with the 7:6 pixel shape of a TV. Computed with the game's own function (`SnesDisplayAspect_ComputeViewport`): 358 columns on 1280x800 give a picture of 1280x686, bars of 57 pixels above and below. 308 columns would fill the screen; Gaia does it that way. On 1920x1080 the 398 columns give 1920x926 (that one is older than our changes).
- The claim of build 2 "16:10 screens get a picture of their own shape instead of bars" was wrong: the bars became smaller (91 to 57 pixels), they did not go. Not seen on a Deck; one look at the screen settles it.
- All widescreen tests of Terranigma ran at 358 columns, 50 more than a Deck will show after the fix.

### 3. Soul Blazer: with a music pack (MSU-1) there is no music at all

- Measured (`tests/msut.py`, a 1 kHz tone as pack for every song): without a pack the game's music plays; with the pack the output is silent for the whole 35 seconds. The original port lost the line that starts the pack track in its version 1.1.4; the game's own music is muted and the pack never plays. Our fix of build 7 (song changes that hang) built on that code and was only tested without a pack.
- Only players who add a pack are affected.

### 4. Soul Blazer at 21:9: a strip of wrong tiles at the left edge

- At a picture width of 512 the window needs 65 tile columns but the game's tile ring has 64. Seen in pictures (`tests/u21.py`): a strip 1 to 7 pixels wide at the left edge whenever the camera is not on a tile border. The earlier note "21:9 fine" was wrong. 16:10 and 16:9 are not affected. Fix: at most 496 columns.

### 5. Smaller faults, from reading the code (not reproduced)

- Gaia: the mark "game finished" (New Game+) is written and the game resets at once; the reset cancels the pending write to disk. It reaches the disk at the next save or a clean exit, not after a crash.
- Exit guard: a forced end always reports success (exit code 0); the output pipe is switched to non-blocking for every program that shares it; in Soul Blazer and Terranigma a quit signal that arrives while the in-game launcher is open, after which play goes on, ends the game five seconds later.
- A zip file renamed to .sfc passes the launcher's check and is then loaded as it is.
- Soul Blazer: a state loaded on the "Rest well" screen does not return to the title by itself.
- Terranigma: two of the six sprite lists carry the plain position, the port treats all as position + 16, so sprites at a room's edge are judged 16 pixels off; in a window, changing the window size narrows the view step by step.
- Gaia: if the camera is 1 pixel outside the room limits (a shake), the side shows the next room for that moment.

## Statements that were wrong or are not proven

| Statement | Finding |
|---|---|
| Stick reacts from 25 % (builds 9 / 6) | Not through the launcher, see 1 |
| Terranigma fills a 16:10 screen (build 2) | Bars of 57 pixels, see 2 |
| Soul Blazer 21:9 fine (build 8 audit) | Wrong strip at the left, see 4 |
| Quitting Gaia froze because of the log pipe | A freeze was reproduced that way; that it was the cause on the Deck is not proven |
| Gaia's extra sprite list is the damage numbers (build 7) | Read from the code; never seen in play; the test used made-up entries, one valid sample |
| Terranigma build 6 keeps the original picture in the middle | Compared only with the older port build (15 of 694 pictures differ; in one map the hero stood elsewhere, not explained). A comparison with the original frame by frame is not possible at 60 pictures a second, the original runs at 50 |
| STATUS.md: "Not tested: a real Steam Deck" | Out of date; two people play on one |

One consequence of widescreen that no document said: monsters and people in the side space are awake, where the original keeps everything beyond its 256 pixels asleep. Fights can start from further away than in the original.

## Checked and found right

- Published files: all six packages on GitHub rc10 are identical to the local ones; the readme checksums match the programs inside; the ActRaiser Builder files match GitHub rc1. Nothing unpushed.
- Repository: no ROM, save, sound or state file, no secret.
- Soul Blazer, monsters in the side space, strict recount against the really visible width (`tests/cul5.py`): build 8 drew 0 of 906 pieces there, build 9 draws 832 of 843, the same rate as in the middle of the picture (3,949 of 4,071); at the old edge 756 of 775.
- Code reading: no crash, memory or flag fault found in the hooks of the three games; the zip reader checks all sizes; the exit guard cannot end a game that should go on, apart from the case above.
- Illusion of Gaia build 7 against the original, all 198 scenes at three moments at 1280x800 (`tests/audfull.py`): 547 of 594 pictures equal, the same number as the baseline of 2026-12-23 at each moment (197, 180, 170). The others are a message box ("You're not equipped") that the test itself opens with its button press and that is open a few frames earlier or later; ten moments changed side in one direction, five in the other. One scene leads to another scene in the port, then and now.
- Soul Blazer build 9 against the original, 69 scrolling maps at 1280x800: 56 with less than 1 % difference in the original part, the same as before build 9.
- Soul Blazer build 9, seven boss fights won by script: every run ends properly and the music goes on after each defeat.

## Not covered by this audit

- A playthrough of any game; most bosses of Gaia and Terranigma.
- Sound by ear; the 50 pictures mode of Terranigma end to end.
- The Windows packages beyond the scripted runs; a real Steam Deck (only the players' reports).
- ActRaiser beyond the file checks: no code of ours is in it.
