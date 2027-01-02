# Status, 2026-12-25

Release candidates of Soul Blazer, Illusion of Gaia and Terranigma. Two people play them on a Steam Deck. (ActRaiser left the project on 2026-12-25 and is back with a port of our own, [ActRaiser](https://github.com/ucraneo83/ActRaiser); its files come from its own repository. Another port by others: [ar-recomp](https://github.com/DerrickGold/ar-recomp).)

**Audit of 2026-12-24: see `docs/AUDIT.md`.** Its four main faults (stick, Terranigma bars on 16:10, Soul Blazer music packs, Soul Blazer 21:9) are fixed in Soul Blazer build 10, Gaia build 8 and Terranigma build 7. The smaller ones are fixed in Soul Blazer build 11, Gaia build 9 and Terranigma build 9 (table in `docs/AUDIT.md`). Full map runs of these builds on 2026-12-25 found no visible change against the builds before.

## Tested by script

| Game | Result |
|---|---|
| Soul Blazer | 91 maps at three moments, same map as the emulator every time; 7 boss rooms replayed for about 27 seconds without a difference; 69 scrolling maps in widescreen, no garbage left |
| Illusion of Gaia | all 198 scenes entered; the freeze after loading a state during a scene change is fixed (20 moments) |
| Terranigma | all 829 maps with an entrance, at 60 and at 50 pictures a second, no crash; states loaded at 11 moments at each speed |

The Windows and Linux packages give the same pictures for the same input.

## Decisions

- Terranigma runs at 60 pictures a second. Everything moves 20 % faster than on a European console; the music keeps its speed. The original 50 Hz is the mod "Original 50 Hz speed".

## Faults found and fixed

- Soul Blazer: garbage tiles in widescreen on 12 of 69 maps.
- Illusion of Gaia: freeze after loading a state made during a scene change.
- Terranigma: crash on map 0x252 (tourist office) at 50 Hz. A system call (COP) inside the screen interrupt ended the interrupt too early and damaged the stack. Same fix in Soul Blazer.
- Terranigma: coloured bars beside rooms in widescreen.

## Build 2 (rc2)

- The three launchers open a ROM inside a zip file. The zip must hold only that ROM; 7z and rar are not read.
- Same pictures and memory with a zipped and an unzipped ROM, on Windows and Linux.
- Soul Blazer's intro was reported as slow. Port and emulator run in step there (title logo and new game); the logo stops for about 26 pictures and then zooms at a constant rate in both. Not changed.

## Build 3 (rc3)

Both faults came from the player's test on Windows.

- Launchers: button labels were cut off (Soul Blazer's Shader row, hotkeys, controller buttons), because fixed button widths were made for a narrower font. Every text button now fits its label; rows wrap in narrow windows. `tests/clip_mk.py` and `tests/clip_run.py` build a launcher that reports clipped labels and open every page at six sizes: 43 findings before, 6 after, all false alarms (the ROM name on the start page).
- Soul Blazer, picture jumping and a bar near side walls. Three causes: the margins used the camera of the next frame instead of the scroll on screen; the second background layer followed the camera while the wide window rested at the map border; that layer's margin was never refilled, because the port put the layer's attribute byte in the low half of the map word (the game uses the high half).
- One-screen cloud layers are continued as their mirror image, so no seam shows.
- `tests/still.py` moves the hero along both side walls of all 69 scrolling maps. The edge rests in 113 of 138 cases (74 with build 2); in the others clouds, mist, water, lamps or enemies move. First caves also at 16:9.
- Gaia and Terranigma already take their margins from the scroll on screen. (Their tiles were not checked then; see build 6 for Gaia.)

## Build 4 (Soul Blazer rc4 only)

- Mountain map 11,1: the painted sky slid near the left wall. A per-line table at 7E:7800 shifts line k by k * (2 * camera - 192) / 256. The port now rebuilds that table for the wide window while a picture is drawn and puts the original back. Edge movement there 56.5 % before, 0 now; game memory identical; the other 68 maps unchanged (114 of 138 cases rest). `tests/sky.py`, `tests/skymid.py`, `tests/skymem.py`.

## Build 5 (Soul Blazer rc5 only)

- Title music dragged from second 6.3 to 10.6 while the logo slides in: 19 of 100 note gaps off the beat, 0.9 s lost. Build 2's note "not changed" compared only pictures.
- Cause, in the original sound program: a pitch slide passes below the lowest note, the octave counter becomes 9 or more, and the loop `LSR dp / ROR A / INC X / CMP X,#6 / BNE` runs about 250 turns instead of 6 for that voice, every tick. The sound CPU then misses music ticks. snes9x plays the same dragged times (`tests/emuaud.py`), so a console with the same program should too.
- Fix: the port gives that loop's end result (pitch 0) at once. Same notes, 0 of 107 gaps off the beat. `SNESRECOMP_SPC_OCTAVE_LOOP=1` brings the original back. The Windows build uses another sound engine (`apu_native.inc`) than the Linux build: a sound fix must go into both, and the finished packages must be tested (`tests/t9.sh`).
- The loop strikes 1,491 times in the title tune and briefly on 5 other maps. Illusion of Gaia contains the same code; it never struck in Gaia's 198 scenes, so Gaia is unchanged. Terranigma does not contain it.

## Build 6 (Soul Blazer rc6, Gaia rc4, Terranigma rc4)

From the player's test on a Steam Deck.

- Soul Blazer: "saved, decided to quit playing, and the sound started to loop". Answering No to "Do you wish to continue?" ends the original game for good: the hero leaves, the music fades, and the shrine stays on screen with a sound running. The emulator does the same; no button in 100 seconds changes it. Build 6 returned to the title screen 4 seconds after the hero has left (hook at 00:F74E); that hid the real fault, see build 7. `tests/q6.py`, `tests/q8.py`, `tests/q9.py`.
- Soul Blazer and Terranigma wrote the battery save only at a clean exit. A killed program lost it. It is now on disk half a second after the last change (function taken from Gaia's framework).
- Gaia: the strips beside the original picture held another part of the map in the diary menu and in 49 of 198 scenes, South Cape among them. The game fills a 512-pixel ring from the camera to the right and later loads one column at a time, so the columns at the left belong to the map 512 pixels further on. The strips are now filled from the map data for each drawn picture, and put back afterwards. In 594 pictures compared, the original 256 columns differ in one, by 2 pixels. `tests/gw.py`, `tests/an_gw.py`, `tests/gm1.py`.
- Gaia: rooms that share a map with others showed a slice of the room next door (scenes 0AD, 0AE). The picture now stops at the game's own camera limits ($06D6, $06DA).
- Gaia: the colours of the diary menu equal the emulator's.
- Gaia: RetroAchievements removed (build switch SNESRECOMP_RETROACHIEVEMENTS, off). The other two never had it. It was casual mode only, and the Steam Deck build had no network part. Hardcore is not possible: https://docs.retroachievements.org/general/recomps-and-decomps says it is not supported for recompilations, with no date and no approval route.
- Terranigma has no wrong strips (`tests/seam.py` over 2,487 pictures).

## Build 7 (Soul Blazer rc7 only)

- "When deciding to quit playing, the music hangs and the next tune won't start." In the original the music fades and a quiet tune follows; in the port nothing followed. The song change with a fade (00:AC9A) sends F1, then 01, and waits for a 0 from the sound chip. The original port arms its MSU-1 music feature always, also without music files, and its hook at 00:ACB6 skipped the 01. A second hook was to answer instead of the chip, but did not set the processor's zero flag, so it depended on chance whether the wait ended. Nine places in the game use the routine (scripts at 00:ABF9, 00:D368, 00:F647, 00:F74E, 03:A0D0, 03:EC96, 04:8664, 04:C5B8, 04:DF96); only 00:F74E, the save scene, was played. By their texts the others include the victory over Deathtoll (00:D368), the opening of the World of Evil (03:EC96), the harp scene in Magridd's castle (04:C5B8) and Dr. Leo's scene (04:DF96). The hooks for pausing also skipped the "quiet" command F2; from a normal start the old build never sends it, the new one does (`tests/pau2.py`). Fade and pause are now taken over only while a music-pack track really plays, and the zero flag is set.
- Proof: from a normal start the old build plays no note for 17 seconds after the fade, the new one plays the next tune (`tests/q10.py`). A test from an older saved state does not show the fault, because the music feature is off in it.
- After "Rest well" the quiet tune plays; any button, or 30 seconds, leads to the title screen (`tests/q15.py`).
- The black squares of a rescue stopped at the edges of the original picture. They are one tile repeated over the text layer, which the port keeps at 256 pixels. While that tile fills the layer it now covers the whole width. At one moment: middle 66 % black, sides 23 % before and 67 % now (`tests/sq.py`, a real rescue replayed).
- The darker column on the river in the first valley is in the original too (the shadow of the bank).

## Build 8 (Soul Blazer rc8, Gaia rc5, Terranigma rc5): the audit

Looked for the kinds of faults the player had found. Found and fixed:

- Soul Blazer, status bar in widescreen: the life bar runs up to column 25, but the port cut every status line at column 15, so more than 18 points tore the bar into three pieces; the EXP number stood beside GEM. The top line is now cut behind the EXP number, the bars stay whole at the left (`tests/hud4.py`).
- Gaia, the same: ten orbs a side reach columns 2-11 and 20-29, the cut was at 11 and 21. With 40 points the tenth orb stuck to the ornament (`tests/hudg.py`).
- Gaia, item screen: it has no map size of its own and kept that of the last room, so a slice of a box showed at the right. Scenes FB, FC and FF now count as one screen (`tests/menus.py`).
- Soul Blazer, text speed option (off by default): it guessed the place of a counter on the processor's stack and overwrote other values; 51 of 138 moments differed on maps without text. It now shortens the wait at 02:B133, where the game reads its own speed variable $1B84; differences begin only where text is typed (`tests/tspeed.py`, `tests/tsp2.py`).
- Soul Blazer and Terranigma: the last picture row is black in the original, hidden by a television. In the wide picture it was a line under the middle part (`tests/lastrow2.py`).

Checked without a finding:

- All seven Soul Blazer bosses beaten by script (`tests/vic2.py` in the emulator, `tests/vic3.py` in the port, from a normal start): the next music starts each time, and the story goes on after Deathtoll, same scenes as the emulator. No change between wide and narrow picture in 5,740 pictures (`tests/flick.py`).
- The five Soul Blazer scenes left out of the map test (opening story, Master's speech, sunset at the end) and seven of Terranigma's (logos, intro, name entry, credits) match the emulator (`tests/spec.py`, `tests/tnsp.py`).
- Full-width text layers: none in Terranigma (829 maps), Gaia (198 scenes) and Soul Blazer (91 maps) besides the rescue squares (`tests/tnbg.py`).
- Pause and item screens of Soul Blazer and Gaia, and Terranigma's box (`tests/tnbox.py`). Soul Blazer in 21:9 (`tests/ultra.py`).
- Closing: all three end within a second when asked by the system, saves on disk (`tests/term.py`).
- Gaia keeps one value for sprites at $1E00: never touched by the original in 85 scenes (`tests/cell.py`).

- Gaia: Castoth, the Viper (with the Mystic Statue screen) and the arena F6 fall with the same scenes and songs as in the emulator (`tests/ib2.py`, `tests/ib3.py`). In room 8A a blow crashes the original too, when the room is entered without its story, so it proves nothing.

Not covered: a complete playthrough, the other bosses of Gaia and all of Terranigma's, sound by ear, a real Steam Deck (the player tests there).

## Music packs: Terranigma build 8 (rc8), and the other two tested

- Gaia already had it from its original port; tested with tone files and works. Soul Blazer's was repaired in build 10. See `docs/MUSIC-PACKS.md`.
- Terranigma got it new (`src/terranigma_msu.c`). Two simpler ways failed the test and are worth remembering: not sending the "play" command, and uploading a song that ends at once. In both the music was silent, but so were all sound effects: this sound program plays effects only while a song runs (`tests/tbox2.py` with POKE=1 counts the notes). The song is now uploaded with a rest that repeats.
- A real song can begin exactly like the silent replacement (two phrases, then a loop): the check after loading a state looks at the two rests as well.

## Gaia build 7, and all old-width tests looked up

- Status bar: five tile rows high, the port moved four; the lower curls of the golden frame (row 4) stayed at their 4:3 place. Found by a player. In 592 recorded moments that row holds nothing else.
- `tests/sites.py` lists every comparison with the old picture width in the three games. One more was open: Gaia's list of damage numbers (7F:3100, test at 03:C7BD) could not reach the left side. `NumberHook` fixes it; proved with a test copy that puts numbers at -60, -20, -4 and 270 (`tests/gnum.py`).
- The remaining places draw light circles (checked in the effects audit) or belong to Terranigma's magic and box loops (00:E9A2, 00:EA4A). During a spell the game blacks out the landscape; six spells were cast in the original and four of them in the port (`tests/magemu5.py`, `tests/tnmag2.py`): same picture, black to both ends. Spell effects end at the old edge.

## Soul Blazer build 9, Gaia build 6: three reports from the Steam Deck

- **Monsters invisible at the sides (Soul Blazer).** The object loop (00:85D3) was widened, but the sprite builder tests every piece again (x + 16 < $0110, at 00:87ED and 00:88A6) and dropped them: the monster moved, could hurt, and was not drawn. `SbPieceHook` lets pieces inside the wide window through. `tests/cul2.py` compares the pieces the game's own tables ask for with the sprite table: over all acts the released build drew 27 of 1,422 pieces in the sides, this one 1,288 of 1,335 (some views ran out of time, hence two totals); nothing else in memory changed at 1,635 moments. A monster fresh from its lair (object flag $0800) blinks on alternate pictures in the original too. Gaia and Terranigma already widened both tests.
- **Quitting Gaia froze the Deck.** Only Gaia copies its log to the program that started it. When that pipe is full and nobody reads it, the copying thread waits for ever, and the exit waited for the thread. Reproduced with the released rc5 package (`tests/exitq.py`, line "full"). Now the pipes never block, a closed pipe does not kill the game (Soul Blazer and Terranigma died of that), and five seconds after the order to quit the process ends in any case. That this was the cause on the user's Deck is likely, not proven.
- **Stick too sensitive (Gaia).** It reacted from 10% of the travel, without hysteresis; Gaia dashes on two quick presses. Now 25% as in Soul Blazer, a held direction ends at 60% of that, and direction borders have 7 degrees of slack; same code in all three. `tests/stick.py`: a stick resting 9% off centre made 1,047 false presses in 2,000 readings, now 0. A stored setting of exactly 10% is raised once.

## Build 6 of Terranigma (rc6): the wide picture

- Found while looking through overview pictures: figures standing in the black sides, and green sides with a black gap. Cause: the original port compared the first of the game's two maps with BG2 only, although in 606 of 798 maps BG1 shows it, and it read the width of the second map as the camera limit. So of 266 maps wider than a screen only 22 were wide; the others fell back to the original picture.
- The data are pairs of words from $0800 on, one per map: camera $081E/$0822, size $0826/$082A, blocks $0832/$083A, index mask $0862, VRAM address $0836. The tilemap address tells which background shows which map. The room's limits are $0874 and $0878. Checked over all dumps: the first map equals the picture in 2,424 of 2,443 moments, the second in 2,273 of 2,440 (`tests/tnmap2.py`).
- Both layers are now drawn from their own map. A second map with a camera of its own (dust, clouds, light) repeats. Sprites are only let into the sides as far as the room reaches.
- Old and new version over the 266 wide maps and 75 others: `tests/tnw.py`, `tests/tnwc.py`, `tests/seam3.py`.

## The stick: Soul Blazer build 12, Gaia build 10, Terranigma build 10 (2026-12-25)

A player found the stick jumpy on a Steam Deck after two attempts to calm it, while the D-pad felt right. Three causes:

- **Soul Blazer's hero walks in four directions, the stick gave eight.** The original takes the sideways half of every diagonal (`tests/diag.py`, in the emulator: up and right held together moves only right). So a push up that leaned about 23 degrees or more sent him sideways. The stick now gives four directions there. `tests/sbdg.py`, in the running game: pushed up but 30 degrees to the side, build 11 walks sideways, build 12 walks up.
- **The old 10 % outlived every update.** Soul Blazer's and Terranigma's launchers store the dead zone together with the controller (`[GamepadMap] Deadzone`, `GuidP1`) and never look at the default again; a saved profile keeps it in all three. Now 10 and 25 count as old defaults unless somebody chose them (`DeadzoneSet = 1`). `tests/dz4.py` replays the update: with the builds before, 10 % stays in those two; now it becomes the default. In Gaia a moved slider was forgotten at the next start; it is now stored when it is let go.
- **25 % was still too little.** The hero runs at full speed at once, so the default is now 40 %. Straight directions cover 60 degrees and diagonals 30 in Gaia and Terranigma.

`tests/stick4.py` imitates a thumb that aims with a spread of 12 degrees, drifts, and lets the stick spring back: Soul Blazer goes the wrong way 5.5 % of the time before, 0.1 % now; Gaia and Terranigma 7.5 % before, 1.8 % now. The numbers depend on that model; a real thumb was not measured.

Also: a simulated controller can now be attached to the real launchers and games (`tests/vpad.c`), and Select + L3 opens Soul Blazer's settings menu, which a Steam Deck could not reach.

## One settings menu for all three: Soul Blazer build 13, Gaia build 11, Terranigma build 11 (2026-12-25)

- `shared/quintet_menu.c` is the same file in all three ports, grown out of Soul Blazer's own menu by NineKain. Each game hands over a small table with its own rows. Opened with Select + L3, Esc or Insert (Gaia: also L2 + R3, as before).
- Same pages everywhere: PICTURE (with the CRT filter), WIDESCREEN, VOLUME, CONTROLS, GAME OPTIONS, SAVE STATES, RESET, QUIT. Under GAME OPTIONS stands what only one game has.
- Terranigma had no such menu. Its widescreen and 50 Hz mods can now be switched while playing; the menu's choice counts until the mod in the launcher is switched to something else.
- Gaia's old menu is no longer shown; its rows are in the new one, in Spanish too when the game runs in Spanish.
- The hosts of Gaia and Terranigma got the functions Soul Blazer's host already had (`host_api.h`).
- Faults found on the way: Soul Blazer's and Terranigma's host loaded a CRT filter only at the start, so the switch did nothing while playing; the sprite limit was never stored in any of the three, nor full screen in Gaia; after a button change in the menu the launcher's saved profile brought the old buttons back.
- Without OpenGL a filter cannot run. The menu then asks for OpenGL and says AFTER RESTART.
- Tests: `tests/qt.py` photographs every page, `tests/qt2.py` and `tests/qt3.py` press every option in the running games, look at the window's picture, and start again to see whether it stayed; `tests/lenchk.py` measures every text. Opening and closing the menu leaves the game's memory untouched, to the byte.

## Full screen and the rest of Gaia's options: Soul Blazer build 14, Gaia build 12, Terranigma build 12 (2026-12-25)

- Full screen, switched in the menu while playing and at the start, in all three games; on Windows with a real graphics card (Gaia, 1920x1080): the picture fills the screen. After a start in full screen Terranigma's window was 4:3 when it was left; fixed.
- Gaia, in the running game (`tests/qt4.py`, `tests/qt5.py`, `tests/m7menu.py`): infinite HP, DP 99, the red jewels, holding A to turn pages, item swap, HD scaling, HD Mode 7 and the three layouts of the second screen do what they say.
- STATS BOOST did nothing, also in the original port: its three values are 0 until somebody sets them on the Mods page. Without values it now takes 20 strength, 20 defence and 40 HP. What it raised stays raised after it is switched off.
- Without the ROM of another language, LANGUAGE stays on English. The language switch itself needs such a ROM and was not tested; the Spanish menu was looked at page by page (`QM_SPANISH=1`).

## One button for a conversation: Soul Blazer build 15 (2026-12-25)

- The original talks, turns pages and answers questions with B; A opens the status window. (Checked in the emulator and the port on 2026-12-27; this entry and the notes of build 15 first said that A talks, which was wrong.) The port's option "A confirms" swapped A and B while a text box is open, so with the option on a player had to change buttons in every talk.
- Now A counts as B at the places where the game waits: 02:B03A and 02:B14A (pages), 02:A14F, A212 and A298 (questions). A press that was used is taken away, so that it does not start the same talk again. The option is only about other menus now.
- `tests/shr.py`: the save at the shrine from the first page to the last with one button, old build against new, option on and off, both buttons. `tests/onebtn.py`: a button held for two seconds at the end does not start the talk again; Illusion of Gaia turns pages with both buttons, Terranigma with the one that talks (`tests/tntalk.py`), so nothing changed there.

## Not tested

- A real Steam Deck by script (two people play on one)
- Sound by ear
- A full playthrough; most bosses of Gaia and all of Terranigma's

## Known

- Gaia and Terranigma: at the end of a map or room the side is black.

## B dead in a conversation with the dog of GreenWood (2026-12-28, for build 16)

- Reported by the user: on the walk with the dog, B stopped turning the pages at "Oh, one more thing..."; only A worked. Same in build 15 here (`tests/play/dogwalk.py`).
- While the game leads the hero it locks buttons ($0326 = $2F80: A and the directions, not B). With "A CONFIRMS IN MENUS" on, the port made an A of the player's B in text boxes, and the game threw it away. Every conversation held during such a scene was affected (`tests/play/doglock.py`).
- Now A and B both reach the game as B while a text box is open, whatever the option says; the hooks of build 15 in the text routines are gone. The option is only about menus.
- Compared with build 15 (`tests/play/btnmenu.py`, `status.py`): a button held past the end of a talk, status window, item menu, equipping: no difference.
- The earlier tests missed it because the scripted player's buttons went in after the port's own button options. They go in where the pad's do now (`tests/play/mkplay.py`).
- The small letters of the stumps are the original's: a second set of letters that eight texts of the game switch on. Compared with the emulator on 13 pages in both sets: same tiles, same places (`tests/play/stump.py`).

## Soul Blazer played to the end; names torn in the staff roll (2026-12-28, for build 17)

- Whole game played by script on the port, New Game to THE END: 3,607,061 pictures, in 26 stages from saved points (`tests/play/sbplay.py port`). No crash, no freeze. Test aid: the hero's health is refilled; everything else is really played. The stops on the way were the script's (time limits, a villager in a door, a ship that takes twelve seconds to leave, a shy bird).
- One fault found by looking through the pictures: in the staff roll the top 46 lines were cut into left and right corners like the status line, so names were torn while they left at the top. The cut depended only on the option STATUS IN CORNERS.
- Now it is made only while the status line is there: its first word LEV (tiles 24C, 245, 256) stands in the top rows of the text layer. Illusion of Gaia has such a guard already; Terranigma cuts nothing.
- `tests/play/credits.py`: 14 moments of the staff roll, option on against off. Build 16: 38 of 39 pictures with text at the top cut up.

## Illusion of Gaia played to the end; save states and the sound chip's clock (2026-12-28, for build 13)

- Whole game played by script on the port (build 12), New Game to THE END: 1,667,772 pictures in 58 stages from saved points (`tests/play/iogplay.py port`). No crash, no freeze in play. Test aid: the hero's health is refilled; everything else is really played. Before that the same script played the original in the emulator. The stops on the way were the script's.
- One fault, found in the program's log: 2393 times "CPU-port guest-clock sync timed out", only after a state had been loaded. A state held the sound chip's time and its anchor in the game's time, but not the game's clock itself. After loading, the chip ran through everything played in between: 2.4 to 2.7 seconds of standstill for two minutes of play, and the music in another place.
- States hold that clock now, as in the newer engine that Soul Blazer and Terranigma use. For older states it is worked out from the values they have.
- `tests/play/statejump.py`: save, play on for two minutes, load, compare with playing straight on. Build 12: slowest picture 2436 ms, 127 messages, 9996 of 65536 bytes of the sound memory differ. With the repair: 6 ms, none, 0 bytes, also with a state of build 12. Soul Blazer 17 and Terranigma 12 pass.
- The strip of another room beside the classroom at the start is in the original too, as soon as the hero walks to the right: both rooms are one map and the camera may cross it.

## The stick was too tight: Illusion of Gaia build 14, Terranigma build 13 (2026-12-29)

- A player found Soul Blazer's stick improved but Gaia's too tight. Straight directions covered 60 degrees, diagonals 30, and the held direction reached 8 degrees further: out of a straight walk a diagonal had to be hit between 38 and 52 degrees, and the stick reacted only from 40 % of its travel. Soul Blazer has four directions and does not know this.
- Now 50 and 40 degrees, the held direction reaches 5 degrees further, and the stick reacts from 30 %. 40 counts as an old default and gives way to 30 unless somebody chose it.
- `tests/stick6.py` cuts the function out of the source and drives it with an inexact thumb: diagonals missed 11.2 % before, 1.7 % now; straight walks wrong 0.0 % before, 0.2 % now. A real thumb was not measured.
- In the running game (`tests/play/stickrun.py`, simulated controller, 22 angles): build 13 gives a plain sideways direction at 34, 146, 214 and 326 degrees; build 14 is right at all 22. The update of stored values: `tests/dz5.py`.
- Soul Blazer is unchanged.

## Linux programs that asked for too new a system library (2026-12-29; Soul Blazer build 18, Gaia 15, Terranigma 14)

- The stick code of 2026-12-25 uses `remainder()`, which has a newer version in glibc 2.43, the library of the machine that builds. It was missing in `patches/glibc_compat.h`, so the Linux programs of all three games asked for 2.43 instead of 2.35 and would not start on an older system (releases rc14 to rc21, as far as the kept programs show). Found by a question from another project, not by a test: nothing had looked at the version again after the header was written.
- The header has the function now (and `asinf`, `log10f`, which other snesrecomp projects need). `tests/pack.py` refuses to pack a program that asks for more than 2.35.
- Windows was not affected.

## Title screen colours and reduced flashing: Soul Blazer build 19, Illusion of Gaia build 16, Terranigma build 15 (2026-12-29)

- Launcher and settings menu have the colours of each game's title screen, measured in the reference emulator. The menu takes a palette from the game (`QmGame.palette`); without one it looks as before. `tests/colours.py` reads the colours from the sources and wants 4.5:1 for every text; it notices colours that are too weak. Checked by eye: all pages of the menu and the launcher's first page at 1280x800 in all three games. The launcher's other pages were not looked at.
- New page ACCESSIBILITY: REDUCED FLASHING (off by default) and STRENGTH. It works on the finished picture through recomp-ui's flash guard; the game notices nothing. While it is on, Mode 7 is shown at the normal resolution, because the sharper picture goes past the filter.
- The guard alone was not enough. It limits the step from one picture to the next to 12 of 255; with four pictures a half (7.5 flashes a second) 47 of 255 were left, almost twice the 10 % from which WCAG 2.3.1 counts a flash. `shared/flash_flicker.h` notices the flicker and lets the guard take steps of 2 while it lasts.
- `tests/flash.py strobe`: black and white written into the colours of the running game. Up to 16 flashes a second before, at most one with the option, in all three games; about three a second in Gaia and Terranigma (Soul Blazer did not show the slow flicker). Off: the same pictures as the published builds, by checksum. In 3951 pictures of ordinary play in Gaia 105 change at STANDARD.
- What it does not do: small flashes stay, and at STANDARD a single flash stays as it is (Soul Blazer's intro, picture 735). It was tested with made-up flicker, not with every flash in the games. The menu says that it is no guarantee.

## Reduced flashing: ordinary scene changes faded (2026-12-29; Soul Blazer build 20, Gaia 17, Terranigma 16)

- Only with the option on. In builds 19, 16 and 15 a lasting change of brightness long after an opposite one was taken for a flash and faded: the guard never forgets the direction of the last big change (found by the MGS project, told by the U.N. Squadron project). Our own detector added to it: it took one dark-and-bright-again for a flicker. The sign had been there: 44 changed pictures in a row in ordinary play in Gaia, passed over as harmless.
- Now the guard starts afresh after 45 calm pictures (the remedy is U.N. Squadron's). A flicker takes four big swings in a row, counted for each colour by itself: the colours of one flash turn a few pictures apart, and a small dip on the way up is no turn. Both mistakes were found with the real flash in Soul Blazer's intro.
- `tests/flash_unit.c` measures the filter without a game: a lasting cut is over after 2 pictures (11 before), Soul Blazer's flash after 2 (37 with the count before), doors and menus pass, and a flicker of 3 to 30 a second leaves at most 20 of 255 once it is noticed.
- In the games (`tests/flash.py`): ordinary play and intros change for at most 4 pictures in a row at STANDARD, 13 at MAXIMUM. Made-up flicker of up to 16 a second: at most three flashes at its start at STANDARD, which is as much as WCAG 2.3.1 allows in a second, and at most one at MAXIMUM. Option off: the same pictures as before the option existed, by checksum.

## Terranigma's playthrough: the route (2026-12-29)

- By script from New Game, so far in the reference emulator, not yet on the port. Chapters 1 and 2 and chapter 3 up to the boat replay by themselves in stages from saved points (`tests/play/tnplay.py`, last good stage `mermaid`): among them Loire's election, Sylvain Castle, the voyage, the bridge over the Colorado, Liotto and the Mermaid Tower.
- The hero's level decides whether a weapon works at all: at level 18 nothing does more than 4 damage in the castle, at 20 the silver pike does 38 to 60. The stage `train20` therefore fights in Louran up to level 20.
- Test aid as before: the hero's health is refilled; everything else is really played. The stops on the way were the script's.

## No game code in the packages: checked (2026-12-29)

- The packages are built with `SNESRECOMP_INTERPRETER_ONLY=ON`. None of the translated files (`src/gen/`) is compiled in any of the six builds, and the programs hold no function made from a game routine.
- `tests/rombytes.py` compares every position of every file in the six packages of release 24 with the ROMs, in pieces of 24 bytes: no match. Seven counting tables (21 22 23 ...) that SDL2.dll and Terranigma both have are left out. Releases before 24 were not compared.

## Testing mode with God mode (2026-12-29; Soul Blazer build 21, Gaia 18, Terranigma 17)

- Settings menu, GAME OPTIONS, heading TESTING MODE: GOD MODE, off by default, kept over a restart. The hero loses no health and does not die. Enemies still push him back.
- Every place in the ROM that writes a lower health to the hero has a hook that hands it the full value: 2 in Soul Blazer, 2 in Gaia, 7 in Terranigma. Refilling once a picture is not enough, because one strong blow can kill. In Gaia two scripts put the health straight to 0 (a clock that runs out, an answer of the player's); there the hero stands up again where the game looks for 0.
- The hooks are set when the option is first switched on. Off: after the same 1500 pictures the game's memory is equal to that of an older build without the option, byte for byte (two places in Gaia, one each in Soul Blazer and Terranigma).
- `tests/play/god.py`: a blind walk among enemies, off and on, and again with 1 health in all so that every blow kills. Soul Blazer, Underground Castle: hurt 6 times and killed with it off, never with it on. Gaia, Incan ruins: hurt 8 times and killed with it off, never with it on; health put to 0 from outside: full again with it on. Terranigma, first tower: hurt up to 4 times and killed with it off, never with it on.
- Not seen in a running game: the script command that takes health in Soul Blazer, six of Terranigma's seven places (poison and special attacks of later enemies) and the two scenes in Gaia. Their addresses are checked against the ROMs.
- The finished packages of all three games were started and run by script on Windows and Linux with the same input: same pictures. No pieces of the ROMs in them (`tests/rombytes.py`).
- `tests/godmenu.py` photographs the row and looks at the stored setting.

## Suspend and wake (2026-12-29)

- `tests/suspend.py`: the Linux program plays at its real speed, is stopped for 20 seconds and goes on. In all three games it then runs at its usual pace (no fast forward), the picture goes on and no piece of sound repeats. This imitates what a Steam Deck does to a sleeping game; it was not tried on a Deck.

## Terranigma's opening on our version, with God mode (2026-12-29)

- By script from New Game to the resurrection of Eurasia (the first tower's Guardian beaten, back in the Underworld), with the game's own God mode on instead of health refilled from outside. Blows push the hero back and show their numbers, his health stays full; being set on fire still shows its message.
- The script had stopped before the Guardian three times: it pressed the button before the hero stood still. Not a fault of the game or of God mode.
- Every new place and page of text was photographed (`Eyes` in `tests/play/play.py`, sheets with `tests/play/eyesheet.py`). About 510 of 800 pictures looked at: no wrong graphics, text or menus. The thin light streaks at the windows of the houses are in the original too.

## Soul Blazer: save states made at a shrine led back to the title (2026-12-29, build 22)

- Whoever saved with the Master, answered "Yes" to "Do you wish to continue?", made a save state while still standing there, and loaded it later, fell back to the title screen at the next button. The same when rewinding to such a moment. Builds 11 to 21. Neither the game's own saves nor the states were harmed: they load properly now.
- Cause: our code for the "Rest well" screen looks, when a state is loaded, whether a script stands in 00:F74E to F763. The rest screen waits at F753. At F75A, in the same script, the Master waits after a "Yes" until the hero steps away. The range ends at F753 now.
- `tests/play/reststate.py`: both answers, a state, loading, buttons. Build 21 fails at "Yes"; build 22 passes both, and "Rest well" still leads to the title.
- Found by playing the last boss from a saved position. The full playthrough of 2026-12-28 had not loaded a state there, and the test of build 11 had tried the rest screen only.

## Bosses and scenes with God mode (2026-12-29)

- `tests/play/godlegs.py` plays single stages from the positions the playthroughs kept, with the game's own God mode and pictures of every new place and page of text.
- Illusion of Gaia: Castoth, the Viper, the Vampires, the Sand Fanger, the Russian Glass, Dao, the Tower of Babel, Dark Gaia with the ending and the staff roll. All go on to the next stage; the health stays full.
- Terranigma: the first tower with its Guardian and the resurrection of Eurasia.
- Soul Blazer: Solid Arm, the World of Evil, Deathtoll in both forms, the ending and the start of the staff roll (build 22).

## Wide picture: dark caves lit at the side (2026-12-29, corrected in the sources, not yet in a published build)

- Soul Blazer's dark caves show a circle of light around the hero. In the wide picture a strip at the right edge was lit too, on the lines above and below the circle, and gave away the map. On those lines the game sets a window one dot wide in the last column, its way of saying "none here"; the widescreen code took a window that touches the last column for one that goes to the edge, and widened it over the whole margin. Such a window counts as empty now, in all three games.
- `tests/play/dark.py`: build 22 fails in 10 of 24 pictures, the corrected program in none.
- Still open: in the sunset scene of the ending a strip of Lisa's hair shows at the right edge about a minute before she comes into the picture.

## First Android apps (2026-12-29): Soul Blazer build 23, Gaia 19, Terranigma 18

- One Gradle project for the three (`android/`). Own ROM screen (file chooser, zip, copier header, CRC32), pad on the screen, settings menu by touch or controller, no internet permission.
- Going to the background writes the battery memory and a resume point; if Android ends the app there, the next start goes on from it. `tests/play/aside.py`: ended without a word, closed for good, and come back, right in all three games (on Linux, with the same code).
- Controllers: every one is player 1; the phone's motion sensor is not taken for a controller. `tests/play/padmap.py`: 12 of 12 buttons right at the first start, after a change in the menu with the controller alone, and after a restart, in all three games (on Linux, with a simulated controller).
- `android/check_apk.py`: signed, no pieces of the ROMs, no personal paths, entry points there.
- **Not run on an Android device or emulator.** Speed, sound, picture shape and touch are open. No CRT filter in Soul Blazer and Terranigma there.
## Release rc27 (2026-12-30): the same builds for Windows, Linux and Android

- Controllers (gaps named by the U.N. Squadron, Cybernator and ActRaiser 2 projects of the same maintainer): a second one plays player 1 too, a third takes over on Android as soon as it is used (phones that list a fingerprint reader); Select + Start for a second opens the menu; L2 and R2 can be chosen; Gaia releases held buttons when a controller goes. `tests/play/padmap.py`, five cases, 12 of 12 buttons in all three games.
- Soul Blazer, dark caves in the wide picture: `tests/play/dark.py`, a lit strip in 0 of 24 pictures (10 of 24 in build 22).
- God mode off: memory after the same walk equal to the older builds in 6 places (Gaia, Terranigma). Shrine states, sleep and wake, finished packages on Windows and Linux with the same pictures: as before.
- Terranigma by script in the emulator: the whole way from the boat through Dragoon Castle replays, and on by airplane to Mosque and through Beruga's laboratory to the guard robot on its last floor. Our own version has been played by script up to the Guardian of the first tower.
- Open: a strip of Lisa's hair at the right edge in Soul Blazer's sunset scene in the wide picture.
## Release rc28 (2026-12-30): Soul Blazer build 24, Gaia 20, Terranigma 19

- Settings menu (both faults named by the maintainer's U.N. Squadron port): holding left or right on a switch or a choice changed it about 11 times a second, with the keyboard faster still; now once a press, and holding goes on only for numbers (volume, dead zone, CRT filter).
- A full disk could empty `config.ini`, the menu's own file and `keybinds.ini`. They are now written beside the old file, which is replaced only by a complete one (`shared/safe_file.h`; menu, host and launcher). The same for the launcher's other small files: remembered ROM, keyboard profiles, Gaia's language, and recomp-ui's `pad_binds.c`, which these three games do not use.
- `tests/menu_unit.sh` checks both with the ports' own files and without a game: 10 findings with the old sources, none now in the three games. Replacing a file was also run on Windows.
- Android: the phone's Back opens the settings menu and goes one step back in it; before, SDL swallowed it. Compiled only, not run on a device.
- Licence texts of the launcher's fonts in every package (`licenses/`).
- Soul Blazer's launcher uses Lato like the other two games. The pixel font GunmanPixel is gone: its licence was not clear. Its drawn box picture is gone too. The launchers of all three games show a Super Nintendo cartridge in the American shape, drawn by the program (`hero_boxart_centered` in recomp-ui), with the label in the game's colour. Both as the maintainer wished. `tests/licences.py` refuses a package with a font whose licence text is missing.
- Checked: finished packages on Windows and Linux with the same pictures; no pieces of the ROMs; every launcher page at six sizes without cut-off text; God mode off equal to the older builds in 9 places; leaving and reopening (`aside.py`), shrine states (`reststate.py`). `padmap.py`: two of 15 cases failed while the computer was compiling (the test presses its buttons by the clock); the same two games then passed all 20 cases on a quieter machine. The Android apps are built and checked by script, not run on a device.
## Release rc30 (2026-12-30): Soul Blazer build 27, Gaia 23, Terranigma 22

Builds 25 and 26, 21 and 22, 20 and 21 went out for Android only.

- Which button accepts in our own screens: the lower one (A on an Xbox controller, Cross), the right one goes back; a new option swaps them (MENU ACCEPTS). One setting for the menu, the launcher and the Android start screen (`shared/ui_buttons.h`, ui.ini). The rewind strip follows it. Select + R opens the menu's page SAVE STATES; the framework's panel with other buttons is no longer reached.
- Launcher: the console maker's four-colour mark in the corner and the picture of the original controller, both from recomp-ui, are replaced by drawings of our own in the game's colours (`shared/launcher_art.py`, put in by `tests/pack.py`).
- Save states from the settings menu (named by the maintainer, on a phone): the line opened the framework's panel, where the lower controller button means back. It means OK in the menu, so the panel closed at once. Now a page of the menu: slot, save (asks before it replaces one), load, picture and date; the same files as before. `tests/play/states_menu.py`: saved with the buttons, walked on, saved and loaded by tapping, in all three games.
- Lines of the menu can be tapped or clicked. On Android a touch beside the buttons goes on to the menu, and the cross stands for one direction for as long as the finger stays: a finger that is never quite still changed lines by itself. Holding a direction moves about six lines a second instead of eleven.

- Windows, black window: on a Windows 11 PC (Intel UHD Graphics, driver 27.20.100.8280) nothing drawn with OpenGL or Direct3D 9 reaches the screen, without any error. The launcher is always OpenGL, Terranigma's game as a rule too. Our earlier checks took their pictures inside the program and could not see it. `shared/gl_show.h` shows a test colour at the first picture and asks the compositor whether it is in the window; if not, every finished picture is read back and shown by SDL2's Direct3D 11 renderer. SDL's own renderer asks for Direct3D 11 first. Looked at in the window on that PC; not tried on a PC where OpenGL works as it should.
- Even pixels: SDL2's renderer takes the nearest dot, so at a size that is no whole multiple lines and columns had 3 or 4 dots and patterns shimmered while scrolling. `shared/sharp_scale.h` enlarges by a whole number first and then smoothly. `tests/sharp_unit.c`: columns differed by a whole dot, now by 0.13 at most. The OpenGL presenter has the same rule (`evenPixels`). Left: with the HD filter of the 3D ground, figures and text are still the nearest dot.
- Settings menu: one push of the stick moves one line (a controller seen twice, or as keys too, moved two); off at a lower deflection than on. `tests/menu_unit.c`, 13 new cases, 7 of which failed before.
- The start says how to open the settings menu; the launcher has an Exit button; on Android the start screen shows the cartridge and an Exit button.
- ROM in a zip among other games: found by its checksum, also behind a 512-byte copier header (`shared/rom_zip.h`, `tests/ziptest.sh`).
- Terranigma, wide picture: no blue strips beside the ground when Africa returns (`SkyBesideGround`).
- Android: made for Android 14 (targetSdk 34; a phone warned about 33). SELECT, START and MENU lie beside the picture: at the bottom and the top they covered the game's text (seen on a phone). A finger resting on MENU no longer closes the menu again. Terranigma ran on a real phone in an earlier build. Build 22 was worked by touch in the Android 14 emulator (x86_64 build): every menu page, save and load, MENU held, the cross, Back. Soul Blazer 27 and Gaia 23: start, menu, save and load by touch in the same emulator.
- New tests, asked for by `tests/pack.py` before it packs a version: `tests/play/shapes.py` (every picture shape with the other options, edges enlarged) and `tests/play/scroll.py` (consecutive pictures in every shape). First full run in all three games: the edges are clean, the margins move with the middle, the game's own memory is the same in every shape but for figures that wake up earlier in Gaia's wide picture. `tests/play/statescene.py` loads the states of 95 scenes one after another: nothing of the scene before stays.
- The test copy of Gaia drew only every 16th picture while running fast (`mkplay.py`, fixed): pictures taken in Gaia before today could be up to a quarter of a second old.
- Terranigma, the box's spinning square of light in the blue corridor: as in the original, compared in the emulator.
- Scenes with 3D ground in Soul Blazer and Terranigma under OpenGL: messages on the screen were cut off at the black sides (seen with the new hint in Soul Blazer's title). Fixed in `hd_gpu.c`.
- Terranigma, wide picture: when the map appears after a continent has returned, both sides have its brown at once; the right one stayed black for half a second.
- Known: the message after saving a state counts the slots from 0, the page from 1 ("Slot 0 saved" for SLOT 1).
- Known: in Gaia's dark rooms the area beside the room is pure black while the room's own dark is a shade lighter.
## Release rc31 (2026-12-30): Soul Blazer build 28, Gaia 24, Terranigma 23

- A start screen of our own (`shared/start_screen.c`), the same source on Windows, Linux and Android, in place of recomp-ui's window; drawn in the menu's dots and colours. The host asks it before anything of recomp-ui (`start_screen`, `start_skipped` in `SnesDesktopHostGame`); recomp-ui is still linked in but no longer opens. `tests/start_unit.c` works it without a game.
- Android: `PickRom.java` is gone; the start screen runs in the game's activity and asks the phone for a file (`Game.pick`). An alias keeps old icons working. The on-screen buttons follow the one layout of all the maintainer's games (`PadLayout.java`, from the ActRaiser 2 port), sideways and upright.
- Settings menu: START SCREEN, RENDERER, FINE 3D GROUND (Soul Blazer, Terranigma), RUN-AHEAD; Soul Blazer's TEXT SPEED under ACCESSIBILITY. The message after saving a state counts the slots from 1, as the page does.
- Android, found while testing: SDL handles a new window size on Android's own thread. When that fell into the middle of a frame, the picture came out upside down with red and blue exchanged, or black, at a start or when the phone was turned. Rare (once in about a hundred starts and turns); made repeatable with a delay in a test copy of SDL. Every frame is now drawn under SDL's own lock (`DrawLock` in `shared/sharp_scale.h`): 80 fast turns without a fault.
- CRT FILTER is no longer listed on Android in the two games that cannot draw it there.
- Open: a page in Gaia's menu for the randomizer's seed and the Apocalypse patch, which the old window could choose.
## Release rc32 (2026-12-31): Soul Blazer build 29, Gaia 25, Terranigma 24

- Reported by the maintainer from the phone: at the edge of Crysta the wide picture showed black beside the map while there was more map on the other side. Terranigma and Gaia gave each side a fixed number of extra columns; now the view stops at the room's end, as the game's own camera does, and both sides share the columns (Soul Blazer did so already). Terranigma uses the framework's view anchoring; Gaia's older framework got the same (`PpuSetExtraSideSpaceAnchored`). Rooms narrower than the picture stand still in the middle. The game's camera and memory are not touched.
- Status lines and text boxes (BG3) keep their place on the screen (`PpuSetWidescreenBg3Fixed` in Terranigma's framework), as does Terranigma's icon of the thing in hand (sprites 0 to 3). The figure test lets through as much as each side shows.
- `tests/play/shapes.py` and `scroll.py` find the place of the old picture in the wide one by themselves (`origin()` in `play.py`).
- Android: SELECT and START level with L and R, the buttons keep their places when the menu opens (both from the ActRaiser 2 port), the settings menu is drawn a little smaller between them when the picture is wide (after Demon's Crest of the same maintainer), icons of our own. Messages on the screen start to the right of the MENU button when the phone lies sideways.
- On a real Android phone: the maintainer has started and played all three games in release rc31. Release rc32 has run in the Android emulator only so far.
- Terranigma's route is complete to the ending in the emulator (`tests/play/tnplay.py`, 88 stages).

## Release rc33 (2026-12-31): Soul Blazer build 30, Gaia 26, Terranigma 25

All from the maintainer's play on a phone with rc32:

- Terranigma, a white line at the bottom at the lower end of a map: the text layer's black frame covers the last row on the console; without it (`Bg3ZeroBorder`) the row lies below the map and shows the backdrop colour. `LastRow` now repeats the row above there too. The same line, dark, was in the first tower.
- Terranigma, slow motion in the first tower at 60 Hz, none at 50 Hz: the game itself misses no picture there (counted on `$42`, which stands still when the logic takes longer than a picture; 0 of 1100 at 60 and at 50 Hz, as in the emulator), so it was the device's computing time. (1) The rewind's snapshot, every sixth picture, carried a check sum over 1.2 MB: 10.2 ms for that picture against 6.6 for the others on a PC; it is left out for snapshots that never leave the memory (Soul Blazer too). (2) The wait for vblank at `$86:8009` is declared as an idle poll; the framework now accepts a clear `$4210` in one, stops before HDMA takes its clocks and interprets the last lines. Together about a quarter less per picture. Compared with the full interpretation: 450 check sums of picture and video memory equal, work memory equal but for one picture while a map loads. `TERRA_POLL=0` switches it off.
- Tried and dropped: a faster processor at 60 Hz. The sound chip's upload counts on the processor's speed and crashed.
- Health: the slow regeneration belongs to the original (the first spear, `$064A` = `$81`, one point every 256 pictures in the Underworld), as does waking with full health after a defeat. No bulb helps by itself at zero. The game still has its makers' keys on the second controller (B: full health); in a one-player game nothing reaches that port any more.
- GOD MODE is kept from one start to the next: when it is on, the start says so.
- Gaia: RENDERER says AUTO (OpenGL, as before); if OpenGL does not start, SDL's own renderer takes over instead of the program ending.

## Release rc34 (2026-12-31): Soul Blazer build 31, Gaia 27, Terranigma 26

- Terranigma has been played by script from New Game to the ending on our own version (`tests/play/tnplay.py`, all stages, GOD MODE on). Every stop on the way was a fault of the script but one: GOD MODE let him die of the sorcerers' curse of death, which is a count and no loss of health. It is lifted now as the game's Holy Water does it (`GodFrame`). Not played: the optional extras.
- Reported by the maintainer from the phone: with the menu open, 4:3 was squeezed and the wide shapes all looked alike. The picture behind the menu is the one from before the change; drawing it again would run the guest's code. It is cut or gets black sides instead (`FrozenInShape`, `host_main.c`, all three games). `tests/play/shapes_menu.py` measures the shape of a dot for every shape on a phone, the Steam Deck and a PC, with the menu open and in play.
- Reported by the maintainer: clouds cut off at the side in GrassValley after a rescue, near the end of the map. `SbHeal` kept the way a layer goes on past its end from the map before; near the start of the clouds' way both answers fit the middle. Seen here only by forcing the left-over answer (122 of 370 positions wrong before, 0 after).
- Reported by the maintainer: after the dream in GreenWood's stump the wide picture showed the upper end of the map over the island. While the next map is loaded the scroll registers still have the old position; the margin code (`SbHeal`) wrote the new map's tiles there. It waits now until the game has set the position for the map in its memory (`g_shMap`). `tests/play/transit.py` compares the video memory with the game's map after every change of the map.
- Soul Blazer: PROPORTIONS (square dots, or the console's 7:6 in the wide shapes as well); beside the MENU button of a phone the status line starts further right (`Qm_MenuButtonRight`, `PpuSetWidescreenHudLeftInset`; `tests/play/touch_status.py`).
- Terranigma, wide picture: the last row, which the console's text frame covers, is now always the one above it (66 of 410 pictures had something foreign there); sides of one colour on both sides (`ContinueEdge`, `PlainSide`, `PlainEdge`); one-coloured flashes (`FrameOfOneColour`). Gaia: the last row too (`IogWidescreenLastRow`).
- `tests/play/ends.py`: both ends of every scrolling place and the way between, in every wide shape, and each place once more after all the others. Not covered by it: text boxes and bosses at the ends.
- Known, harmless: after loading a state taken in another room one bullet in Terranigma's side strip can be missing for a single picture (`statescene.py tn`, 1 of 61 places). In the first seconds the hint on how to open the menu can cover the menu's upper edge.
- IMPORT SAVE was taken off the start screen at the maintainer's wish; `Play(srm=...)` in `tests/play/play.py` works now and showed that saves already there are used and kept.

## Release rc35 (2026-12-31): Soul Blazer build 32, Gaia 28, Terranigma 27

- At the maintainer's wish: EXPORT / IMPORT SAVES on the start screen (`shared/save_files.c`, pages in `shared/start_screen.c`; on Android `Game.give()` and `Game.pick()`). Export writes a zip without compression; import takes any zip with saves in it, a .srm or a .sav. It asks where another save is there (KEEP MINE is chosen first) and keeps the old file as `.before`; Android's resume point is put aside, because it holds the old battery memory.
- Names outside the program are fixed: `<Game>.srm`, `<Game>_slot<N>.state`, `<Game>_slot<N>.png`, `<Game>_saves_<date>_<time>.zip`; the program's own (`save.srm`, `save0.sav`) count too. Content comes before the name; what neither tells is asked (is it meant, which slot, which of two, whose state), and what is refused is named with the reason.
- Whose save is it? The games keep two check words behind each block, the sum and the exclusive or of its words, both from a start value: Soul Blazer 0x400 bytes, words at 0x3FA, start 0x3652; Illusion of Gaia 0x200, 0x1FC, 0x3652; Terranigma 0x600, 0x5FA, 0x5236. Found by comparing saves out of the test runs. So a save of another game, an empty or a damaged one is refused.
- Saves between platforms: a zip exported by the Linux program was imported by the Windows program and exported again: the same files byte by byte, with their dates; the save states ran there (all three games, states of older builds). On Android in the emulator: export, a cancelled and a failed one, import of the Linux zip, its state loaded in the game. Not tried: real phones and a real Steam Deck.
- Open: on a PC whose OpenGL does not reach the window (`shared/gl_show.h` goes over to Direct3D 11 there) Soul Blazer's window stayed black once in about 25 starts; starting it again helped. The next build shall look whether its picture arrives and start Direct3D anew.
- `tests/save_files.py` (the module with real saves, foreign ones, 400 damaged zips; address checks on) and `tests/save_pages.py` (the pages in the finished program, with pictures).
- At the maintainer's wish: held upright (width under 1.15 of the height) the picture is always 4:3 (`Qm_Upright`, `Qm_ShapeNow`); the choice stays for sideways.
- The hint on how to open the menu goes when it opens (`HintOver`).
- `tests/play/shapes_menu.py` had left out the pictures in play of two games without a word; it demands them now, and 4:3 upright.

## Release rc36 (2026-12-31): Soul Blazer build 33, Gaia 29, Terranigma 28

- A save made in the game could be lost: a save state holds the battery memory of its moment, and closing the program (on Android already leaving the app) wrote that memory to `saves/save.srm`, over anything saved since. The flush during play had known the difference all along, the other places had not. Now all go through `snesrecomp_write_game_save` (`host_main.c`): after a state with another battery memory nothing is written until the game itself has saved. Found by the maintainer's ActRaiser project; builds up to rc35 have the fault. `tests/play/oldstate.py` fails on rc35.
- At the maintainer's wish: fast forward (`Qm_Fast`, `Qm_FastKey` in the menu, `FastForward` in the host). The framework's Turbo command is its key, so it can be on any key or button (`[KeyMap] Turbo`, `[GamepadMap] Turbo`, default Tab and R2; R2 only where it was free). 2, 3 or 4 times the speed at an even pace, or as fast as it goes; every second, third or fourth picture is drawn, so about 60 a second are shown and the filter against flashing sees them as at normal speed. Off at the start, after loading a state, rewinding and a reset.
- Checked: the same work memory in every picture of the game at every speed (`STATE_TRACE`, 9300 pictures of the three games). The sound keeps its pitch and skips pieces: 5 to 10 audible joints a second in Soul Blazer and Terranigma.
- Android: a button `>>` across from MENU, upright under it; after an export the name of the zip.
- Windows, where OpenGL does not reach the window: `gl_show.h` looks whether its Direct3D picture arrives and starts Direct3D anew if not. The packages hold the SDL project's own SDL2.dll 2.32.10.
- Save states both ways: states made by the Android apps (emulator) load and play on in the Linux programs, all three games.
- Seen once in the Android emulator, not repeated in 27 starts: Gaia's app was not in front after a start, no crash in the log.
- Import: the longest game name counts (ActRaiser 2 is not ActRaiser), ActRaiser's saves are recognised.

## Release rc37 (Soul Blazer build 34, Illusion of Gaia build 30, Terranigma build 29)
- **CRT FILTER gone** (the maintainer, 2026-12-31): the line, its page, the shader files, the licence file and the credit. A choice of it in `config.ini` is dropped.
- **MENU button on every touch device** (the maintainer, 2026-12-31): at the top left of the window, over the picture, as the Android app has it. `shared/menu_button.h` draws it for SDL's renderer and for OpenGL, `Qm_Button` and `Qm_ButtonPress` in the menu say what and where. A Steam Deck counts as a touch device by itself (Gaming Mode may send a touch as a mouse click); elsewhere Windows or SDL is asked. CONTROLS, MENU BUTTON: SHOWN / HIDDEN, also on Android; hidden, a tap on its place shows it for four seconds.
- Found on the way: on a Steam Deck the button would have covered Gaia's first life points and the start of Soul Blazer's status line. Both start to the right of it now (`Qm_HudInset`, `PpuSetWidescreenHudLeftInset`), messages too; hidden, they go back to the edge. Terranigma's has room.
- Stick in Gaia and Terranigma: the held direction reaches 7 degrees further (5 before). `stick6.py`: diagonals missed 2.3 % (1.7 %), straight walks wrong 0.1 % (0.2 %); a thumb trembling by 6 degrees on an edge no longer changes it (26 changes in two seconds before).
- Gaia: Spanish words for fast forward and the new line.
- Test: `tests/menu_button.py` (clicks on the window of the finished program, both presenters). Not covered: a finger on a real Steam Deck or touch PC.
- Gaia, the sides of the wide picture at every saved place of the playthrough (`play/ends.py iog 1`; before: 14 places): 41 can scroll, the others are one screen wide. Left end, right end and the way there, looked at in 16:9: no fault. In nine places a picture of an end is black, because the hero reached a door there. 16:10 was compared by the program, not looked at one by one. Viper's room shows the next room on the right, as the original does a few steps later.

## Release rc38 (Soul Blazer build 35, Illusion of Gaia build 31, Terranigma build 30)
- Android, held upright (the maintainer, 2026-12-31): MENU stands at the top left there too, in a strip of its own above the picture, and fast forward takes its old place in the row L, SELECT, >>, START, R. The layout is ActRaiser 2's (`PadLayout.java`, 1869 screen sizes tested); the host leaves the same strip free (`MenuStrip`).
- On a device with a touch screen the start screen names the MENU button.
- The sides of the wide picture at every saved place, looked at one by one at both ends and on the way: Soul Blazer 13 places that scroll (21:9), Terranigma 43 (16:9), after Illusion of Gaia's 41. No fault. Dots that differ from 4:3 inside the original picture: Soul Blazer's distant layer is moved on purpose so that it reaches both sides; Terranigma covers eight columns at each side in 4:3, the wide picture fills them.
- New test `play/film.py`: a whole recorded playthrough again in the wide picture, filming text boxes and bosses.
- Illusion of Gaia's whole recorded playthrough in the wide picture (`play/film.py iog 2`): 48 of 57 stages exactly in step with the recording, 311 pictures of text boxes in 143 places looked at, no fault. Rooms one screen wide keep black sides, also where their own surroundings are not quite black (to be made nicer).
- New test `play/jewels.py`: fetches Illusion of Gaia's 50 Red Jewels one by one (still running).

## Release rc39 (Soul Blazer build 36, Illusion of Gaia build 32, Terranigma build 31)
- Soul Blazer, the sunset of the ending: Lisa stood at the edge of the wide picture before her entrance, without eyes and mouth (the game draws them when she comes). That scene is shown in 4:3.
- Illusion of Gaia, the hall of the jeweller's mansion: the wide picture showed a piece of the map before at the left, because the camera stands beside the map there. No sides where nothing is known about them.
- Illusion of Gaia, small dark rooms: the ends take the colour of what surrounds the room, row by row, where it is dark and even.
- Terranigma: at a room's end the eight columns the original covers showed a sliver of the next room in the inn of Louran; the colour beside them goes on over them (`HiddenColumns`).
- Illusion of Gaia: the features only it had are taken out (the maintainer, 2027-01-01): run button, item swap, hold to turn pages, languages, HD scaling, second screen, music pack, percentage completed, New Game+, item stacking and markers, randomizer, Apocalypse Gaia, the four cheats, and the whole mod loader. About 5,600 lines of Babel Recomp less. An older version's folder and settings are not read any more, its save states go on (`tests/oldgaia.py`: memory the same to the byte). What stays of its own is `src/iog_menu.c` (colours, start screen, God mode) and the wide picture. HD MODE 7 moved to PICTURE; the same line of the other two games (FINE 3D GROUND) has this name now, and is not shown on Android, where it did nothing.
- Steam Deck in Gaming Mode: full screen from the start, for the start screen and the game (after ActRaiser 2); DISPLAY is not changed by it.
- Small cures found by ActRaiser 2's final audit in the shared files: a zip that promises thousands of big files, a file name too long for the list, the box that waits for a button, a lost picture buffer, two values asked from two threads.
- Windows: Direct3D 9 is no longer offered, and SDL's own renderer begins with Direct3D 11 (black window with some old drivers; the third way, OpenGL that does not start, found by ActRaiser 2).
- Optional content of Illusion of Gaia, by script on our version (`play/jewels.py`, `play/jewels_last.py`, `play/mansion.py`): all 50 Red Jewels fetched at their own places (not in one single game: each from the saved place nearest to it), all six rewards of the jeweller, his mansion and Solid Arm. Among them the fisherman's, who pulls it up once in about thirty visits to the cave, Ann's three apples, and Snake Panic with 86 snakes in a minute (51 are needed).
- Films of whole recordings in the wide picture: Illusion of Gaia 143 places with text boxes and all seven bosses; Soul Blazer the beginning of every stage; Terranigma the beginning of each of its 120 recorded stages, New Game to the ending (270 pictures, one fault: Louran). Terranigma's rooms whose corridors reach the edge of the picture keep black sides beside their dark grey surroundings (a herbalist's shop, the lab's first hall): to be made nicer.
- Optional content of Soul Blazer (`play/sbrest.py`): of the 420 monster lairs in the game's list 16 are empty entries; the playthrough freed 396, and six of the last eight are freed now, most of them with the sword only the later worlds give. The chests it had left closed are open in the first three worlds, but for one; two lairs and the chests of the last worlds are still to be gone through.
- Optional content of Terranigma (`play/tnchestjump.py`, `play/tntowns.py`): all 132 chests of the game's own list tried on our version and in the emulator, 129 opened, text, gems and mark alike; the last three lie under something that must be broken first and stay closed in both. The towns as they look once they have grown (Loire twice, Freedom twice, Nirlake burned and rebuilt, Litz, Suncoast): every house walked through, a word with everybody, the texts the same in the 64 places seen in both (but for a lottery and people who walk about), 90 pictures looked at. The marks of the growth were set by hand: the trades that cause it are not played yet.
- The tests of the wide picture (`play/scroll.py`, `ends.py`, `film.py`) fail when the picture is never wider than 256; before, they would have passed without testing anything.

## Release v1.3.0 (before its release called rc40)
- One version number for all three games, at the top right of the start screen and everywhere else (the maintainer, 2027-01-01); before: 1.2.0-rc36, 1.1.0-rc32, 0.2.0-rc31.
- CONTINUE (the maintainer, 2027-01-01): the place is kept on leaving, when the window loses the focus and once a minute in play, in two files by turns with a checksum, beside the twelve save states (`shared/keep_place.c`); first line of the start screen; PLAY begins at the title as before; not kept at titles and after a death; switched on and off on the page SAVE STATES. `tests/continue.py`.
- CLEARER SOUND, off at first: the sound chip's voices without the console's dull filter, only for the ears; the chip itself and the game's memory stay the same to the byte (`tests/clear_sound.py`, also with run-ahead and after loading a state). Soul Blazer and Terranigma: our own mixer in `dsp_clock.c`; Illusion of Gaia: the framework's.
- Steam Deck: "Install on Steam Deck" in the package (`steamdeck/`): copies or updates the game in Games/<game>, keeps saves, settings and ROM, makes a menu entry with a drawn cartridge (`shared/cart_icon.py`) and asks SteamOS to add it to Steam, never twice. Tested in a pretend home folder (`tests/deck_install.sh`), not on a real Deck.
- The installer looks at the remembered place of the ROM each time (found by ActRaiser 1 of the same maintainer: it still named the older folder), and takes a ROM that lies in the unpacked folder along. `tests/deck_package.py` installs the finished packages.
- Ending: asked to end on the start screen while the display takes no pictures, the program is gone after five seconds, as in the game already. `tests/exitq.py` has twelve ways of ending for each package now.
- Illusion of Gaia, HD MODE 7: every sign of ours (fast forward, FPS, messages) vanished over the rotating ground, because it was drawn before the fine ground was laid over it. Drawn on the finished picture now. `tests/m7sign.py`; Terranigma's map of the world and Soul Blazer's logo had it right.
- Every menu text is measured (`tests/lenchk.py`): one of Soul Blazer's ran out of the frame.
- Windows, where OpenGL draws but the window stays black: remembered, and Auto takes Direct3D 11 at once from the next start on (`shared/gl_seen.h`; the idea and the fewer looks in `gl_show.h` are from ActRaiser 1 and 2 of the same maintainer). HD MODE 7 says so.
- Soul Blazer: the line GAME'S MENUS ACCEPT is gone, fixed at what a new installation had (A).
- The ROM list (the maintainer, 2027-01-01: the ROMs are on the Steam Deck's memory card): OTHER DRIVES leads to the home folder, every memory card, stick and disk by its name, and the whole computer; UP ONE FOLDER. Before, only the back button led there. `tests/drives.py`.
- Illusion of Gaia: the program is called GaiaSNESRecomp, like the other two (the maintainer, 2027-01-01); before, babel-recomp, the name of mrOt4's port it is based on, which stays credited.
- Optional content: NOT finished in Soul Blazer (two lairs and some chests by script) and Terranigma (the trades that make the towns grow).

## Release v1.4.0
- CHECK FOR UPDATE on the start screen (the maintainer, 2027-01-01), Windows, Steam Deck and Android: asks GitHub for the latest full release when it is pressed, shows what is new, downloads, checks size and SHA-256, unpacks beside the old files, looks whether the program names the promised version, and only then lets the files change places; when one cannot, all go back. Only files of the package are touched. No new library: WinHTTP, the system's curl, Android's HTTPS and installer. `shared/update.c`, `android/.../Update.java`.
- Tests: `update.py` (28 cases against a pretend GitHub, good and bad), `update_page.py` (the page, with pictures), `update_game.py` (the finished Steam Deck packages update themselves), `update_server.py` (the same by hand, also on Windows).
- MENU ACCEPTS is no longer on the start screen (it is in the settings, CONTROLS).
- After an update the new program opens its own log: it had taken over the old one's and copied it into itself without end (found by `update_game.py`, before any release).
- Android emulator (14): the app found a pretend newer version, the phone asked (the first time for its permission to install from this app), the app was replaced, save and ROM stayed. Not yet on a real phone.
- ActRaiser 2 (v0.19.4), our own port, is on the project's page; its files come from its own repository.
