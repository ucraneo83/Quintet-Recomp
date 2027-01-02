# Terranigma v1.5.0: what to test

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
1. Settings menu (Select + L3): try every page. Does each setting do what it says, and is it still set after a restart?
1. Only if you use a music pack: does every place play its track, do sound effects still play, and does the music change properly when you enter a house, a boss room or a story scene?
1. Steam Deck: the picture must fill the whole screen, without black bars above and below.
1. Stick: walk, let go, walk again, in all directions. The hero must stop at once when you let go and never take a step you did not ask for. In the settings menu, CONTROLS, STICK DEAD ZONE should say 30% unless you chose another value yourself.
1. Stick: walk straight and then turn into a diagonal, in all directions. Is it easy now, or still too tight? And does a straight walk stay straight?
1. Walk through towns, forests and dungeons and watch the left and right ends of the picture: the landscape must go on there, without cuts and without figures in black areas.
1. Play from the start to the first tower and beat its boss.
1. Go to the world map (underworld and later the surface) and walk a full round.
1. Open every menu, the box and the shops: is anything cut off or in the wrong place?
1. Try the "Original 50 Hz speed" mod too. Is the music right at both speeds?
1. Save, close the game, continue.
1. Listen: is the music clean, at the right speed, without crackling?
1. On the Steam Deck: does it start from Gaming Mode, and do all buttons work?

If something is wrong, make a save state just before it and send the file from the `saves` folder with a screenshot.

## Already tested automatically

- All 829 maps with an entrance visited at 60 pictures a second in 1280x800 widescreen and compared with an emulator at three moments: no crash. In 6 of 2487 comparisons one of the two had just gone through a door and the other had not.
- The same 829 maps at the original 50 Hz: no crash, always the same map as the emulator, 1730 of 2487 pictures identical.
- Save states loaded at 11 moments of a map change: no freeze.
- Windows: the finished package was started and run by script on Windows 11, without a window and without sound. Reports are welcome.
- Windows and Linux builds given the same input: identical pictures.
- Zipped and unzipped ROM: identical pictures and memory on both. In a zip with several games the right one is found by its checksum; a zip without it is refused on the start screen.

## Known

- At the end of a map or room the side is black.
- Rooms one screen wide keep black sides.
- Sound was never checked by ear.
- Play tests on a real Steam Deck have begun; none is finished.
