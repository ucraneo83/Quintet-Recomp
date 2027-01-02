# Soul Blazer v1.5.0: what to test

## Please try

1. New, Illusion of Gaia: hold the Y button (X on a Steam Deck) with a direction. Does the hero run, and is the button in a good place?
1. Steam Deck: set the frame limit to 60, that is the minimum (the ... button, Performance). Does the game run at full speed with a clean sound?
1. New: start the game. Is there still a black window before the start screen?
1. New: SAVE STATES, save twice into the same place. Is every message in the bottom line easy to read?
1. New: CHECK FOR UPDATE on the start screen. Does it say that you have the latest version, or offer a newer one, and does the game go on as the new one, with your saves?
1. New: play for a minute or two, leave, start again: CONTINUE on the start screen goes on at the same place. Does PLAY still begin at the title?
1. New: SETTINGS, CLEARER SOUND on and off: which do you like better?
1. New, Steam Deck: "Install on Steam Deck" in the unpacked folder (Desktop Mode). Is the game in Steam afterwards? Run it again: still one entry, saves still there?
1. New, CHOOSE ROM, SD CARD / OTHER DRIVES: is your memory card or stick in the list?
1. The start screen is new: choose the ROM, skip the screen and bring it back (settings menu, PICTURE). Is everything easy to find?
1. If you have a second controller: connect it beside the first one. Both should play. Does the menu open with Select + Start held for a second?
1. Save with the Master, answer Yes, make a save state while you still stand there, load it and press buttons: the game must go on.
1. Settings menu (Select + L3), GAME OPTIONS, GOD MODE on: enemies push the hero back but he loses no health, also from bosses. Tell us of any place where he is hurt or dies all the same, or where the story stops.
1. The new colours: is every text on the start screen and in the settings menu easy to read, also on the marked row?
1. Settings menu, ACCESSIBILITY, REDUCED FLASHING on: does the game still look right, and are large flashes calmer? (Do not test this if flashing pictures are a risk to you.)
1. The staff roll after the last boss: names must stay whole when they leave at the top.
1. Conversations: talk to people, turn the pages and answer questions with one button only, B or A. It must never start the same talk again by itself.
1. GreenWood: say Yes to the dog who wants to take a walk with you, follow him and talk to him where he waits. B must turn every page to the end.
1. Settings menu (Select + L3): try every page. Does each setting do what it says, and is it still set after a restart?
1. Stick: walk, let go, walk again, in all directions. The hero must stop at once when you let go and never take a step you did not ask for. In the settings menu, CONTROLS, STICK DEAD ZONE should say 40% unless you chose another value yourself.
1. Stick: push up and down without taking care to be exact. The hero must not turn to the side.
1. Select + L3 opens the settings menu, Select + R the save states, Select + R3 rewinds.
1. Underground Castle and other places with monsters: watch them at the left and right ends of the picture. They must be complete and must not vanish there (except the short blinking right after they leave a lair).
1. Save at the shrine and answer No to "Do you wish to continue?". The music fades, a quiet tune starts, and any button leads to the title screen. Then load the save.
1. Listen whenever the music changes, above all at boss rooms and story scenes: does the next song always start?
1. Rescue someone: the black squares must cover the whole screen, also the sides and the top.
1. Pause the game: the music must go quiet and come back.
1. Listen to the title music from the start: the drums must keep a steady beat while the logo slides in.
1. In the first cave of the valley walk close to the left wall and away again, and the same at the right wall. The picture must rest until the hero is well away from the wall, with no bar at the edge.
1. On the mountain with the painted sky, do the same at the left wall: the sky must rest too, and slant smoothly once the picture scrolls.
1. Play a new game to the first boss (Solid Arm) and beat it. Boss defeats and the scene after them could not be tested automatically.
1. Walk through doors and scroll in all directions; look for wrong tiles at the sides.
1. Release a few monster lairs and check that the villagers appear.
1. Save with the Master, close the game, continue.
1. Listen: is the music clean, at the right speed, without crackling?
1. On the Steam Deck: does it start from Gaming Mode, and do all buttons work?

If something is wrong, make a save state just before it and send the file from the `saves` folder with a screenshot.

## Already tested automatically

- The whole game played by script from New Game to THE END, in stages from saved points; the hero's health was refilled, everything else was really played.
- The walk with the dog of GreenWood from the question to his last word, with B alone and with A alone, with "A CONFIRMS IN MENUS" on and off.
- All seven bosses beaten by script from a normal start: the next music starts every time and the story goes on, also after Deathtoll.
- All 91 maps compared with an emulator, three moments each: same map and same game state every time.
- All 69 scrolling maps in 1280x800 widescreen: no garbled map.
- Title music: every note logged. Before, 19 of 100 gaps were off the beat, now 0 of 107; same notes in the same order.
- The hero moved towards and away from both side walls on all 69 scrolling maps: no crash. The edge of the picture rests in 114 of 138 cases (74 before the fixes); in the others clouds, mist, water or enemies move there. The first caves of the valley and the mountain also at 16:9.
- The seven boss rooms, 27 seconds of fighting each: no difference in behaviour.
- Save states loaded at 11 moments of a map change: no freeze.
- Windows: the finished package was started and run by script on Windows 11, without a window and without sound. Reports are welcome.
- Windows and Linux builds given the same input: identical pictures.
- Zipped and unzipped ROM: identical pictures and memory on both. In a zip with several games the right one is found by its checksum; a zip without it is refused on the start screen.

## Known

- Fixed-size rooms stay 4:3 with black sides.
- Sound was never checked by ear.
- Play tests on a real Steam Deck have begun; none is finished.
