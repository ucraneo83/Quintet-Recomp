/* The RUN button without a game: which steps reach it.   gcc -O1 -Wall -Ishared -o /tmp/run_unit tests/run_unit.c && /tmp/run_unit */
#include <stdio.h>
#include <string.h>
#include "run_button.h"
enum { Y = 2, L = 0x40, R = 0x80, U = 0x10, A = 0x100 };
static int bad;
static void Is(const char *what, const uint32_t *in, int n, const char *want, bool running) {
  char got[200]; int k = 0;
  s_run.dir = 0; s_run.t = kRunNotYet;
  for (int i = 0; i < n; i++) { const uint32_t o = Run_Pad(in[i], Y, (RunTaps){ 2, 2 }, running, true); got[k++] = o & Y ? 'Y' : o & R ? o & U ? '/' : 'r' : o & L ? 'l' : o & U ? 'u' : o & A ? 'a' : '.'; }
  got[k] = 0; const int ok = !strcmp(got, want); bad += !ok; printf("%s %-46s %s%s%s\n", ok ? "ok   " : "WRONG", what, got, ok ? "" : " wanted ", ok ? "" : want);
}
#define T(what, want, run, ...) do { const uint32_t in[] = { __VA_ARGS__ }; Is(what, in, (int)(sizeof in / sizeof *in), want, run); } while (0)
int main(void) {
  T("no RUN: the pad as it is, own double tap too", "rr..rrr", true, R, R, 0, 0, R, R, R);
  T("RUN held, then a direction: on off on", "..rr..rrr", true, Y, Y, Y|R, Y|R, Y|R, Y|R, Y|R, Y|R, Y|R);
  T("walking, then RUN: let go first", "rr..rr..rr", true, R, R, Y|R, Y|R, Y|R, Y|R, Y|R, Y|R, Y|R, Y|R);
  T("turning: a new double tap", "rr..rll..ll", true, Y|R, Y|R, Y|R, Y|R, Y|R, Y|L, Y|L, Y|L, Y|L, Y|L, Y|L);
  T("a diagonal on the way does not stop him", "rr..r//r", true, Y|R, Y|R, Y|R, Y|R, Y|R, Y|R|U, Y|R|U, Y|R);
  T("RUN let go: he walks on", "rr..rrr", true, Y|R, Y|R, Y|R, Y|R, Y|R, R, R);
  T("RUN alone does nothing, attack goes through", "..a", true, Y, Y, Y|A);
  return bad != 0;
}
