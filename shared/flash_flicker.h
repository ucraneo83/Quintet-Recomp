/*
 * Is the whole picture flickering? A helper in front of recomp-ui's flash guard (recomp_flash_guard.h).
 *
 * The guard limits how far the average colour moves from one shown frame to the next. What the player sees of a
 * flicker is that step times the frames each half lasts: at 12 of 255 and four frames a half (7.5 flashes a second)
 * 47 of 255 are left, almost twice the 10 % from which WCAG 2.3.1 counts a flash. So while the picture goes to and
 * fro, the guard gets a much smaller step (kFlickerStep); 2 of 255 keeps even three flashes a second (ten frames
 * a half) below that line. A cut, a single flash or a door (dark and bright again) is no flicker: it takes the
 * fourth big turn, each within kFlickerGap frames of the one before. A turn is big when the colour goes back by
 * kFlickerSwing; a dip on the way up is none.
 * The guard also never forgets the direction of the last big change, so a lasting cut much later was taken for a
 * flash and faded. After kCalmFrames untouched frames it starts afresh (found by the MGS and U.N. Squadron projects;
 * the remedy is U.N. Squadron's).
 * tests/flash_unit.c measures all this without a game. It lowers a risk, it is no guarantee.
 *
 * Part of Quintet Enhanced Recomp. PolyForm Noncommercial 1.0.0.
 */
#pragma once
#include <stddef.h>
#include <stdint.h>
#include "recomp_flash_guard.h"

enum { kFlickerStep = 2, kFlickerSwing = 20, kFlickerGap = 30, kFlickerHold = 45, kFlickerTurns = 4, kCalmFrames = 45 };

typedef struct FlashFlicker {
  int valid, hold;                   /* frames the flicker still counts */
  int calm;                          /* frames the guard has left alone */
  /* Per colour, for the colours of one flash often turn a few frames apart: */
  int low[3], high[3], dir[3];       /* the range since the last turn, and where it is going */
  int since[3], turns[3];            /* frames since the last big turn; big turns in a row */
} FlashFlicker;

/* One frame as the game drew it, BGRA. Returns non-zero while the picture flickers. */
static inline int FlashFlicker_Frame(FlashFlicker *f, const uint8_t *px, int w, int h, size_t pitch) {
  uint64_t sum[3] = { 0, 0, 0 };
  long n = 0;
  for (int y = 0; y < h; y += 2)
    for (int x = 0; x < w; x += 2, n++) {
      const uint8_t *p = px + (size_t)y * pitch + (size_t)x * 4;
      sum[0] += p[0]; sum[1] += p[1]; sum[2] += p[2];
    }
  if (!n) return 0;
  if (f->hold > 0) f->hold--;
  for (int c = 0; c < 3; c++) {
    int turn = 0;
    const int v = (int)(sum[c] / (uint64_t)n);
    if (!f->valid) { f->low[c] = f->high[c] = v; f->dir[c] = 0; continue; }
    if (v > f->high[c]) f->high[c] = v;
    if (v < f->low[c]) f->low[c] = v;
    if (f->dir[c] >= 0 && v <= f->high[c] - kFlickerSwing) {        /* it was rising and comes back down */
      turn = f->dir[c] != 0;
      f->dir[c] = -1; f->low[c] = v;
    } else if (f->dir[c] <= 0 && v >= f->low[c] + kFlickerSwing) {
      turn = f->dir[c] != 0;
      f->dir[c] = 1; f->high[c] = v;
    }
    if (f->since[c] < 1000) f->since[c]++;
    if (turn) {
      f->turns[c] = f->turns[c] && f->since[c] <= kFlickerGap ? f->turns[c] + 1 : 1;
      if (f->turns[c] >= kFlickerTurns) f->hold = kFlickerHold;
      f->since[c] = 0;
    }
  }
  f->valid = 1;
  return f->hold > 0;
}

/* The guard with all of that, for one frame, in place. limit: the step chosen by the player. */
static inline int FlashFlicker_Apply(FlashFlicker *f, RecompFlashGuard *g, int limit, uint8_t *px, int w, int h, size_t pitch) {
  recomp_flash_guard_set_limit(g, FlashFlicker_Frame(f, px, w, h, pitch) ? kFlickerStep : limit);
  if (recomp_flash_guard_apply(g, px, w, h, pitch)) { f->calm = 0; return 1; }
  if (++f->calm >= kCalmFrames) {
    f->calm = 0;
    recomp_flash_guard_reset(g);
    (void)recomp_flash_guard_apply(g, px, w, h, pitch);            /* it keeps this frame, so the next flash is still caught */
  }
  return 0;
}
