Terranigma - PC and Steam Deck port
========================================

Builds (CRC32 of the program)
  Build 19, 0.2.0-rc19, 2026-12-30: Windows 8C5CB1D0, Linux/Steam Deck 634FBA41
    New: the launcher shows a Super Nintendo cartridge instead of the plain symbol. Settings menu: holding left or right on a switch changes it once and no longer over and over; numbers still run on. A full disk can no longer empty the settings files. The licence texts of the launcher's fonts are in the package.
  Build 18, 0.2.0-rc18, 2026-12-30: Windows 26A84CCA, Linux/Steam Deck 92001124
    New: controllers: every one now plays player 1, also a second one beside the Steam Deck's own; Select + Start held for a second opens the settings menu, for controllers whose sticks have no buttons; L2 and R2 can be chosen as buttons of the game.
  Build 17, 0.2.0-rc17, 2026-12-29: Windows 43E5389E, Linux/Steam Deck BE016ECE
    New: testing mode: GAME OPTIONS in the settings menu has GOD MODE, off by default. With it on the hero loses no health and does not die, for quicker test runs. It stays as you left it when you close the game.
  Build 16, 0.2.0-rc16, 2026-12-29: Windows 2DCDC4B2, Linux/Steam Deck D85F19FC
    New: only for REDUCED FLASHING when it is switched on: ordinary scene changes no longer fade for up to about a second. With the option off nothing has changed since build 15.
  Build 15, 0.2.0-rc15, 2026-12-29: Windows AA02F7D9, Linux/Steam Deck A70FE776
    New: the launcher and the settings menu have the colours of the title screen. New page ACCESSIBILITY in the settings menu: REDUCED FLASHING, off by default, calms flashing of the whole picture; at MAXIMUM also single flashes and fades. Small flashes stay, it is no guarantee. With the option off the game's picture is the same as in build 14.
  Build 14, 0.2.0-rc14, 2026-12-29: Windows E0B47969, Linux/Steam Deck 1E407DFD
    New: on Linux and the Steam Deck the program starts on older systems again (glibc 2.35 or newer): since 2026-12-25 it had asked for 2.43 by mistake. The game itself is the same as in build 13.
  Build 13, 0.2.0-rc13, 2026-12-29: Windows 4004DA56, Linux/Steam Deck 8EBFFDDE
    New: the stick was too tight. A diagonal has 40 degrees now instead of 30, and out of a straight walk it no longer has to be hit within 14 degrees; the stick reacts from 30% of its travel instead of 40%. A value you chose yourself stays (settings menu, Select + L3, CONTROLS, STICK DEAD ZONE).
  Build 12, 0.2.0-rc12, 2026-12-25: Windows FB59A859, Linux/Steam Deck 41A757AF
    New: after a start in full screen the window was 4:3 when you left it; now a window you get back from full screen has the shape of the picture.
  Build 11, 0.2.0-rc11, 2026-12-25: Windows AA8B3526, Linux/Steam Deck FC89FA80
    New: one settings menu for Soul Blazer, Illusion of Gaia and Terranigma, over the paused game: Select + L3, Esc or Insert. Picture, CRT filter, picture shape, volume, buttons, stick, save states and quitting are in the same place in all three games. The game had no such menu. Widescreen and the original 50 Hz speed can be switched while playing, and it has the CRT filter now.
  Build 10, 0.2.0-rc10, 2026-12-25: Windows 10061D3D, Linux/Steam Deck CDD53B67
    New: the stick's old 10% could survive every update, because the game had stored it for your controller; old standard values now give way to the new one, 40%. A value you set yourself stays, and the slider in the launcher is stored as soon as you let it go. Straight directions are wider and diagonals narrower, as on a D-pad.
  Build 9, 0.2.0-rc9, 2026-12-25: Windows 46CC5A2A, Linux/Steam Deck 1E122EBD
    New: small faults from the audit: two kinds of sprites were judged 16 pixels off at a room's edge. A quit signal always ends the game, also while its launcher is open; the game no longer changes the output pipe of the program that started it. A zip file named .sfc is read as a zip.
  Build 8, 0.2.0-rc8, 2026-12-25: Windows BB82C4B9, Linux/Steam Deck 23CFBF13
    New: music packs (MSU-1): put a pack's files into a folder "msu1" beside the game and its tracks play in place of the game's music. Without such files nothing changes.
  Build 7, 0.2.0-rc7, 2026-12-24: Windows 4CDF0CCA, Linux/Steam Deck 60B0DD62
    New: the picture fills a 16:10 screen such as the Steam Deck (before: black bars above and below) and a 16:9 screen; stick: the launcher gave every controller its own 10% and so undid the 25%; now it is 25% there too. After letting go the hero no longer walks on or steps back (a fault of the last build).
  Build 6, 0.2.0-rc6, 2026-12-24: Windows 74EE1701, Linux/Steam Deck B8D33ABC
    New: real widescreen on 266 maps (towns, forests, dungeons); before, only 22 of them were wide. No more figures from the next room in the black sides. The stick is calmer (reacts from 25% of its travel instead of 10%, no flutter); the game always ends when you quit, even if Steam no longer reads its messages.
  Build 5, 0.2.0-rc5, 2026-12-24: Windows A68EDCB6, Linux/Steam Deck 4EB4C485
    New: widescreen: no dark line under the middle of the picture.
  Build 4, 0.2.0-rc4, 2026-12-24: Windows A5CE1791, Linux/Steam Deck D5BDB268
    New: a save made in the game is written to disk at once, not only when the game is closed.
  Build 3, 0.2.0-rc3, 2026-12-24: Windows 64430F39, Linux/Steam Deck 04F73EEA
    New: launcher buttons and lists always show their whole text.
  Build 2, 0.2.0-rc2, 2026-12-24: Windows E5CF8C33, Linux/Steam Deck 31BB4080
    New: the ROM can stay in its zip file.
  Build 1, 0.2.0-rc1, 2026-12-23: Windows C1A916D7, Linux/Steam Deck 51FD4FD0

