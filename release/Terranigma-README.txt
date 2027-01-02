Terranigma - PC and Steam Deck port
========================================

AI disclosure: what this project adds was written with Claude, an AI model from Anthropic,
under the maintainer's supervision.

Builds (CRC32 of the program)
  v1.5.0, 2027-01-01: Windows AF88C6A3, Linux/Steam Deck 1147F2D4
    New: CONTROLS, CONTROLLER and KEYBOARD call the Y button RUN (Y): the game itself runs while you hold it. A short notice such as SLOT 1 SAVED no longer lies over the open menu. SHAPE offers AUTO (FIT), 4:3 ORIGINAL and 16:9 now; AUTO takes whichever of the two fits the screen better, and on a Steam Deck the 16:9 picture has thin black bars. HD MODE 7 is off at first, after an update too; switch it on in the menu, PICTURE, if you like it. Windows: after an update the old program's files are cleared away.
  v1.4.1, 2027-01-01: Windows 1677A335, Linux/Steam Deck 13EFA30E
    New: Steam Deck: set the frame limit to 60, that is the minimum (the ... button, Performance). With a lower limit the games ran slowly and the sound broke up; now a picture is left out instead, which was tested on a PC only. The program no longer shows an empty black window before the start screen. CHOOSE ROM: the line on top says SD CARD / OTHER DRIVES on Linux and the Steam Deck, a memory card is listed as SD CARD with its name, and while no ROM is known the list opens with these places. SAVE STATES: SAVED and PRESS AGAIN TO CONFIRM no longer stand on top of each other.
  v1.4.0, 2027-01-01: Windows 7879ED8F, Linux/Steam Deck 1A9EBB8F
    New: CHECK FOR UPDATE on the start screen: the game asks GitHub for the latest version, only when you press it, shows what is new, and after UPDATE NOW downloads it, checks it and goes on as the new version. ROM, saves, settings and CONTINUE stay; a broken download changes nothing. The line MENU ACCEPTS left the start screen for it; it is in the settings menu, CONTROLS.
  v1.3.0, 2027-01-01: Windows 698A5270, Linux/Steam Deck 4C0EBAE7
    New: All three games have the same version number now, v1.3.0 (before: 1.2.0-rc36, 1.1.0-rc32 and 0.2.0-rc31). CHOOSE ROM: the new line OTHER DRIVES leads straight to a memory card, a stick or another disk, on the Steam Deck by its name. CONTINUE on the start screen goes on exactly where you left off: the place is kept when you leave and once a minute while you play; PLAY starts as before, and your twelve save states are not used for it (off: settings menu, SAVE STATES). CLEARER SOUND (SETTINGS, off at first): less muffled than on the console; only what you hear changes. Steam Deck: the package has an installer, INSTALL ON STEAM DECK, which also updates and adds the game to Steam. Windows: on a PC where OpenGL shows a black window, Auto uses Direct3D 11 at once from the second start on.
  Build 31, 0.2.0-rc31, 2027-01-01: Windows 30654B34, Linux/Steam Deck 6DC8AB22
    New: Windows: the old Direct3D 9 is no longer among the renderers, because it shows a black window with some old graphics drivers; a choice of it counts as Auto, and Auto never ends up there either. Wide picture: at the end of a room the outermost columns, which the original covers, no longer show a sliver of the next room (the inn of Louran). Steam Deck in Gaming Mode: the game starts full screen, before it was a window that the Deck stretched. FINE 3D GROUND is called HD MODE 7 now.
  Build 30, 0.2.0-rc30, 2027-01-01: Windows 42A948ED, Linux/Steam Deck 7D9299DC
    New: On a device with a touch screen the start screen names the MENU button too.
  Build 29, 0.2.0-rc29, 2026-12-31: Windows 03B1DCD8, Linux/Steam Deck E2519976
    New: The CRT FILTER is gone. On a device with a touch screen (Steam Deck, touch PC) a MENU button stands at the top left: it opens and closes the settings menu by finger; CONTROLS, MENU BUTTON hides it, and a tap on its place shows it again for a few seconds. Stick: the direction you hold reaches 7 degrees further (5 before), so a trembling thumb changes it less often.
  Build 28, 0.2.0-rc28, 2026-12-31: Windows EA963FD5, Linux/Steam Deck 97B157DC
    New: A newer save is safe: after an older save state was loaded, closing the program wrote the older battery memory of that state over what had been saved in the game since. It does not any more. FAST FORWARD with Tab or R2 (both can be changed under CONTROLS): 2, 3, 4 times the speed or as fast as it goes, switched or held; the game itself computes the same, and it goes off when a state is loaded. Import recognises a save of ActRaiser too.
  Build 27, 0.2.0-rc27, 2026-12-31: Windows 8C1C6CC8, Linux/Steam Deck 8170697E
    New: EXPORT / IMPORT SAVES on the start screen: everything or chosen saves into one zip, for a phone, a Steam Deck or a PC; import takes that zip, a .srm or a .sav, asks before it replaces anything and keeps the old file as .before. A window or phone held upright always shows 4:3; SHAPE is kept for sideways. The hint on how to open the menu goes when the menu opens.
  Build 26, 0.2.0-rc26, 2026-12-31: Windows DFDEB57B, Linux/Steam Deck 07C92F8C
    New: After SHAPE is changed in the menu the paused picture is no longer squeezed (4:3): a narrower shape shows at once, the extra width of a wider one when the menu closes. IMPORT SAVE is gone from the start screen; saves already there are used as before. GOD MODE also lifts the curse of death; he died of it. Wide picture: no line or dots of other places in the last row, in any room; both sides in the same colour in rooms that had one dark blue or grey side and a black one; pipes that cross the edge of a room go on; the one-coloured flashes of Bloody Mary fill the whole picture.
  Build 25, 0.2.0-rc25, 2026-12-31: Windows 56AD4E4E, Linux/Steam Deck 37FAFE38
    New: A white line no longer appears at the bottom of the wide picture at the lower end of a map. Smoother on slower devices, first seen in the first tower at 60 Hz: keeping the moments for the rewind made every sixth picture take half as long again, and the wait for the next picture is no longer worked out step by step; about a quarter less work for each picture. When GOD MODE is on, the start says so: it is kept from one start to the next.
  Build 24, 0.2.0-rc24, 2026-12-31: Windows 8DADD672, Linux/Steam Deck 7E1C0879
    New: The wide picture stops at the end of a room or map and shows more of the other side there, instead of black; a room narrower than the screen stands still in the middle; status line and text boxes keep their place. Android: SELECT and START level with L and R, the buttons stay where they are when the menu opens, the menu keeps clear of them, a new icon.
  Build 23, 0.2.0-rc23, 2026-12-30: Windows 786F3171, Linux/Steam Deck AD465A74
    New: a start screen of our own in place of the launcher window: the game's name, the cartridge, CHOOSE ROM with a list that works with a controller, IMPORT SAVE (the present save is kept), PLAY, EXIT GAME, and a box to skip it next time. New lines in the settings menu: START SCREEN and RENDERER and FINE 3D GROUND under PICTURE, RUN-AHEAD (less delay, off by default) under CONTROLS. The message after saving a state names the right slot. No longer there: installing mod packages, controller profiles, choosing one controller, own shader files; see the notes.
  Build 22, 0.2.0-rc22, 2026-12-30: Windows 5F14324F, Linux/Steam Deck 7FE867EC
    New: Buttons in menus: A/Cross accepts and B/Circle goes back; a new option swaps them, for the settings menu and the launcher alike (MENU ACCEPTS under CONTROLS, or the box at the bottom of the launcher). The buttons in the game stay as they are. Select + R opens the new page of save states. Save states: the line in the settings menu opens a page of its own, with the same buttons as the rest and with picture and date; before, the button that opened the list closed it again. Settings menu: lines can be tapped or clicked; holding a direction moves more slowly. Widescreen: no more blue strips beside the ground when Africa returns. Windows: on some PCs the launcher or the game stayed black, although nothing failed; the picture is then shown through Direct3D 11. At every size the picture's lines and columns are now evenly wide, also with smoothing off: no shimmering while scrolling (with the HD filter of the 3D ground, figures and text still have the old scaling). Settings menu: one push of the stick moves one line; the start says how to open the menu (hold Select + Start, or Esc). The launcher has an Exit button. The ROM is found inside a zip among other games by its checksum.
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
  It may be inside a zip file, also together with other games: the right one is found by its checksum. 7z and rar do not work.

