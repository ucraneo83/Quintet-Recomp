# Taking part

Everybody is welcome: players, testers, programmers.

## Never post game files

No ROMs, no save files with the game's data, no music, no links to them, not in issues either. Say which ROM you use by its checksum. Pull requests with game data are closed.

## Found a fault?

Open an issue and tell us:

- the game and the build number (first lines of its README.txt)
- Windows, Linux or Steam Deck
- where in the game, what you did, what you saw, and what you expected
- a photo or screenshot

If you can, also say whether the original does the same. Some oddities are the original's own, and those stay.

## Want to change something?

1. `docs/BUILD.md` shows how to build the packages: the original projects at a fixed commit plus the patches in `patches/`.
2. Make the change in that source, then renew the patch with `git diff`.
3. Test it. A good test fails on the old build and passes on the new one; see `tests/README.md`.
4. Open a pull request with the patch, the test and one or two sentences on what a player will notice.

A fault that also exists in the original port or in snesrecomp is best reported there too (addresses in `CREDITS.md`), so that everybody gains.

Small steps are easiest to accept. For bigger ideas open an issue first.

## Open work

- The same options, in the same place, in all three games
- Full playthroughs; most bosses of Illusion of Gaia and Terranigma were never tried
- Sound judged by ear
- Trying real music packs

## Licence of what you add

Changes to the ports fall under PolyForm Noncommercial 1.0.0, like the ports. Scripts and notes fall under MIT. By opening a pull request you agree to that.