What you need
  Your own ROM: Terranigma (Europe).sfc, CRC32 974523FF. No game data is in this package.
  It may be inside a zip file, if that zip holds only this one ROM. 7z and rar do not work.

Windows
  Unpack the zip, start TerranigmaSNESRecomp.exe, choose "Browse For ROM" once, press PLAY.
  This Windows version was run on a Windows PC by script only; nobody has played it there yet.

Steam Deck
  1. Desktop Mode: unpack the archive into your home folder and put the ROM next to it.
  2. Start TerranigmaSNESRecomp once, choose the ROM, press PLAY. Tick "Skip launcher on boot" if you like.
  3. In Steam: Add a Non-Steam Game, pick TerranigmaSNESRecomp. Then play it from Gaming Mode.

Controls
  A gamepad works at once. Keys can be changed in the launcher (Configure).
  Controller: Select + R save states, Select + R3 rewind, Select + L3 settings menu (or Select + Start, held for a second).
  The settings menu also opens with Esc or Insert.
  F1 to F10 load a save state, Shift+F1 to F10 save one. Tab: fast forward. F12: rewind.

New in this build, compared with the original port
  - One settings menu for all three games, over the paused game (Select + L3, Esc or Insert).
  - Music packs (MSU-1), optional. Make a folder "msu1" beside the game and put the pack's .pcm files in it; any file name that ends in -<number>.pcm works, the number is the track. Track N replaces the game's song N (1 to 58), as in the existing Terranigma packs; a song without a file keeps the game's own music. Sound effects stay the game's. No pack is included.
  - Stick: a straight direction covers 50 degrees and a diagonal 40; the direction you hold reaches 5 degrees further.
  - Stick: it reacts from 30% of its travel (launcher, Controller page, Deadzone). The old 10% of the first builds could survive every update; it no longer does. The slider keeps its value without "Save Profile".
  - Stick: after you let go, the hero stops. In the last build a stick that rests a little off centre could keep him walking, and a stick swinging back could make him step the other way.
  - The picture fills the screen of a Steam Deck (16:10) and of a 16:9 screen. Before, it was a little too wide and had black bars above and below. In a window, changing the window size no longer narrows the view.
  - The ROM can stay in its zip file.
  - A save made in the game is on disk half a second later. Before, it was written only when the game was closed.
  - Runs the English European ROM. The original port only accepted the German one.
  - 60 pictures a second. That makes everything move 20 % faster than on a European console. For the original speed turn on Mods, "Original 50 Hz speed".
  - Fixed a crash while a new song loads (for example in a tourist office).
  - Widescreen that works: the port looked for the world on the wrong background layer and read a map size as the camera limit, so 244 of the 266 maps wider than a screen stayed narrow. All of them are wide now.
  - Widescreen: people and monsters of the next room no longer stand in the black sides.
  - Widescreen: no more pink, gold or blue bars beside rooms.
  - Steam Deck: the picture fills the 16:10 screen.
  - The program contains no code made from the game; everything is read from your ROM.

Known
  - At the end of a map or room the side is black.
  - Rooms one screen wide keep black sides.
  - Sound was never checked by ear.

Credits and licence
  Based on Terranigma-Recomp 0.1.0 by Benexdrake (github.com/Benexdrake/Terranigma-Recomp)
  and on snesrecomp and recomp-ui (RetroPortingToolKit). PolyForm Noncommercial 1.0.0:
  free to use and share, not to be sold. See the LICENSE files.
  What this project adds was built with Claude, from Anthropic, under the maintainer's supervision.
  Terranigma belongs to its rights holders. This is an unofficial fan project.
