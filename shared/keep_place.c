/* keep_place.c - see keep_place.h. */
#include "keep_place.h"
#include "safe_file.h"
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include "common_rtl.h"
#include "host_api.h"
#include "snes_osd.h"
#include "desktop/sdl_compat.h"

/* Two files in turn and a line that names the good one: a full disk or a dead battery in the middle of writing leaves the older place. */
#define PLACE "saves/continue_%c.sav"
#define NOTE  "saves/continue.txt"
enum { kEvery = 60000, kSettled = 10000 };   /* milliseconds: how often; and how long he must have played before the first time */

static struct { uint32_t crc; const char *version; int off, take, started, held; char good; uint32_t played, last, at; } P;

static void Name(char *o, size_t cap, char which) { snprintf(o, cap, PLACE, which); }
static long SizeOf(const char *path) { struct stat st; return stat(path, &st) == 0 ? (long)st.st_size : -1; }

/* The good file, or 0. */
static char Good(void) {
  char line[200] = "", version[100], path[64], which;
  unsigned crc;
  long size;
  FILE *f = P.version ? fopen(NOTE, "r") : NULL;
  if (!f) return 0;
  if (!fgets(line, sizeof line, f)) line[0] = 0;
  fclose(f);
  if (sscanf(line, "place 1 %c %x %ld %99s", &which, &crc, &size, version) != 4 || (which != 'a' && which != 'b')) return 0;
  Name(path, sizeof path, which);
  return crc == P.crc && !strcmp(version, P.version) && size > 0 && SizeOf(path) == size ? which : 0;
}
void KeepPlace_Game(uint32_t rom_crc, const char *version) { P.crc = rom_crc; P.version = version; P.good = Good(); }
int  KeepPlace_There(void) { return P.good != 0; }
void KeepPlace_Take(int yes) { P.take = yes && P.good; }

static void Drop(void) {
  remove(NOTE); remove("saves/continue_a.sav"); remove("saves/continue_b.sav");
  P.good = 0; P.take = 0;
}
void KeepPlace_Switch(int on) { P.off = !on; if (P.off && P.version) Drop(); }

static void Keep(void) {
  char path[64], tmp[80];
  const char which = P.good == 'a' ? 'b' : 'a';
  Name(path, sizeof path, which);
  if (!RtlSaveSnapshot(path)) return;
  const long size = SizeOf(path);
  FILE *f = size > 0 ? SafeOpen(tmp, sizeof tmp, NOTE, "w") : NULL;
  if (!f) return;
  fprintf(f, "place 1 %c %x %ld %s\n", which, (unsigned)P.crc, size, P.version);
  if (SafeClose(f, tmp, NOTE)) P.good = which;
}

void KeepPlace_Frame(int playing) {
  if (!P.version) return;
  if (P.take && ++P.started == 3) {          /* the third picture: the machine runs */
    char path[64];
    P.take = 0;
    Name(path, sizeof path, P.good);
    if (RtlLoadSnapshot(path)) snesrecomp_after_state_load();
    else { Drop(); snes_osd_push("The last game cannot be continued", 4000); }
  }
  if (P.off || P.take) return;
  const uint32_t now = SDL_GetTicks(), step = P.at ? now - P.at : 0;
  P.at = now | 1;
  const int held = SDL_GetKeyboardFocus() != NULL, lost = P.held && !held;
  P.held = held;
  if (!playing) return;
  P.played += step < 1000 ? step : 0;          /* (a pause in the menu is not play) */
  static uint32_t every; if (!every) { const char *e = getenv("KEEP_EVERY"); every = e && atoi(e) > 0 ? (uint32_t)atoi(e) : kEvery; }          /* (tests do not wait a minute) */
  if (P.played >= kSettled && (!P.last || P.played - P.last >= every || (lost && P.played - P.last > 2000))) { Keep(); P.last = P.played; }
}
void KeepPlace_Leave(int playing) { if (P.version && !P.off && playing && P.played >= kSettled) Keep(); }