Windows
  Unpack the zip, start TerranigmaSNESRecomp.exe, choose CHOOSE ROM once, press PLAY. A newer version: CHECK FOR UPDATE on the start screen.
  This Windows version opens on Windows 11 (launch check).

Steam Deck
  Set the Steam Deck's frame limit to 60, that is the minimum: press the ... button, Performance.
  1. Desktop Mode: unpack the archive (right click, Extract) and open the new folder. You may put your ROM into it.
  2. Double click "Install on Steam Deck" and choose Execute if it asks. The game goes to Games/Terranigma in your home folder and into your Steam
     library, under Non-Steam. After that the unpacked folder is no longer needed.
  3. Start it, choose the ROM once, press PLAY. Tick SKIP THIS SCREEN NEXT TIME if you like; START SCREEN in the settings menu (PICTURE) brings it back.
  A newer version: CHECK FOR UPDATE on the start screen, or unpack it and do step 2 again. The program is replaced; saves, settings and the ROM stay, and Steam keeps its one entry.
  Without the installer: start TerranigmaSNESRecomp where it is, and in Steam choose Add a Non-Steam Game.
  The installer of v1.4.0 was used on a real Steam Deck; what is new in it (it names an old entry in Steam) was tested in a pretend home folder.

Controls
  A gamepad works at once. Keys can be changed in the settings menu (CONTROLS, KEYBOARD).
  Controller: Select + R save states, Select + R3 rewind, Select + L3 settings menu (or Select + Start, held for a second).
  The settings menu also opens with Esc or Insert.
  F1 to F10 load a save state, Shift+F1 to F10 save one. Tab: fast forward. F12: rewind.
  Fast forward: Tab or R2, once on, once more off. Speed, holding instead, and another key or button: settings menu, CONTROLS.

