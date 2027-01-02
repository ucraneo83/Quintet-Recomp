Soul Blazer - PC and Steam Deck port
========================================

AI disclosure: what this project adds was written with Claude, an AI model from Anthropic,
under the maintainer's supervision.

Builds (CRC32 of the program)
  v1.5.0, 2027-01-01: Windows EE8778E7, Linux/Steam Deck 9A135E7A
    New: A short notice such as SLOT 1 SAVED no longer lies over the open menu. SHAPE offers AUTO (FIT), 4:3 ORIGINAL and 16:9 now; AUTO takes whichever of the two fits the screen better, and on a Steam Deck the 16:9 picture has thin black bars. HD MODE 7 is off at first, after an update too; switch it on in the menu, PICTURE, if you like it. Windows: after an update the old program's files are cleared away.
  v1.4.1, 2027-01-01: Windows 775F4388, Linux/Steam Deck 4D7ED4B3
    New: Steam Deck: set the frame limit to 60, that is the minimum (the ... button, Performance). With a lower limit the games ran slowly and the sound broke up; now a picture is left out instead, which was tested on a PC only. The program no longer shows an empty black window before the start screen. CHOOSE ROM: the line on top says SD CARD / OTHER DRIVES on Linux and the Steam Deck, a memory card is listed as SD CARD with its name, and while no ROM is known the list opens with these places. SAVE STATES: SAVED and PRESS AGAIN TO CONFIRM no longer stand on top of each other.
  v1.4.0, 2027-01-01: Windows 81D7C06E, Linux/Steam Deck 6EAF80C0
    New: CHECK FOR UPDATE on the start screen: the game asks GitHub for the latest version, only when you press it, shows what is new, and after UPDATE NOW downloads it, checks it and goes on as the new version. ROM, saves, settings and CONTINUE stay; a broken download changes nothing. The line MENU ACCEPTS left the start screen for it; it is in the settings menu, CONTROLS.
  v1.3.0, 2027-01-01: Windows 1AF622D0, Linux/Steam Deck 9221A498
    New: All three games have the same version number now, v1.3.0 (before: 1.2.0-rc36, 1.1.0-rc32 and 0.2.0-rc31). CHOOSE ROM: the new line OTHER DRIVES leads straight to a memory card, a stick or another disk, on the Steam Deck by its name. CONTINUE on the start screen goes on exactly where you left off: the place is kept when you leave and once a minute while you play; PLAY starts as before, and your twelve save states are not used for it (off: settings menu, SAVE STATES). CLEARER SOUND (SETTINGS, off at first): less muffled than on the console; only what you hear changes. Steam Deck: the package has an installer, INSTALL ON STEAM DECK, which also updates and adds the game to Steam. Windows: on a PC where OpenGL shows a black window, Auto uses Direct3D 11 at once from the second start on. The line GAME'S MENUS ACCEPT is gone: A accepts in the game's own menus, as on every new installation before.
  Build 36, 1.2.0-rc36, 2027-01-01: Windows 94B36C8B, Linux/Steam Deck 682CD45B
    New: Windows: the old Direct3D 9 is no longer among the renderers, because it shows a black window with some old graphics drivers; a choice of it counts as Auto, and Auto never ends up there either. In the ending Lisa no longer stands at the edge of the wide picture, without a face, before she comes in: the sunset is shown in 4:3. Steam Deck in Gaming Mode: the game starts full screen, before it was a window that the Deck stretched. FINE 3D GROUND is called HD MODE 7 now.
  Build 35, 1.2.0-rc35, 2027-01-01: Windows B272D0E2, Linux/Steam Deck 450BE51E
    New: On a device with a touch screen the start screen names the MENU button too.
  Build 34, 1.2.0-rc34, 2026-12-31: Windows 77250F74, Linux/Steam Deck B9525C03
    New: The CRT FILTER is gone. On a device with a touch screen (Steam Deck, touch PC) a MENU button stands at the top left: it opens and closes the settings menu by finger; CONTROLS, MENU BUTTON hides it, and a tap on its place shows it again for a few seconds.
  Build 33, 1.2.0-rc33, 2026-12-31: Windows 8AD469B7, Linux/Steam Deck 3A77A53C
    New: A newer save is safe: after an older save state was loaded, closing the program wrote the older battery memory of that state over what had been saved in the game since. It does not any more. FAST FORWARD with Tab or R2 (both can be changed under CONTROLS): 2, 3, 4 times the speed or as fast as it goes, switched or held; the game itself computes the same, and it goes off when a state is loaded. Import recognises a save of ActRaiser too.
  Build 32, 1.2.0-rc32, 2026-12-31: Windows 704EB4E2, Linux/Steam Deck C4309007
    New: EXPORT / IMPORT SAVES on the start screen: everything or chosen saves into one zip, for a phone, a Steam Deck or a PC; import takes that zip, a .srm or a .sav, asks before it replaces anything and keeps the old file as .before. A window or phone held upright always shows 4:3; SHAPE is kept for sideways. The hint on how to open the menu goes when the menu opens.
  Build 31, 1.2.0-rc31, 2026-12-31: Windows 1E139D92, Linux/Steam Deck 8550B159
    New: After SHAPE is changed in the menu the paused picture is no longer squeezed (4:3): a narrower shape shows at once, the extra width of a wider one when the menu closes. IMPORT SAVE is gone from the start screen; saves already there are used as before. New line WIDESCREEN, PROPORTIONS: SQUARE as before, or CONSOLE 4:3: figures and text as wide as in 4:3 in every wide shape. After the dream in GreenWood's stump the wide picture showed another part of the map until the place was left. After a rescue drifting clouds could be cut off at the side of the wide picture near the end of a map. On a phone held sideways the status line starts to the right of the MENU button.
  Build 30, 1.2.0-rc30, 2026-12-31: Windows 0CBB439D, Linux/Steam Deck 3F38626A
    New: Smoother on slower devices: keeping the moments for the rewind made every sixth picture take half as long again. When GOD MODE is on, the start says so: it is kept from one start to the next.
  Build 29, 1.2.0-rc29, 2026-12-31: Windows F4318E12, Linux/Steam Deck 70B1DD50
    New: Android: SELECT and START level with L and R, the buttons stay where they are when the menu opens, the menu keeps clear of them, a new icon.
  Build 28, 1.2.0-rc28, 2026-12-30: Windows 1FC7935C, Linux/Steam Deck 12B71A56
    New: a start screen of our own in place of the launcher window: the game's name, the cartridge, CHOOSE ROM with a list that works with a controller, IMPORT SAVE (the present save is kept), PLAY, EXIT GAME, and a box to skip it next time. New lines in the settings menu: START SCREEN and RENDERER and FINE 3D GROUND under PICTURE, RUN-AHEAD (less delay, off by default) under CONTROLS. The message after saving a state names the right slot. No longer there: installing mod packages, controller profiles, choosing one controller, own shader files; see the notes. TEXT SPEED is under ACCESSIBILITY now.
  Build 27, 1.2.0-rc27, 2026-12-30: Windows E2000E16, Linux/Steam Deck 65C6C6B1
    New: Buttons in menus: A/Cross accepts and B/Circle goes back; a new option swaps them, for the settings menu and the launcher alike (MENU ACCEPTS under CONTROLS, or the box at the bottom of the launcher). The buttons in the game stay as they are. Select + R opens the new page of save states. Save states: the line in the settings menu opens a page of its own, with the same buttons as the rest and with picture and date; before, the button that opened the list closed it again. Settings menu: lines can be tapped or clicked; holding a direction moves more slowly. Windows: on some PCs the launcher or the game stayed black, although nothing failed; the picture is then shown through Direct3D 11. At every size the picture's lines and columns are now evenly wide, also with smoothing off: no shimmering while scrolling (with the HD filter of the 3D ground, figures and text still have the old scaling). Settings menu: one push of the stick moves one line; the start says how to open the menu (hold Select + Start, or Esc). The launcher has an Exit button. The ROM is found inside a zip among other games by its checksum.
  Build 24, 1.2.0-rc24, 2026-12-30: Windows 835791AA, Linux/Steam Deck CA9DCDCC
    New: the launcher has the same font as in the other two games; its drawn box picture is gone: the launchers of all three games now show a Super Nintendo cartridge. Settings menu: holding left or right on a switch changes it once and no longer over and over; numbers still run on. A full disk can no longer empty the settings files. The licence texts of the launcher's fonts are in the package.
  Build 23, 1.2.0-rc23, 2026-12-30: Windows 3FEB8175, Linux/Steam Deck 3D0BA6E4
    New: widescreen: in dark caves the right edge is no longer lit where the light does not reach. controllers: every one now plays player 1, also a second one beside the Steam Deck's own; Select + Start held for a second opens the settings menu, for controllers whose sticks have no buttons; L2 and R2 can be chosen as buttons of the game.
  Build 22, 1.2.0-rc22, 2026-12-29: Windows BC0063FC, Linux/Steam Deck 2C865EE4
    New: save states made at a shrine right after saving: loading one and pressing any button threw you back to the title screen (builds 11 to 21; your saves and states are not harmed, such states load properly now). The port took the Master waiting after your Yes for the Rest well screen.
  Build 21, 1.2.0-rc21, 2026-12-29: Windows A0A2CDF4, Linux/Steam Deck 2DBB1208
    New: testing mode: GAME OPTIONS in the settings menu has GOD MODE, off by default. With it on the hero loses no health and does not die, for quicker test runs. It stays as you left it when you close the game.
  Build 20, 1.2.0-rc20, 2026-12-29: Windows 419F7721, Linux/Steam Deck 8ADD2300
    New: only for REDUCED FLASHING when it is switched on: ordinary scene changes no longer fade for up to about a second. With the option off nothing has changed since build 19.
  Build 19, 1.2.0-rc19, 2026-12-29: Windows 9C8EE506, Linux/Steam Deck 892DB07F
    New: the launcher and the settings menu have the colours of the title screen. New page ACCESSIBILITY in the settings menu: REDUCED FLASHING, off by default, calms flashing of the whole picture; at MAXIMUM also single flashes and fades. Small flashes stay, it is no guarantee. With the option off the game's picture is the same as in build 18.
  Build 18, 1.2.0-rc18, 2026-12-29: Windows 1C48E8B2, Linux/Steam Deck 343AE865
    New: on Linux and the Steam Deck the program starts on older systems again (glibc 2.35 or newer): since 2026-12-25 it had asked for 2.43 by mistake. The game itself is the same as in build 17.
  Build 17, 1.2.0-rc17, 2026-12-28: Windows 27A0B9BD, Linux/Steam Deck 4A57C1F9
    New: names in the staff roll are no longer torn apart at the top of the wide picture. The top of the picture is spread to the corners only while the status line is on screen.
  Build 16, 1.2.0-rc16, 2026-12-28: Windows 9EC79BF8, Linux/Steam Deck 4DDC4AD5
    New: B turns the pages in every conversation again. In scenes in which the game leads the hero, such as the walk with the dog of GreenWood, B did nothing and only A worked. A and B do the same in every text box now, whatever the setting for A and B says.
  Build 15, 1.2.0-rc15, 2026-12-25: Windows 77B87082, Linux/Steam Deck 3F779614
    New: one button for a whole conversation: the button that talks (B) also turns the pages and answers questions, as on the console, whatever the setting for A and B says. A turns pages too.
  Build 14, 1.2.0-rc14, 2026-12-25: Windows 20A94CDC, Linux/Steam Deck 33563D58
    New: a window you get back from full screen has the shape of the picture.
  Build 13, 1.2.0-rc13, 2026-12-25: Windows 80309D42, Linux/Steam Deck 309A6E85
    New: one settings menu for Soul Blazer, Illusion of Gaia and Terranigma, over the paused game: Select + L3, Esc or Insert. Picture, CRT filter, picture shape, volume, buttons, stick, save states and quitting are in the same place in all three games. What only Soul Blazer has (text speed, A confirms in text) is under GAME OPTIONS. The sprite limit setting is kept after a restart.
  Build 12, 1.2.0-rc12, 2026-12-25: Windows 81B11DD2, Linux/Steam Deck BAAF1B5C
    New: the hero walks in four directions, but the stick gave him eight, and the game always takes the sideways half of a diagonal: a push up that leaned a little to the side sent him sideways. The stick now gives four clean directions. Also: the stick's old 10% could survive every update, because the game had stored it for your controller; old standard values now give way to the new one, 40%. A value you set yourself stays, and the slider in the launcher is stored as soon as you let it go. Select + L3 opens the settings menu.
  Build 11, 1.2.0-rc11, 2026-12-25: Windows FDB53310, Linux/Steam Deck 9F9DEADF
    New: small faults from the audit: a state loaded on the "Rest well" screen leads back to the title again; in 4:3 the game's own test decides which figures are drawn. A quit signal always ends the game, also while its launcher is open; the game no longer changes the output pipe of the program that started it. A zip file named .sfc is read as a zip.
  Build 10, 1.2.0-rc10, 2026-12-24: Windows AA963AAF, Linux/Steam Deck E6783E6D
    New: stick: the launcher gave every controller its own 10% and so undid the 25%; now it is 25% there too. After letting go the hero no longer walks on or steps back (a fault of the last build). Music packs (MSU-1) play again; with a pack the game was silent. At 21:9 no more strip of wrong tiles at the left edge.
  Build 9, 1.2.0-rc9, 2026-12-24: Windows B146FF11, Linux/Steam Deck F294365B
    New: widescreen: monsters and people at the sides of the picture are drawn; before, they were invisible there although they moved and could hurt you. Also the game always ends when you quit, even if Steam no longer reads its messages; the stick no longer flutters between two directions.
  Build 8, 1.2.0-rc8, 2026-12-24: Windows 2868FC85, Linux/Steam Deck C10244EC
    New: widescreen: the life bars stay in one piece however long they are, and the EXP number stands beside its label; no dark line under the middle of the picture; the text speed option no longer disturbs scenes without text.
  Build 7, 1.2.0-rc7, 2026-12-24: Windows 9EAC0A37, Linux/Steam Deck 36F367CF
    New: the music no longer hangs when one song fades into another, as after saving and stopping; pausing lowers the music again; the black squares of a rescue cover the whole wide picture; after "Rest well" the quiet tune plays and any button leads to the title screen.
  Build 6, 1.2.0-rc6, 2026-12-24: Windows CAC92AE6, Linux/Steam Deck 77427A14
    New: after saving, "No" to "Do you wish to continue?" leads back to the title screen; a save is written to disk at once, not only when the game is closed.
  Build 5, 1.2.0-rc5, 2026-12-24: Windows 286172D3, Linux/Steam Deck 4A057BCC
    New: the title music no longer drags while the logo slides in (a fault of the original game).
  Build 4, 1.2.0-rc4, 2026-12-24: Windows 5B478AD8, Linux/Steam Deck 84713933
    New: the painted sky on the mountain rests too while you walk near a side wall.
  Build 3, 1.2.0-rc3, 2026-12-24: Windows 592F30E6, Linux/Steam Deck 5BDC3193
    New: near a side wall the picture no longer shifts and no bar appears at the edge; launcher buttons show their whole text.
  Build 2, 1.2.0-rc2, 2026-12-24: Windows 08ECFA6B, Linux/Steam Deck E07645ED
    New: the ROM can stay in its zip file.
  Build 1, 1.2.0-rc1, 2026-12-23: Windows 0D84068B, Linux/Steam Deck 89F8BCCB

