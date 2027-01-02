# Illusion of Gaia v1.5.0: what to test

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
1. If you have a second controller: connect it beside the first one. Both should play. Does the menu open with Select + Start held for a second?
1. Settings menu (Select + L3), GAME OPTIONS, GOD MODE on: enemies push the hero back but he loses no health, also from bosses. Tell us of any place where he is hurt or dies all the same, or where the story stops.
1. The new colours: is every text on the start screen and in the settings menu easy to read, also on the marked row?
1. Settings menu, ACCESSIBILITY, REDUCED FLASHING on: does the game still look right, and are large flashes calmer? (Do not test this if flashing pictures are a risk to you.)
1. Save states: save, play on for ten minutes or more, then load. The game must go on at once and the music must be that of the place where you saved.
1. Settings menu (Select + L3): try every page. Does each setting do what it says, and is it still set after a restart?
1. Stick: walk, let go, walk again, in all directions. The hero must stop at once when you let go and never take a step you did not ask for. In the settings menu, CONTROLS, STICK DEAD ZONE should say 30% unless you chose another value yourself.
1. Stick: walk straight and then turn into a diagonal, in all directions. Is it easy now, or still too tight? And does a straight walk stay straight?
1. Quit the game in every way you use: QUIT GAME in the menu, and Exit game in the Steam menu. It must end within a few seconds.
1. Walk slowly and in curves with the stick: Will must not dash by himself, and a real double push must still make him dash.
1. Look at the left and right ends of the picture in the diary menu and right after entering a room: the map must continue there without a straight cut.
1. Load save states often, also while the screen is black between two scenes. It must never freeze.
1. Play to the first boss (Castoth) and beat it.
1. Look at the sides of the picture in big outdoor scenes.
1. Save at a Dark Space, close the game, continue.
1. Listen: is the music clean, at the right speed, without crackling?
1. On the Steam Deck: does it start from Gaming Mode, and do all buttons work?

If something is wrong, make a save state just before it and send the file from the `saves` folder with a screenshot.

## Already tested automatically

- The whole game played by script from New Game to THE END, in 58 stages from saved points (with build 12, which differs only in the save states); the hero's health was refilled, everything else was really played.
- A save state loaded two minutes later: the game goes on at once, and the memory of the sound chip is the same as without loading. On build 12 this test fails.
- All 198 scenes that have an entrance, compared with an emulator at three moments: 512 of 594 pictures identical, the others the same scene a few frames apart.
- The same tour in 1280x800 widescreen, with and without the corrected strips: the original 256 columns never change.
- Save states loaded at 20 moments of a scene change: no freeze (before the fix it froze at 80 to 120 frames).
- Windows: the finished package was started and run by script on Windows 11, without a window and without sound. Reports are welcome.
- Windows and Linux builds given the same input: identical pictures.
- Zipped and unzipped ROM: identical pictures and memory on both. In a zip with several games the right one is found by its checksum; a zip without it is refused on the start screen.

## Known

- Rooms one screen wide keep black sides.
- Sound was never checked by ear.
- Play tests on a real Steam Deck have begun; none is finished.
