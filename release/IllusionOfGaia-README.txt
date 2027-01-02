Illusion of Gaia - PC and Steam Deck port
========================================

AI disclosure: what this project adds was written with Claude, an AI model from Anthropic,
under the maintainer's supervision.

Builds (CRC32 of the program)
  v1.5.0, 2027-01-01: Windows D806C516, Linux/Steam Deck CFC8658F
    New: RUN on the Y button (the left one of the four; X on a Steam Deck): hold it with a direction and the hero runs, dash attack included. The double tap still works, and RUN can be put on another button in CONTROLS. If the game's own SETUP has "use item" on Y, Y stays that. A short notice such as SLOT 1 SAVED no longer lies over the open menu. SHAPE offers AUTO (FIT), 4:3 ORIGINAL and 16:9 now; AUTO takes whichever of the two fits the screen better, and on a Steam Deck the 16:9 picture has thin black bars. HD MODE 7 is off at first, after an update too; switch it on in the menu, PICTURE, if you like it. Windows: after an update the old program's files are cleared away.
  v1.4.1, 2027-01-01: Windows A0F414F5, Linux/Steam Deck FBCABD00
    New: Steam Deck: set the frame limit to 60, that is the minimum (the ... button, Performance). With a lower limit the games ran slowly and the sound broke up; now a picture is left out instead, which was tested on a PC only. The program no longer shows an empty black window before the start screen. CHOOSE ROM: the line on top says SD CARD / OTHER DRIVES on Linux and the Steam Deck, a memory card is listed as SD CARD with its name, and while no ROM is known the list opens with these places. SAVE STATES: SAVED and PRESS AGAIN TO CONFIRM no longer stand on top of each other.
  v1.4.0, 2027-01-01: Windows 4CDDAC1B, Linux/Steam Deck 082C36BA
    New: CHECK FOR UPDATE on the start screen: the game asks GitHub for the latest version, only when you press it, shows what is new, and after UPDATE NOW downloads it, checks it and goes on as the new version. ROM, saves, settings and CONTINUE stay; a broken download changes nothing. The line MENU ACCEPTS left the start screen for it; it is in the settings menu, CONTROLS.
  v1.3.0, 2027-01-01: Windows 918A1E26, Linux/Steam Deck ED82B6A9
    New: The signs for fast forward and FPS and short messages no longer vanish over the rotating ground with HD MODE 7 on. The program is called GaiaSNESRecomp now; saves and settings go on. If you unpack over an older version, the old babel-recomp beside it can be deleted. All three games have the same version number now, v1.3.0 (before: 1.2.0-rc36, 1.1.0-rc32 and 0.2.0-rc31). CHOOSE ROM: the new line OTHER DRIVES leads straight to a memory card, a stick or another disk, on the Steam Deck by its name. CONTINUE on the start screen goes on exactly where you left off: the place is kept when you leave and once a minute while you play; PLAY starts as before, and your twelve save states are not used for it (off: settings menu, SAVE STATES). CLEARER SOUND (SETTINGS, off at first): less muffled than on the console; only what you hear changes. Steam Deck: the package has an installer, INSTALL ON STEAM DECK, which also updates and adds the game to Steam. Windows: on a PC where OpenGL shows a black window, Auto uses Direct3D 11 at once from the second start on.
  Build 32, 1.1.0-rc32, 2027-01-01: Windows 599BA457, Linux/Steam Deck B043BEA0
    New: Windows: the old Direct3D 9 is no longer among the renderers, because it shows a black window with some old graphics drivers; a choice of it counts as Auto, and Auto never ends up there either. Small dark rooms (Ishtar's studio, the houses of Watermia, the Room of Hope): the sides take the colour of what surrounds the room instead of plain black. In the hall of the jeweller's mansion the wide picture no longer shows a piece of another room at the left. What only this one of the three games had is gone: run button, item swap, hold to turn pages, language, HD scaling, second screen, music pack, percentage completed, New Game+, item stacking, randomizer, Apocalypse Gaia and the four cheats. Settings of theirs left by an older version are ignored; saves and save states go on. HD MODE 7 stands under PICTURE now. GOD MODE stays. Steam Deck in Gaming Mode: the game starts full screen, before it was a window that the Deck stretched.
  Build 31, 1.1.0-rc31, 2027-01-01: Windows 971C34EA, Linux/Steam Deck 800F309D
    New: On a device with a touch screen the start screen names the MENU button too.
  Build 30, 1.1.0-rc30, 2026-12-31: Windows F03157D8, Linux/Steam Deck C8DEE7D1
    New: The CRT FILTER is gone. On a device with a touch screen (Steam Deck, touch PC) a MENU button stands at the top left: it opens and closes the settings menu by finger; CONTROLS, MENU BUTTON hides it, and a tap on its place shows it again for a few seconds. Stick: the direction you hold reaches 7 degrees further (5 before), so a trembling thumb changes it less often.
  Build 29, 1.1.0-rc29, 2026-12-31: Windows C2CB3352, Linux/Steam Deck 9E0E5ED3
    New: A newer save is safe: after an older save state was loaded, closing the program wrote the older battery memory of that state over what had been saved in the game since. It does not any more. FAST FORWARD with Tab or R2 (both can be changed under CONTROLS): 2, 3, 4 times the speed or as fast as it goes, switched or held; the game itself computes the same, and it goes off when a state is loaded. Import recognises a save of ActRaiser too.
  Build 28, 1.1.0-rc28, 2026-12-31: Windows 49A76042, Linux/Steam Deck 05F7FEBD
    New: EXPORT / IMPORT SAVES on the start screen: everything or chosen saves into one zip, for a phone, a Steam Deck or a PC; import takes that zip, a .srm or a .sav, asks before it replaces anything and keeps the old file as .before. A window or phone held upright always shows 4:3; SHAPE is kept for sideways. The hint on how to open the menu goes when the menu opens.
  Build 27, 1.1.0-rc27, 2026-12-31: Windows B2A0F485, Linux/Steam Deck 59C041FE
    New: After SHAPE is changed in the menu the paused picture is no longer squeezed (4:3): a narrower shape shows at once, the extra width of a wider one when the menu closes. IMPORT SAVE is gone from the start screen; saves already there are used as before. No line of another place in the last row of the wide picture (a grey line in the Inca ruins).
  Build 26, 1.1.0-rc26, 2026-12-31: Windows 50D62824, Linux/Steam Deck FEE74773
    New: When GOD MODE is on, the start says so: it is kept from one start to the next. RENDERER says AUTO as in the other two games (settings kept from an older build still say OPENGL, which is the same); a PC whose OpenGL does not start gets its picture another way instead of an ended game.
  Build 25, 1.1.0-rc25, 2026-12-31: Windows CA4015A3, Linux/Steam Deck 32B5DEE5
    New: The wide picture stops at the end of a room or map and shows more of the other side there, instead of black; a room narrower than the screen stands still in the middle; status line and text boxes keep their place. Android: SELECT and START level with L and R, the buttons stay where they are when the menu opens, the menu keeps clear of them, a new icon.
  Build 24, 1.1.0-rc24, 2026-12-30: Windows 26EA5622, Linux/Steam Deck 17ED84B3
    New: a start screen of our own in place of the launcher window: the game's name, the cartridge, CHOOSE ROM with a list that works with a controller, IMPORT SAVE (the present save is kept), PLAY, EXIT GAME, and a box to skip it next time. New lines in the settings menu: START SCREEN and RENDERER under PICTURE, RUN-AHEAD (less delay, off by default) under CONTROLS. The message after saving a state names the right slot. No longer there: installing mod packages, controller profiles, choosing one controller, own shader files; see the notes.
  Build 23, 1.1.0-rc23, 2026-12-30: Windows 99820F86, Linux/Steam Deck F66ED24E
    New: Buttons in menus: A/Cross accepts and B/Circle goes back; a new option swaps them, for the settings menu and the launcher alike (MENU ACCEPTS under CONTROLS, or the box at the bottom of the launcher). The buttons in the game stay as they are. Select + R opens the new page of save states. Save states: the line in the settings menu opens a page of its own, with the same buttons as the rest and with picture and date; before, the button that opened the list closed it again. Settings menu: lines can be tapped or clicked; holding a direction moves more slowly. Windows: on some PCs the launcher or the game stayed black, although nothing failed; the picture is then shown through Direct3D 11. At every size the picture's lines and columns are now evenly wide, also with smoothing off: no shimmering while scrolling (with the HD filter of the 3D ground, figures and text still have the old scaling). Settings menu: one push of the stick moves one line; the start says how to open the menu (hold Select + Start, or Esc). The launcher has an Exit button. The ROM is found inside a zip among other games by its checksum.
  Build 20, 1.1.0-rc20, 2026-12-30: Windows A6179FA9, Linux/Steam Deck FCE63D8E
    New: the launcher shows a Super Nintendo cartridge instead of the plain symbol. Settings menu: holding left or right on a switch changes it once and no longer over and over; numbers still run on. A full disk can no longer empty the settings files. The licence texts of the launcher's fonts are in the package.
  Build 19, 1.1.0-rc19, 2026-12-30: Windows 51DCF372, Linux/Steam Deck 85CD219A
    New: controllers: every one now plays player 1, also a second one beside the Steam Deck's own; Select + Start held for a second opens the settings menu, for controllers whose sticks have no buttons; L2 and R2 can be chosen as buttons of the game. A button no longer stays held when a controller is disconnected.
  Build 18, 1.1.0-rc18, 2026-12-29: Windows 4C641743, Linux/Steam Deck 2F2DD0EB
    New: testing mode: GAME OPTIONS in the settings menu has GOD MODE, off by default. With it on the hero loses no health and does not die, for quicker test runs. It also blocks RetroAchievements for the session, as the cheats do. It stays as you left it when you close the game.
  Build 17, 1.1.0-rc17, 2026-12-29: Windows E9A4D595, Linux/Steam Deck 8C9225F4
    New: only for REDUCED FLASHING when it is switched on: ordinary scene changes no longer fade for up to about a second. With the option off nothing has changed since build 16.
  Build 16, 1.1.0-rc16, 2026-12-29: Windows 18CDAF92, Linux/Steam Deck 27F37D42
    New: the launcher and the settings menu have the colours of the title screen. New page ACCESSIBILITY in the settings menu: REDUCED FLASHING, off by default, calms flashing of the whole picture; at MAXIMUM also single flashes and fades. Small flashes stay, it is no guarantee. With the option off the game's picture is the same as in build 15.
  Build 15, 1.1.0-rc15, 2026-12-29: Windows D8D26DFB, Linux/Steam Deck AD2D2735
    New: on Linux and the Steam Deck the program starts on older systems again (glibc 2.35 or newer): since 2026-12-25 it had asked for 2.43 by mistake. The game itself is the same as in build 14.
  Build 14, 1.1.0-rc14, 2026-12-29: Windows 8FA5953B, Linux/Steam Deck F0FDCBBA
    New: the stick was too tight. A diagonal has 40 degrees now instead of 30, and out of a straight walk it no longer has to be hit within 14 degrees; the stick reacts from 30% of its travel instead of 40%. A value you chose yourself stays (settings menu, Select + L3, CONTROLS, STICK DEAD ZONE).
  Build 13, 1.1.0-rc13, 2026-12-28: Windows A7E1223B, Linux/Steam Deck AB91D4E4
    New: loading a save state after playing on for a while stopped the game (2.5 seconds for two minutes of play, longer the longer you had played) and put the music in the wrong place: the sound chip ran through all the time in between. Older save states load correctly too.
  Build 12, 1.1.0-rc12, 2026-12-25: Windows 88C77100, Linux/Steam Deck 8032AE18
    New: the cheat STATS BOOST did nothing unless values had been set on the launcher's Mods page; now it gives at least 20 strength, 20 defence and 40 HP. The cheats and the second screen are explained in the menu; a window you get back from full screen has the shape of the picture.
  Build 11, 1.1.0-rc11, 2026-12-25: Windows 3EDB240A, Linux/Steam Deck 5D8B022A
    New: one settings menu for Soul Blazer, Illusion of Gaia and Terranigma, over the paused game: Select + L3, Esc or Insert. Picture, CRT filter, picture shape, volume, buttons, stick, save states and quitting are in the same place in all three games. It replaces the old menu. New in it: run button and item swap can be switched while playing. Full screen and the sprite limit are kept after a restart.
  Build 10, 1.1.0-rc10, 2026-12-25: Windows 0986F333, Linux/Steam Deck EDFF20EA
    New: the stick's old 10% could survive every update, because the game had stored it for your controller; old standard values now give way to the new one, 40%. A value you set yourself stays, and the slider in the launcher is stored as soon as you let it go. Straight directions are wider and diagonals narrower, as on a D-pad.
  Build 9, 1.1.0-rc9, 2026-12-25: Windows B046A1BE, Linux/Steam Deck 95BB36CC
    New: small faults from the audit: the "game finished" mark (New Game+) is on disk before the game restarts; the save file is replaced in one step, so a forced end cannot leave half a file; a shaking camera at a room's edge no longer shows the room next door. A quit signal always ends the game, also while its launcher is open; the game no longer changes the output pipe of the program that started it. A zip file named .sfc is read as a zip.
  Build 8, 1.1.0-rc8, 2026-12-24: Windows E4C6DA4C, Linux/Steam Deck 516313BE
    New: stick: the launcher gave every controller its own 10% and so undid the 25%; now it is 25% there too. After letting go the hero no longer walks on or steps back (a fault of the last build).
  Build 7, 1.1.0-rc7, 2026-12-24: Windows 4B65AEA2, Linux/Steam Deck 03DBC444
    New: widescreen: the lower curls of the golden frame around the status bar stand in line with the rest again; the damage numbers of a hit also appear at the left side of the picture.
  Build 6, 1.1.0-rc6, 2026-12-24: Windows F5F582E7, Linux/Steam Deck 23A849E6
    New: quitting could freeze: the game waited for ever for Steam to read its messages; fixed. The stick is calmer: it reacts from 25% of its travel instead of 10%, and no longer flutters, so no more dashes by accident.
  Build 5, 1.1.0-rc5, 2026-12-24: Windows 5BB7EE0B, Linux/Steam Deck B9E9BFE8
    New: widescreen: the tenth orb of each life row no longer sticks to the ornament in the middle; no stray box at the right of the item screen.
  Build 4, 1.1.0-rc4, 2026-12-24: Windows 0014CA39, Linux/Steam Deck FC1387AE
    New: the strips beside the original picture showed another part of the map in the diary menu and in many rooms; fixed. RetroAchievements removed.
  Build 3, 1.1.0-rc3, 2026-12-24: Windows 2A19267E, Linux/Steam Deck 7AA4E980
    New: launcher buttons always show their whole text.
  Build 2, 1.1.0-rc2, 2026-12-24: Windows A1AA7902, Linux/Steam Deck 6638BC83
    New: the ROM can stay in its zip file.
  Build 1, 1.1.0-rc1, 2026-12-23: Windows 09716E10, Linux/Steam Deck E9694D78

What you need
  Your own ROM: Illusion of Gaia (USA).sfc, CRC32 1C3848C0. No game data is in this package.
  It may be inside a zip file, also together with other games: the right one is found by its checksum. 7z and rar do not work.

Windows
  Unpack the zip, start GaiaSNESRecomp.exe, choose CHOOSE ROM once, press PLAY. A newer version: CHECK FOR UPDATE on the start screen.
  This Windows version opens on Windows 11 (launch check).

Steam Deck
  Set the Steam Deck's frame limit to 60, that is the minimum: press the ... button, Performance.
  1. Desktop Mode: unpack the archive (right click, Extract) and open the new folder. You may put your ROM into it.
  2. Double click "Install on Steam Deck" and choose Execute if it asks. The game goes to Games/IllusionOfGaia in your home folder and into your Steam
     library, under Non-Steam. After that the unpacked folder is no longer needed.
  3. Start it, choose the ROM once, press PLAY. Tick SKIP THIS SCREEN NEXT TIME if you like; START SCREEN in the settings menu (PICTURE) brings it back.
  A newer version: CHECK FOR UPDATE on the start screen, or unpack it and do step 2 again. The program is replaced; saves, settings and the ROM stay, and Steam keeps its one entry.
  Without the installer: start GaiaSNESRecomp where it is, and in Steam choose Add a Non-Steam Game.
  The installer of v1.4.0 was used on a real Steam Deck; what is new in it (it names an old entry in Steam) was tested in a pretend home folder.

Controls
  A gamepad works at once. Keys can be changed in the settings menu (CONTROLS, KEYBOARD).
  Controller: Select + R save states, Select + R3 rewind, Select + L3 settings menu (or Select + Start, held for a second).
  The settings menu also opens with Esc or Insert. F11 opens the save-state menu.
  Fast forward: Tab or R2, once on, once more off. Speed, holding instead, and another key or button: settings menu, CONTROLS.

Saves
  What you save in the game is saves/save.srm beside the program, save states are saves/save0.sav and so on.
  Start screen, EXPORT / IMPORT SAVES: all or some of them into one zip in your Downloads folder, and back.
  Names: IllusionOfGaia.srm is what you saved in the game, IllusionOfGaia_slot1.state to IllusionOfGaia_slot12.state are save states (.png: their picture),
  IllusionOfGaia_saves_<date>_<time>.zip is all of them. Import takes the zip, any zip with saves in it, or a single file. It looks at the
  content first: a .srm of another game, an empty or damaged one is refused, whatever its name. If the name leaves something open
  it asks: is this the right one, which slot, which of two. Where you have a save already it asks too; the old one stays as .before.
  The .srm is the same on Windows, Steam Deck and Android and in other emulators. Save states are only for this program.

New in this build, compared with the original port
  - One settings menu for all three games, over the paused game (Select + L3, Esc or Insert).
  - Stick: a straight direction covers 50 degrees and a diagonal 40; the direction you hold reaches 5 degrees further.
  - Stick: it reacts from 30% of its travel (settings menu, CONTROLS, STICK DEAD ZONE). The old 10% of the first builds could survive every update; it no longer does.
  - Stick: after you let go, the hero stops. In the last build a stick that rests a little off centre could keep him walking, and a stick swinging back could make him step the other way.
  - Widescreen: the golden frame around the status bar is whole. Its lower curls had stayed where they are in the 4:3 picture.
  - Quitting no longer freezes. The game copied its messages to Steam and waited for ever when they were not read. If anything else should block the exit, the game now ends by itself after five seconds; the save is on disk before that.
  - The ROM can stay in its zip file.
  - Widescreen: the strips beside the original picture no longer show another part of the map (diary menu, South Cape and many other rooms), nor a slice of the room next door.
  - Widescreen: with 40 life points the tenth orb of each row was torn off, and the item screen showed a slice of a box at the right. Both fixed.
  - RetroAchievements is gone. The original port had it in casual mode only, and RetroAchievements does not accept hardcore from recompiled ports.
  - Fixed a permanent freeze when a save state was loaded during a change of scene.
  - Widescreen is on by default.
  - Steam Deck: the picture fills the 16:10 screen instead of leaving bars above and below.
  - Uses OpenGL by default; the previous default ran at half speed in a test on Windows.

Known
  - Rooms one screen wide keep black sides.
  - Sound was never checked by ear.

Credits and licence
  Based on Babel Recomp 1.0.1 by mrOt4 (github.com/mrOt4/babel-recomp)
  and on snesrecomp (RetroPortingToolKit): PolyForm Noncommercial 1.0.0, free to use and
  share, not to be sold. The start screen is our own; the program still contains recomp-ui by Matthew Stanley, under the MIT licence.
  Other parts have their own licences: see CREDITS.md and the folder licenses.
  Illusion of Gaia belongs to its rights holders. This is an unofficial fan project.