What you need
  Your own ROM: Soul Blazer (USA).sfc, CRC32 31B965DB. No game data is in this package.
  It may be inside a zip file, also together with other games: the right one is found by its checksum. 7z and rar do not work.

Windows
  Unpack the zip, start SoulBlazerSNESRecomp.exe, choose CHOOSE ROM once, press PLAY. A newer version: CHECK FOR UPDATE on the start screen.
  This Windows version opens on Windows 11 (launch check).

Steam Deck
  Set the Steam Deck's frame limit to 60, that is the minimum: press the ... button, Performance.
  1. Desktop Mode: unpack the archive (right click, Extract) and open the new folder. You may put your ROM into it.
  2. Double click "Install on Steam Deck" and choose Execute if it asks. The game goes to Games/SoulBlazer in your home folder and into your Steam
     library, under Non-Steam. After that the unpacked folder is no longer needed.
  3. Start it, choose the ROM once, press PLAY. Tick SKIP THIS SCREEN NEXT TIME if you like; START SCREEN in the settings menu (PICTURE) brings it back.
  A newer version: CHECK FOR UPDATE on the start screen, or unpack it and do step 2 again. The program is replaced; saves, settings and the ROM stay, and Steam keeps its one entry.
  Without the installer: start SoulBlazerSNESRecomp where it is, and in Steam choose Add a Non-Steam Game.
  The installer of v1.4.0 was used on a real Steam Deck; what is new in it (it names an old entry in Steam) was tested in a pretend home folder.

