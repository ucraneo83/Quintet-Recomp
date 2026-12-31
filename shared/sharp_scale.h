/* Even pixels at any size of the screen (SDL2's own renderer).
 *
 * The picture's 224 lines seldom fit the screen a whole number of times: on a Steam Deck a line is 3.57 dots
 * high. Taking the nearest dot makes some lines 3 dots high and others 4, some columns 4 wide and others 5;
 * every pattern shimmers as soon as the picture scrolls. Here the picture is first enlarged by a whole number,
 * hard-edged, and that is brought to the size of the screen smoothly: all pixels are equally large, and only
 * the seam between two of them is blended, over one dot at most.
 *
 * SharpScale_Copy draws `from` of `picture` to `to` and returns true; false: draw it the plain way (the sizes
 * fit, the software renderer, no render targets, SDL3, which has its own way). SharpScale_Reset: before the
 * renderer goes. QM_SHARP=1 uses it with the software renderer too, for tests/sharp_unit.c.
 *
 * Part of Quintet Enhanced Recomp. PolyForm Noncommercial 1.0.0. */
#ifndef SHARP_SCALE_H
#define SHARP_SCALE_H
#include <stdlib.h>
/* Android tells SDL about a new size of the window (the phone turned, the status bar gone) on a thread of its own, and SDL then
 * changes the drawing target and the list of drawing commands at once. In the middle of a frame that leaves a picture upside down
 * with red and blue exchanged, or a standstill. SDL holds its own lock meanwhile, so a frame is drawn under the same lock:
 * DrawLock(true) before the first call for a frame, DrawLock(false) after SDL_RenderPresent. Not around SDL_PollEvent. */
#if defined(__ANDROID__) && !SNESRECOMP_SDL3
extern SDL_mutex *Android_ActivityMutex;
static inline void DrawLock(bool on) { if (on) SDL_LockMutex(Android_ActivityMutex); else SDL_UnlockMutex(Android_ActivityMutex); }
#else
static inline void DrawLock(bool on) { (void)on; }
#endif

#if SNESRECOMP_SDL3
static inline bool SharpScale_Copy(SDL_Renderer *r, SDL_Texture *picture, const SDL_Rect *from, const SDL_Rect *to) {
  (void)r; (void)picture; (void)from; (void)to;
  return false;
}
static inline void SharpScale_Reset(void) {}
#else
static struct { SDL_Texture *big; int w, h, max_w, max_h; SDL_Renderer *of; bool off; } s_sharp;

static inline void SharpScale_Reset(void) {
  if (s_sharp.big) SDL_DestroyTexture(s_sharp.big);
  SDL_zero(s_sharp);
}

static inline bool SharpScale_Copy(SDL_Renderer *r, SDL_Texture *picture, const SDL_Rect *from, const SDL_Rect *to) {
  if (from->w <= 0 || from->h <= 0 || to->w <= 0 || to->h <= 0) return false;
  if (to->w % from->w == 0 && to->h % from->h == 0) return false;
  if (s_sharp.of != r) {
    SDL_RendererInfo i;
    const char *test = getenv("QM_SHARP");
    SDL_zero(s_sharp);
    s_sharp.of = r;
    s_sharp.off = SDL_GetRendererInfo(r, &i) != 0 || !(i.flags & SDL_RENDERER_TARGETTEXTURE) ||
                  ((i.flags & SDL_RENDERER_SOFTWARE) && !(test && *test == '1'));
    if (!s_sharp.off) { s_sharp.max_w = i.max_texture_width; s_sharp.max_h = i.max_texture_height; }
  }
  if (s_sharp.off) return false;
  /* The nearest whole number is the most even (found by the Cybernator project of the same maintainer). */
  int kx = (to->w + from->w / 2) / from->w, ky = (to->h + from->h / 2) / from->h;
  if (kx < 1) kx = 1;
  if (ky < 1) ky = 1;
  while (kx > 1 && s_sharp.max_w && from->w * kx > s_sharp.max_w) kx--;
  while (ky > 1 && s_sharp.max_h && from->h * ky > s_sharp.max_h) ky--;
  const int w = from->w * kx, h = from->h * ky;
  if (!s_sharp.big || s_sharp.w != w || s_sharp.h != h) {
    if (s_sharp.big) SDL_DestroyTexture(s_sharp.big);
    s_sharp.big = SDL_CreateTexture(r, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, w, h);
    s_sharp.w = w; s_sharp.h = h;
    if (!s_sharp.big) { s_sharp.off = true; return false; }
    SDL_SetTextureBlendMode(s_sharp.big, SDL_BLENDMODE_NONE);
    SDL_SetTextureScaleMode(s_sharp.big, SDL_ScaleModeLinear);
  }
  SDL_SetTextureScaleMode(picture, SDL_ScaleModeNearest);
  if (SDL_SetRenderTarget(r, s_sharp.big) != 0) { s_sharp.off = true; return false; }
#ifdef DRAW_LOCK_TEST                /* for a test only: the moment in which a turn of the phone does harm, made long */
  SDL_Delay(12);
#endif
  SDL_RenderCopy(r, picture, from, NULL);
  SDL_SetRenderTarget(r, NULL);
  SDL_RenderCopy(r, s_sharp.big, NULL, to);
  return true;
}
#endif
#endif