Saves
  What you save in the game is saves/save.srm beside the program, save states are saves/save0.sav and so on.
  Start screen, EXPORT / IMPORT SAVES: all or some of them into one zip in your Downloads folder, and back.
  Names: Terranigma.srm is what you saved in the game, Terranigma_slot1.state to Terranigma_slot12.state are save states (.png: their picture),
  Terranigma_saves_<date>_<time>.zip is all of them. Import takes the zip, any zip with saves in it, or a single file. It looks at the
  content first: a .srm of another game, an empty or damaged one is refused, whatever its name. If the name leaves something open
  it asks: is this the right one, which slot, which of two. Where you have a save already it asks too; the old one stays as .before.
  The .srm is the same on Windows, Steam Deck and Android and in other emulators. Save states are only for this program.

New in this build, compared with the original port
  - One settings menu for all three games, over the paused game (Select + L3, Esc or Insert).
  - Music packs (MSU-1), optional. Make a folder "msu1" beside the game and put the pack's .pcm files in it; any file name that ends in -<number>.pcm works, the number is the track. Track N replaces the game's song N (1 to 58), as in the existing Terranigma packs; a song without a file keeps the game's own music. Sound effects stay the game's. No pack is included.
  - Stick: a straight direction covers 50 degrees and a diagonal 40; the direction you hold reaches 5 degrees further.
  - Stick: it reacts from 30% of its travel (settings menu, CONTROLS, STICK DEAD ZONE). The old 10% of the first builds could survive every update; it no longer does.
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
  and on snesrecomp (RetroPortingToolKit): PolyForm Noncommercial 1.0.0, free to use and
  share, not to be sold. The start screen is our own; the program still contains recomp-ui by Matthew Stanley, under the MIT licence.
  Other parts have their own licences: see CREDITS.md and the folder licenses.
  Terranigma belongs to its rights holders. This is an unofficial fan project.