Controls
  A gamepad works at once. Keys can be changed in the settings menu (CONTROLS, KEYBOARD).
  Controller: Select + R save states, Select + R3 rewind, Select + L3 settings menu (or Select + Start, held for a second).
  The settings menu also opens with Esc or Insert.
  B is the sword and also talks, opens and examines, as on the console; A opens the status window. In conversations both turn the pages and answer questions.
  In other menus A confirms; for B, as on the console, turn off "A CONFIRMS IN MENUS" under GAME OPTIONS.
  Fast forward: Tab or R2, once on, once more off. Speed, holding instead, and another key or button: settings menu, CONTROLS.

Saves
  What you save in the game is saves/save.srm beside the program, save states are saves/save0.sav and so on.
  Start screen, EXPORT / IMPORT SAVES: all or some of them into one zip in your Downloads folder, and back.
  Names: SoulBlazer.srm is what you saved in the game, SoulBlazer_slot1.state to SoulBlazer_slot12.state are save states (.png: their picture),
  SoulBlazer_saves_<date>_<time>.zip is all of them. Import takes the zip, any zip with saves in it, or a single file. It looks at the
  content first: a .srm of another game, an empty or damaged one is refused, whatever its name. If the name leaves something open
  it asks: is this the right one, which slot, which of two. Where you have a save already it asks too; the old one stays as .before.
  The .srm is the same on Windows, Steam Deck and Android and in other emulators. Save states are only for this program.

