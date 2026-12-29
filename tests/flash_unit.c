/* The flash filter without a game: made-up pictures of one colour through the same steps as in the host.
 * cc -O2 -I<recomp-ui>/src -I../shared flash_unit.c <recomp-ui>/src/common/recomp_flash_guard.c -o flash_unit && ./flash_unit
 * Wanted: ordinary scene changes are over quickly; a flicker of any speed is small in the end. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "recomp_flash_guard.h"
#include "flash_flicker.h"
enum { W = 32, H = 28 };
static RecompFlashGuard *g; static FlashFlicker f; static int limit, bad;
static uint32_t px[W * H];
static int longest, run;            /* the longest run of pictures the filter changed */
static void colour(int r, int gr, int b) {
  const uint32_t c = 0xFF000000u | (uint32_t)r << 16 | (uint32_t)gr << 8 | (uint32_t)b;
  for (int i = 0; i < W * H; i++) px[i] = c;
  FlashFlicker_Apply(&f, g, limit, (uint8_t *)px, W, H, W * 4);
  run = px[0] != c ? run + 1 : 0;
  if (run > longest) longest = run;
}
static int show(int v) {          /* one picture of grey v; what is shown */
  for (int i = 0; i < W * H; i++) px[i] = 0xFF000000u | (uint32_t)v * 0x010101u;
  FlashFlicker_Apply(&f, g, limit, (uint8_t *)px, W, H, W * 4);
  return px[0] & 0xFF;
}
static void begin(int l) { limit = l; recomp_flash_guard_reset(g); memset(&f, 0, sizeof f); }
/* pictures until what is shown is what the game drew (within 3) */
static int settle(int v) { int n = 0; while (abs(show(v) - v) > 3 && n < 400) n++; return n; }
static void still(int v, int n) { while (n--) show(v); }
static void ramp(int a, int b, int n) { for (int i = 1; i <= n; i++) show(a + (b - a) * i / n); }
static void want(const char *what, int l, int got, int max) { printf("%-46s limit %2d: %3d (at most %d) %s\n", what, l, got, max, got <= max ? "ok" : "BAD"); bad += got > max; }
int main(void) {
  g = recomp_flash_guard_create();
  for (int l = 12; l >= 6; l -= 6) {
    begin(l); still(150, 100); settle(20); still(20, 200); want("lasting cut long after an opposite one", l, settle(150), l == 12 ? 4 : 24);
    begin(l); still(120, 5); ramp(120, 0, 16); still(0, 10); ramp(0, 120, 16); want("a door: out in 16 pictures, black, in again", l, settle(120), l == 12 ? 10 : 24);
    begin(l); still(20, 100); ramp(20, 120, 16); still(120, 300); ramp(120, 0, 16); still(0, 10); ramp(0, 120, 16); want("a door later on", l, settle(120), l == 12 ? 10 : 24);
    begin(l); still(20, 100); settle(120); still(120, 200); settle(0); still(0, 10); want("a door with hard cuts, ten pictures black", l, settle(120), l == 12 ? 12 : 24);
    begin(l); still(120, 200); settle(30); still(30, 60); settle(120); still(120, 60); want("a menu opened and closed, a second each", l, settle(30), l == 12 ? 4 : 24);
    begin(l); still(120, 60); show(255); show(255); still(120, 2); want("after a single short flash", l, settle(120), l == 12 ? 14 : 30);
    /* one flash whose colours rise and fall a few pictures apart, as in Soul Blazer's intro; out and in again in colour */
    begin(l); for (int i = 0; i < 100; i++) colour(10, 10, 10);
    longest = run = 0;
    for (int i = 0; i < 90; i++) {          /* up, a short dip, the top, slowly down */
      static const int up[] = { 10, 45, 33, 42, 52, 62, 72, 80 };
      int v[3];
      for (int c = 0; c < 3; c++) { const int t = i - 3 * c; v[c] = t < 0 ? 10 : t < 8 ? up[t] : t < 60 ? 80 - 70 * (t - 8) / 52 : 10; }
      colour(v[0], v[1], v[2]);
    }
    want("one flash, its colours a little apart", l, longest, l == 12 ? 10 : 20);
    {                                       /* the real one: measured in Soul Blazer's intro, after a fade to black */
      static const uint8_t R[] = { 26, 19, 34, 51, 72, 90, 103, 108, 111, 108, 101, 93, 87, 82, 76, 75, 74, 74, 72, 72, 66, 66, 63, 61, 59, 57, 55, 51, 50, 48, 45, 43, 41, 41, 40, 38, 38, 37, 36, 35, 34, 33, 31, 30, 29, 28, 27 };
      begin(l); for (int i = 0; i < 100; i++) colour(100, 60, 14);
      for (int i = 14; i >= 0; i--) colour(100 * i / 14, 60 * i / 14, i);
      for (int i = 0; i < 8; i++) colour(0, 0, 0);
      longest = run = 0;
      for (int i = 0; i < (int)sizeof R; i++) colour(R[i], R[i] * 6 / 10, R[i] / 7);
      want("Soul Blazer's flash after a fade to black", l, longest, l == 12 ? 10 : 20);
    }
    begin(l); for (int i = 0; i < 200; i++) colour(60, 40, 90);
    longest = run = 0;
    for (int i = 0; i < 16; i++) colour(60 - 60 * i / 15, i < 4 ? 40 : 40 - 40 * (i - 4) / 11, i < 6 ? 90 : 90 - 90 * (i - 6) / 9);
    for (int i = 0; i < 8; i++) colour(0, 0, 0);
    for (int i = 0; i < 60; i++) colour(i < 6 ? 10 * i : 60, i < 9 ? i * 40 / 9 : 40, i < 9 ? 10 * i : 90);
    want("out and in again, each colour in its own time", l, longest, l == 12 ? 4 : 20);
    for (int half = 1; half <= 10; half++) {
      int s[600], most = 0; char t[64];
      begin(l); still(30, 90);
      for (int i = 0; i < 600; i++) s[i] = show(i / half % 2 ? 30 : 200);
      for (int i = 60; i + 2 * half <= 600; i++) {          /* the swing within one flash, after the first second */
        int lo = 255, hi = 0;
        for (int k = i; k < i + 2 * half; k++) { if (s[k] < lo) lo = s[k]; if (s[k] > hi) hi = s[k]; }
        if (hi - lo > most) most = hi - lo;
      }
      snprintf(t, sizeof t, "flicker, %d pictures a half (%.1f a second)", half, 30.0 / half);
      want(t, l, most, 25);
    }
  }
  puts(bad ? "FAILED" : "all ok");
  return bad != 0;
}
