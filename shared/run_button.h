/* RUN: a button that runs for games whose hero runs after a double tap. Part of Quintet Recomp, PolyForm Noncommercial 1.0.0.
 *
 * Held with a direction it enters the double tap itself: on, off, on. The game does the rest as ever (speed, dash attack, what stops him); nothing is written into it, so save states
 * and the player's own double tap stay as they were. The button itself reaches the game only
 * without a direction (in Illusion of Gaia's item menu it goes back, as B does).
 *
 * word: the pad as the game gets it, bits B Y Select Start Up Down Left Right A X L R. Once for every step of the game, before run-ahead. */
#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { kRunDirs = 0xF0, kRunNotYet = -9999 };
typedef struct RunTaps { uint8_t on, off; } RunTaps;          /* steps the game's double tap needs */
static struct { uint32_t dir; int t, again; } s_run = { 0, kRunNotYet, 0 };

/* button: the bit that is RUN. running: does the game say that he runs? can: may he (no text, no scene)? */
static uint32_t Run_Pad(uint32_t word, uint32_t button, RunTaps k, bool running, bool can) {
  const uint32_t d = word & kRunDirs;
  const bool held = (word & button) != 0;
  if (!held || !d || !can) { s_run.dir = held && !can ? 0 : d; s_run.t = kRunNotYet; s_run.again = 0; return word; }
  word &= ~button;
  if (!(d & s_run.dir)) s_run.t = s_run.again = 0;                /* a new direction: its first tap */
  else if (s_run.t == kRunNotYet) s_run.t = -k.off;               /* he walks already: let go first */
  /* He does not run: while he brakes in a turn the taps are lost, or something stopped him. Once more soon, after that only now and then: where
   * the game lets nobody run he must not stumble. */
  else if (s_run.t > k.on + k.off + (s_run.again ? 40 : 7) && !running) { s_run.t = -k.off; s_run.again = 1; }
  else if (running && s_run.t > k.on + k.off) { s_run.again = 0; s_run.t = k.on + k.off; }          /* counted from the step he stops running */
  s_run.dir = d;
  const int t = s_run.t;
  if (s_run.t < 30000) s_run.t++;
  return t < 0 || (t >= k.on && t < k.on + k.off) ? word & ~(uint32_t)kRunDirs : word;
}