New in this build, compared with the original port
  - One settings menu for all three games, over the paused game (Select + L3, Esc or Insert).
  - Music packs (MSU-1, optional files the original port can play instead of the game's music) work again. With a pack present the game was silent.
  - Ultra-wide screens (21:9): no strip of wrong tiles at the left edge. The picture is 496 columns wide at most, so a 21:9 screen has narrow black bars left and right.
  - Stick: four clean directions, no diagonals. The hero walks in four directions only and the game turned every diagonal into a step to the side.
  - Stick: it reacts from 40% of its travel (settings menu, CONTROLS, STICK DEAD ZONE). The old 10% of the first builds could survive every update; it no longer does.
  - Stick: after you let go, the hero stops. In the last build a stick that rests a little off centre could keep him walking, and a stick swinging back could make him step the other way.
  - Widescreen: monsters and people at the sides of the picture are drawn now. The game tested every piece of a figure against the old screen width, so they stood there invisible. A monster that has just left its lair still blinks for a moment; that is the original.
  - The ROM can stay in its zip file.
  - The music no longer hangs when one song fades into another. The original port skipped the game's fade for its optional music packs even without a pack, so the next song could stay away for good, for example after saving and stopping. Pausing lowers the music again too.
  - After saving, "No" to "Do you wish to continue?" plays the quiet farewell tune; any button (or 30 seconds) then leads to the title screen. The original game stops there for good and waits to be switched off.
  - Widescreen: long life bars were torn into three pieces and the EXP number stood beside GEM. Both bars are whole now.
  - The text speed option (off by default) shortens the pause between letters at the right place. Before, it also changed memory that had nothing to do with text.
  - Widescreen: the black squares that close and open the picture at a rescue cover the whole width.
  - A save made in the game is on disk half a second later. Before, it was written only when the game was closed.
  - The title music keeps its tempo. On the console it drags for four seconds while the logo slides in, because a sliding drum note sends the sound program into a loop of 250 turns.
  - Runs your unmodified US cartridge ROM. The original port needed a fan-patched ROM.
  - Widescreen: near a side wall the picture jumped a few pixels while walking and a bar of wrong colour showed at the edge. Both are gone.
  - Widescreen: fixed garbage tiles that covered part of the picture on 12 of the 69 scrolling maps.
  - Steam Deck: the picture fills the 16:10 screen.
  - Fixed a possible crash when the game makes a system call during a screen interrupt (found in Terranigma, same engine family).
  - The program contains no code made from the game; everything is read from your ROM.

Known
  - Fixed-size rooms stay 4:3 with black sides.
  - Sound was never checked by ear.

Credits and licence
  Based on soulblazerecomp 1.1.5 by NineKain (github.com/NineKain/soulblazerecomp)
  and on snesrecomp (RetroPortingToolKit): PolyForm Noncommercial 1.0.0, free to use and
  share, not to be sold. The start screen is our own; the program still contains recomp-ui by Matthew Stanley, under the MIT licence.
  Other parts have their own licences: see CREDITS.md and the folder licenses.
  Soul Blazer belongs to its rights holders. This is an unofficial fan project.
