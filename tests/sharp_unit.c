/* sharp_scale.h without a game: a single bright line (and a column) moves through a dark picture one pixel at a time, as when the
 * picture scrolls. How thick is it on the screen? Plain scaling: 3 dots here, 4 there. Even pixels: the same everywhere.
 * gcc -O1 -DSNESRECOMP_SDL3=0 tests/sharp_unit.c -Ishared $(sdl2-config --cflags --libs) -lm -o /tmp/sharp_unit && SDL_VIDEODRIVER=dummy /tmp/sharp_unit      (about a second) */
#include <SDL.h>
#include <stdbool.h>
#include <stdio.h>
#include <math.h>
#include "sharp_scale.h"
static double Thick(SDL_Surface *s, bool row, SDL_Rect to) {          /* light along one line across the bar, in dots */
  const Uint32 *p = s->pixels; const int n = s->pitch / 4; double sum = 0;
  if (row) for (int y = 0; y < s->h; y++) sum += (p[y * n + to.x + to.w / 2] & 255) / 255.0;
  else for (int x = 0; x < s->w; x++) sum += (p[(to.y + to.h / 2) * n + x] & 255) / 255.0;
  return sum;
}
int main(void) {
  static const struct { const char *name; int w, sw, sh, tw, th; } K[] = {
    { "4:3   on 1280x800 ", 256, 1280, 800, 1066, 800 }, { "16:10 on 1280x800 ", 308, 1280, 800, 1280, 797 }, { "16:9  on 1280x800 ", 342, 1280, 800, 1280, 718 },
    { "21:9  on 1280x800 ", 398, 1280, 800, 1280, 617 }, { "4:3   on 1920x1080", 256, 1920, 1080, 1440, 1080 }, { "16:9  on 1920x1080", 342, 1920, 1080, 1920, 1077 } };
  int bad = 0;
  SDL_setenv("QM_SHARP", "1", 1); SDL_Init(SDL_INIT_VIDEO);
  for (unsigned k = 0; k < sizeof K / sizeof *K; k++) for (int even = 0; even < 2; even++) {
    SDL_Surface *s = SDL_CreateRGBSurfaceWithFormat(0, K[k].sw, K[k].sh, 32, SDL_PIXELFORMAT_ARGB8888); SDL_Renderer *r = SDL_CreateSoftwareRenderer(s);
    SDL_Texture *t = SDL_CreateTexture(r, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, K[k].w, 224); SDL_SetTextureBlendMode(t, SDL_BLENDMODE_NONE);
    SDL_Rect from = { 0, 0, K[k].w, 224 }, to = { (K[k].sw - K[k].tw) / 2, (K[k].sh - K[k].th) / 2, K[k].tw, K[k].th }; double lo[2] = { 99, 99 }, hi[2] = { 0, 0 }; bool used = false;
    for (int dir = 0; dir < 2; dir++) for (int at = 20; at < 100; at++) {
      Uint32 *px; int pitch; SDL_LockTexture(t, NULL, (void **)&px, &pitch);
      for (int y = 0; y < 224; y++) for (int x = 0; x < K[k].w; x++) px[y * pitch / 4 + x] = (dir ? x : y) == at ? 0xffffffff : 0xff000000;
      SDL_UnlockTexture(t); SDL_SetRenderDrawColor(r, 0, 0, 0, 255); SDL_RenderClear(r); SDL_SetTextureScaleMode(t, SDL_ScaleModeNearest);
      if (even) used = SharpScale_Copy(r, t, &from, &to); else SDL_RenderCopy(r, t, &from, &to);
      SDL_RenderPresent(r); double d = Thick(s, !dir, to); lo[dir] = fmin(lo[dir], d); hi[dir] = fmax(hi[dir], d);
    }
    printf("%s %s  lines %.2f to %.2f dots, columns %.2f to %.2f dots\n", K[k].name, even ? "even " : "plain", lo[0], hi[0], lo[1], hi[1]);
    if (even && (!used || hi[0] - lo[0] > 0.18 || hi[1] - lo[1] > 0.18)) { bad++; puts("   NOT EVEN"); }
    SharpScale_Reset(); SDL_DestroyTexture(t); SDL_DestroyRenderer(r); SDL_FreeSurface(s);
  }
  puts(bad ? "FAILED" : "all even"); return bad != 0;
}
