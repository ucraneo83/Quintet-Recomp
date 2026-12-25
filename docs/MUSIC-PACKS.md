# Music packs

All three games can play other music in place of their own. No pack is included: the files are fan-made and you supply them. Without such files every game plays its own music as before. Sound effects always stay the game's.

| Game | Where the files go | Switch | Tested |
|---|---|---|---|
| Soul Blazer | folder `msu1` beside the game (or beside the ROM), files `sb_msu1-<N>.pcm` | none | title, a boss and the song after it, save and quit; Windows and Linux (`tests/msut2.py`) |
| Illusion of Gaia | folder `msu1` beside the game, any `<name>-<N>.pcm` | launcher, Mods page: "MSU-1 soundtrack" (off at first) | title, intro, seven scenes, loading a state (`tests/gmsu.py`) |
| Terranigma (from build 8) | folder `msu1` beside the game, any name that ends in `-<N>.pcm` | none | title, intro, maps, missing tracks, sound effects, loading states (`tests/tmsu.py`, `tests/tbox2.py`) |

## Terranigma

- Track N replaces the game's song N, 1 to 58 (hex $01 to $3A), the numbering of the existing Terranigma packs ("58 tracks"). The numbering was taken from the game's song table and from forum posts about those packs, not from a pack itself.
- A song without a file keeps the game's own music.
- All tracks repeat. A file `msu1/tracks.txt` can change the numbering or make a track play once: one line a song, `<song> <track> [once]`, numbers in decimal, `#` starts a comment.
- How it works: the game uploads every song to the sound processor and then sends "play". The sound processor only plays sound effects while a song runs, so the song is uploaded with its music replaced by a rest that repeats, keeping its settings for loudness, tempo and echo; the track starts when the game sends "play", stops when it sends "stop" and fades when it sends "fade". See `src/terranigma_msu.c` in the patch.
- A save state made without the pack and loaded with it keeps the game's own music until the next song starts. One made with the pack and loaded without it has no music until the next song starts.
- Not covered by a test: the fade-out, and tracks that should play once.
- With a pack a change of music can take a frame or two more or less than without, so two runs with the same input are not identical to the frame; map and position were the same at 18 of 18 moments in the first minutes.
