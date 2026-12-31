/* The start screen (shared/start_screen.c) without a game: start_unit 0|1 [ROM], worked by START_SCRIPT, pictures to START_SHOTS.
 * gcc -DROM_ZIP_CRC=0x974523FFu -DSNESRECOMP_SDL3=0 -Ishared -I<snesrecomp>/runner/src $(sdl2-config --cflags) shared/start_screen.c
 *   <snesrecomp>/runner/src/snes_overlay_draw.c tests/start_unit.c -o start_unit $(sdl2-config --libs)
 * START_SIZE=2340x1080 START_TOUCH=1: as on a phone held sideways. */
#include "start_screen.h"
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
static const QmPalette P[3] = {
 { .bg = 0x182039, .stripe = 0x212039, .row = 0x2120D6, .text = 0xE7F7FF, .mid = 0x848ED6, .dim = 0xBDB6EF, .title = 0xE7F7FF, .value = 0xFF4908, .on = 0xBDE7FF, .alarm = 0xFF9E80, .shadow = 0x0B0C16, .frame = 0xD6D7F7, .sel = 0xFFFFFF, .sel_value = 0xFFFFFF, .sel_off = 0xFFFFFF },
 { .bg = 0x000000, .stripe = 0x0D0C12, .row = 0x6B1000, .text = 0xFFFFFF, .mid = 0x73869C, .dim = 0x94A6B5, .title = 0xFFC721, .value = 0xE76921, .on = 0x9CCFFF, .alarm = 0xFF9E80, .shadow = 0x0B0C16, .frame = 0xEF8E21, .sel = 0xFFD721, .sel_value = 0xFFD721, .sel_off = 0xFFD721 } };
int main(int c, char **v) {
  const StartGame g[2] = { { "TERRANIGMA", "0.2.0-rc23", "Terranigma (Europe, English)", 0x974523FFu, "saves/save.srm", 8192, 0x2120D6, 0x4A49D6, &P[0], 0 }, { "SOUL BLAZER", "1.2.0-rc28", "Soul Blazer (USA)", 0x31B965DBu, "saves/save.srm", 8192, 0xE76121, 0xEF8E21, &P[1], 0 } };
  char rom[1024] = ""; int k = atoi(v[1]), r = StartScreen_Run(&g[k], c > 2 ? v[2] : NULL, rom, sizeof rom);
  printf("result %d rom %s skipped %d\n", r, rom, StartScreen_Skipped(&g[k], rom)); SDL_Quit(); return 0; }
