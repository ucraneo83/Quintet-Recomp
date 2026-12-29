/*
 * Is the whole picture flickering? A helper in front of recomp-ui's flash guard (recomp_flash_guard.h).
 *
 * The guard limits how far the average colour moves from one shown frame to the next. What the player sees of a
 * flicker is that step times the frames each half lasts: at 12 of 255 and four frames a half (7.5 flashes a second)
 * 47 of 255 are left, almost twice the 10 % from which WCAG 2.3.1 counts a flash. So while the picture goes to and
 * fro, the host gives the guard a much smaller step (kFlickerStep); 2 of 255 keeps even three flashes a second
 * (ten frames a half) below that line. A cut, a fade or a single flash is no flicker and changes nothing here.
 *
 * Part of Quintet Enhanced Recomp. PolyForm Noncommercial 1.0.0.
 */
#pragma once
#include <stddef.h>
#include <stdint.h>

enum { kFlickerStep = 2, kFlickerSwing = 20, kFlickerSlack = 6, kFlickerGap = 30, kFlickerHold = 45 };

typedef struct FlashFlicker {
  int valid, hold, since;            /* frames the flicker still counts; frames since the last big turn */
  int low[3], high[3], dir[3];       /* per colour: the range since the last turn, and where it is going */
} FlashFlicker;

/* One frame as the game drew it, BGRA. Returns non-zero while the picture flickers. */
static inline int FlashFlicker_Frame(FlashFlicker *f, const uint8_t *px, int w, int h, size_t pitch) {
  uint64_t sum[3] = { 0, 0, 0 };
  long n = 0;
  int turn = 0;
  for (int y = 0; y < h; y += 2)
    for (int x = 0; x < w; x += 2, n++) {
      const uint8_t *p = px + (size_t)y * pitch + (size_t)x * 4;
      sum[0] += p[0]; sum[1] += p[1]; sum[2] += p[2];
    }
  if (!n) return 0;
  for (int c = 0; c < 3; c++) {
    const int v = (int)(sum[c] / (uint64_t)n);
    if (!f->valid) { f->low[c] = f->high[c] = v; f->dir[c] = 0; continue; }
    if (v > f->high[c]) f->high[c] = v;
    if (v < f->low[c]) f->low[c] = v;
    if (f->dir[c] >= 0 && v <= f->high[c] - kFlickerSlack) {        /* it was rising and comes back down */
      if (f->dir[c] && f->high[c] - f->low[c] >= kFlickerSwing) turn = 1;
      f->dir[c] = -1; f->low[c] = v;
    } else if (f->dir[c] <= 0 && v >= f->low[c] + kFlickerSlack) {
      if (f->dir[c] && f->high[c] - f->low[c] >= kFlickerSwing) turn = 1;
      f->dir[c] = 1; f->high[c] = v;
    }
  }
  f->valid = 1;
  if (f->hold > 0) f->hold--;
  if (f->since < 1000) f->since++;
  if (turn) {
    if (f->since <= kFlickerGap) f->hold = kFlickerHold;            /* the second turn within half a second */
    f->since = 0;
  }
  return f->hold > 0;
}
