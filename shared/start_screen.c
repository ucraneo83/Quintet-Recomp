/* start_screen.c - see start_screen.h. Drawn in the menu's dots and letters, 224 lines high (or 256 dots wide on an upright phone). */
#include <SDL.h>
#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <dirent.h>
#include <strings.h>
#endif
#include "rom_zip.h"
#include "save_files.h"
#include "sharp_scale.h"
#include "snes_overlay_draw.h"
#include "start_screen.h"
#include "keep_place.h"
#include "ui_buttons.h"
#include "update.h"

#ifdef __ANDROID__
void StartScreen_AndroidPick(void);                    /* quintet_android.c */
int StartScreen_AndroidPicked(const char **path, const char **name);
void StartScreen_AndroidGive(const char *file, const char *name);          /* the player says where it goes; the answer comes as above: name is "+" and the name it got, "-" (called off) or what went wrong */
#endif
enum { kMaxW = 600, kMaxH = 640, kNames = 2000, kPath = 1024 };
typedef struct { char name[256]; int dir; } Entry;          /* dir: 0 a file, 1 a folder, kUp and kDrives the two lines above them */
enum { kUp = 2, kDrives = 3, kPlaces = 24 };
enum { P_START, P_FILES, P_SAVES, P_CHOOSE, P_GAME, P_USE, P_SLOT, P_ASK, P_DONE, P_UPDATE };          /* the lines, a list of files; saves: what to do, which ones, the questions of an import, how it went */
static uint32_t C[kMaxW * kMaxH];
static struct {
  const StartGame *g;
  int w, h, page, sel, state;        /* page: P_...; state: 0 no ROM, 1 the right one, 2 another file */
  char rom[kPath], wrong[256], dir[kPath];
  Entry *e; int n, at, top;
  int row_y[40], row_h, rows;        /* what a finger or the mouse can hit */
  int by; uint32_t by_t, dir_t, hold_t, step_t; int way, hold;
  int touch, cx;                     /* made for fingers; the middle and width of the column being drawn */
  const char *note; int bad;         /* what just happened; bad: it went wrong */
  int quit, play, goon;              /* goon: there is a place to go on from (keep_place.h), the line CONTINUE */
  int can, again;                    /* there is something to update from; the new program is to be started */
  int saves;                         /* the list of files is for saves, not for the ROM; 2: the phone is storing an export */
  int line;                          /* the line on the pages of the saves */
  SaveFile have[kSaveMax]; unsigned char want[kSaveMax]; int haves;
  SaveBag bag; int item, taken, same, skipped, failed, all;
  unsigned char put[kSaveMax]; char put_name[kSaveMax][80]; int replaced;          /* the places this import has filled, and from which file; old ones that had to go */
  char zip[kPath], told[5][160];     /* the last page says this */
} S;

/* ── Drawing ── */
static uint32_t Col(uint32_t rgb) { return 0xFF000000u | rgb; }
static const char *Tr(const char *s) { const char *t = S.g->translate ? S.g->translate(s) : NULL; return t ? t : s; }
static int Len(const char *s) { int n = 0; for (; *s; s++) n += ((unsigned char)*s & 0xC0) != 0x80; return n; }
static void Fill(int x, int y, int w, int h, uint32_t c) { snes_ovl_fill_rect(C, S.w, S.h, x, y, w, h, c); }
static void Box(int x, int y, int w, int h, uint32_t c) { snes_ovl_stroke_rect(C, S.w, S.h, x, y, w, h, c); }
/* File names have characters the menu's letters lack: brackets become round, \\ becomes /, the underscore is a line drawn here,
 * accented letters lose the accent, and any other foreign character is one question mark. */
static void Text(int x, int y, const char *name, uint32_t c, int k) {
  static const char *const from = "[]{}\\|~`^_", *const to = "()()/!-'' ";
  char s[256];
  int at = 0, n = 0;
  static const char plain[] = "AAAAAAACEEEEIIIIDNOOOOO*OUUUUY?SAAAAAAACEEEEIIIIDNOOOOO/OUUUUY?Y";          /* U+00C0 to U+00FF */
  for (const char *p = name; *p && n < (int)sizeof s - 1; p++) {
    const unsigned char b = (unsigned char)*p;
    const char *f = strchr(from, *p);
    if ((b & 0xC0) == 0x80) continue;          /* the rest of a character already drawn */
    s[n++] = b == 0xC3 && ((unsigned char)p[1] & 0xC0) == 0x80 ? plain[(unsigned char)p[1] & 63] : b >= 0x80 ? '?' : f ? to[f - from] : *p;
    if (*p == '_') Fill(x + at * 8 * k, y + 7 * k, 7 * k, k, c);
    at++;
  }
  s[n] = 0;
  snes_ovl_draw_text(C, S.w, S.h, x + k, y + k, s, Col(S.g->palette->shadow), k);
  snes_ovl_draw_text(C, S.w, S.h, x, y, s, c, k);
}
static void Mid(int y, const char *s, uint32_t c, int k) { Text(S.cx - Len(s) * 4 * k, y, s, c, k); }
static uint32_t Mix(uint32_t a, uint32_t b, int t) {
  uint32_t r = 0xFF000000u;
  for (int i = 0; i < 24; i += 8) r |= (uint32_t)((int)(a >> i & 255) + ((int)(b >> i & 255) - (int)(a >> i & 255)) * t / 100) << i;
  return r;
}
/* The cartridge in dots, 84 x 66: wings with grooves, body, label, recess. there = 0: only its outline. */
static void Cartridge(int x, int y, int there) {
  const uint32_t line = there ? 0xFF56565E : Col(S.g->palette->mid), wing = there ? 0xFF94949C : 0, body = there ? 0xFFADADB4 : 0, light = 0xFFCFCFD6;
  const uint32_t label = Col(S.g->label), stripe = Col(S.g->stripe);
  if (!there) {
    for (int i = 0; i < 84; i += 4) { Fill(x + i, y + (i > 13 && i < 70 ? 0 : 3), 2, 1, line); Fill(x + i, y + 65, 2, 1, line); }
    for (int i = 4; i < 65; i += 4) { Fill(x, y + i, 1, 2, line); Fill(x + 83, y + i, 1, 2, line); }
    Text(x + 38, y + 29, "?", line, 1);
    return;
  }
  for (int s = 0; s < 2; s++) {
    const int wx = s ? x + 68 : x;
    Fill(wx, y + 4, 16, 61, line); Fill(wx + 1, y + 3, 14, 63, line); Fill(wx + 1, y + 4, 14, 61, wing);
    for (int i = 0; i < 5; i++) { Fill(wx + (s ? 3 : 2), y + 11 + i * 9, 11, 1, line); Fill(wx + (s ? 3 : 2), y + 12 + i * 9, 11, 1, light); }
    Fill(wx + 7, y + 58, 3, 3, line);
  }
  Fill(x + 14, y, 56, 66, line); Fill(x + 15, y + 1, 54, 64, body); Fill(x + 16, y + 1, 52, 1, light); Fill(x + 15, y + 2, 1, 62, light);
  Fill(x + 18, y + 5, 48, 32, line); Fill(x + 19, y + 6, 46, 30, label); Fill(x + 19, y + 6, 46, 2, Mix(label, 0xFFFFFFFF, 25)); Fill(x + 21, y + 27, 42, 5, stripe);
  Fill(x + 25, y + 43, 34, 18, line); Fill(x + 26, y + 46, 32, 15, wing); Fill(x + 26, y + 59, 32, 2, light);
}
static void Row(int i, int y, const char *s, int on, int box) {
  const QmPalette *p = S.g->palette;
  char b[80];
  const int sel = S.sel == i;
  snprintf(b, sizeof b, "%s", Tr(s));
  const int n = Len(b) * 8 + (box >= 0 ? 14 : 0), x = S.cx - n / 2;
  const int bar = SDL_max(232, SDL_min(n + 14, S.w - 6));
  if (sel) Fill(S.cx - bar / 2, y - (S.row_h - 8) / 2, bar, S.row_h, Col(p->row));
  if (box >= 0) { Box(x, y - 1, 10, 10, Col(sel ? p->sel : p->text)); if (box) Fill(x + 2, y + 1, 6, 6, Col(p->value)); }
  Text(x + (box >= 0 ? 14 : 0), y, b, Col(!on ? p->mid : sel ? p->sel : p->text), 1);
  S.row_y[i] = y; S.rows = i + 1;
}
#ifdef _WIN32
static const char kSlash = '\\';
#else
static const char kSlash = '/';
#endif
static const char *Base(const char *p) { const char *b = p; for (; *p; p++) if (*p == '/' || *p == '\\') b = p + 1; return b; }
/* a name shortened to fit, its beginning or its end kept */
static const char *Fit(const char *s, int chars, int end) {
  static char b[2][128]; static int k; char *o = b[k ^= 1];
  const int n = (int)strlen(s);
  if (n <= chars) snprintf(o, 128, "%s", s);
  else if (end) snprintf(o, 128, "...%s", s + n - chars + 3);
  else snprintf(o, 128, "%.*s...", chars - 3, s);
  return o;
}
static int Side(void) { return S.touch && S.w > S.h && S.w >= 472; }          /* for fingers, sideways: the lines beside the cartridge */
enum { L_GOON, L_PLAY, L_ROM, L_SAVES, L_UPDATE, L_EXIT, L_SKIP, L_N };          /* what A and B do is set in the game: CONTROLS, MENU ACCEPTS */
static int Gone(int l) { return (l == L_GOON && !S.goon) || (l == L_UPDATE && !S.can); }
static void DrawStart(void) {
  const int n = L_N - !S.goon - !S.can;
  const QmPalette *p = S.g->palette;
  /* For fingers the lines are about 48 dp high: upright under each other if there is room, sideways beside the cartridge. */
  const int side = Side(), tall = !side && S.h > 260, down = side ? (S.h - 224) / 2 : 0;
  const int step = side ? (S.goon ? 27 : 29) : tall ? SDL_clamp((S.h - 175) / n, 11, 30) : S.goon ? 10 : 11, top = side ? 14 + down : tall ? (S.h - 172 - (step - 11) * n - 11 * S.goon) / 3 : S.goon ? -3 : 0;          /* 224 lines are just enough for one line more */
  const int end = side ? top + 140 : top + 125 + step * n, chars = side ? 29 : S.w / 8 - 2;
  S.cx = side ? S.w / 4 : S.w / 2;
  char b[200];
  if (S.g->version) { char v[40]; snprintf(v, sizeof v, "%s%s", SDL_isdigit((unsigned char)S.g->version[0]) ? "v" : "", S.g->version); Text(S.w - Len(v) * 8 - 6, S.h > 260 ? 6 : 1, v, Col(p->mid), 1); }
  Mid(top + 12, S.g->title, Col(p->title), Len(S.g->title) * 16 <= (side ? 236 : S.w - 16) ? 2 : 1);
  Cartridge(S.cx - 42, top + 31, S.state == 1);
  if (S.state == 1) { Mid(top + 101, Fit(S.g->rom_name, chars, 0), Col(p->text), 1); Mid(top + 111, Tr(S.note ? S.note : "ROM FOUND"), Col(S.note && S.bad ? p->alarm : p->on), 1); }
  else {
    snprintf(b, sizeof b, "%s %s", Tr("NEEDED:"), S.g->rom_name); if (Len(b) > chars) snprintf(b, sizeof b, "%s", S.g->rom_name); Mid(top + 101, Fit(b, chars, 0), Col(p->text), 1);
    if (S.state == 2) { snprintf(b, sizeof b, "%s %s", Tr("ANOTHER FILE:"), S.wrong); Mid(top + 111, Fit(b, chars, 0), Col(p->alarm), 1); }
    else Mid(top + 111, Tr(S.note ? S.note : "YOUR OWN ROM, ALSO IN A ZIP"), Col(!S.note ? p->dim : S.bad ? p->alarm : p->on), 1);
  }
  S.row_h = step > 12 ? step - 2 : step;
  int y = side ? 16 + down + (step - 8) / 2 : top + 125 + (step - 8) / 2;
  const int left = S.cx;
  if (side) S.cx = S.w - 124;
  static const char *const name[L_N] = { "CONTINUE", "PLAY", "CHOOSE ROM", "EXPORT / IMPORT SAVES", "CHECK FOR UPDATE", "EXIT GAME", "SKIP THIS SCREEN NEXT TIME" };
  for (int i = 0; i < L_N; i++) {
    S.row_y[i] = -99;
    if (Gone(i)) continue;
    Row(i, y, name[i], i > L_PLAY || S.state == 1, i == L_SKIP ? UiButtons_SkipStart() : -1);
    y += step;
  }
  S.cx = left;
#ifdef __ANDROID__
  Mid(end + 10, Tr("IN THE GAME: THE MENU BUTTON"), Col(p->dim), 1);
#else
  Mid(end + 3, Tr(Qm_TouchScreen() ? "IN THE GAME: THE MENU BUTTON" : "MENU IN THE GAME: ESC"), Col(p->dim), 1);
  Mid(end + 12, Tr("OR HOLD SELECT + START"), Col(p->dim), 1);
#endif
  Mid(end + 22, Tr(UiButtons_LowerAccepts() ? "A/CROSS OK  B/CIRCLE BACK" : "B/CIRCLE OK  A/CROSS BACK"), Col(p->dim), 1);
}
static int Pitch(void) { return S.touch || S.h > 260 ? 28 : 12; }
static int Lines(void) { return (S.h - 72) / Pitch(); }
static void DrawFiles(void) {
  S.cx = S.w / 2;
  const QmPalette *p = S.g->palette;
  const int lines = Lines(), chars = S.w / 8 - 4, pitch = Pitch();
  Mid(8, Tr(S.saves ? "IMPORT SAVES" : "CHOOSE ROM"), Col(p->title), 1);
  Mid(20, Fit(S.dir[0] ? S.dir : Tr("DRIVES AND PLACES"), S.w / 8 - 2, 1), Col(p->dim), 1);
  if (S.at < S.top) S.top = S.at;
  if (S.at >= S.top + lines) S.top = S.at - lines + 1;
  S.rows = 0; S.row_h = pitch;
  for (int i = S.top; i < S.n && i < S.top + lines; i++) {
    const int y = 34 + (pitch - 8) / 2 + (i - S.top) * pitch, sel = i == S.at;
    if (sel) Fill(8, y - (pitch - 8) / 2, S.w - 16, pitch, Col(p->row));
    Text(16, y, Fit(S.e[i].name, chars - 2, 0), Col(sel ? p->sel : S.e[i].dir >= kUp ? p->value : p->text), 1);
    if (S.e[i].dir) Text(S.w - 24, y, ">", Col(sel ? p->sel : S.e[i].dir >= kUp ? p->value : p->mid), 1);
    if (S.e[i].dir >= kUp && (i + 1 == S.n || S.e[i + 1].dir < kUp)) Fill(8, y - (pitch - 8) / 2 + pitch - 1, S.w - 16, 1, Col(p->mid));          /* the two ways elsewhere, then what is here */
    S.row_y[S.rows++] = y;
    if (S.rows == 40) break;
  }
  if (!S.n || S.e[S.n - 1].dir >= kUp) Mid(S.rows ? S.row_y[S.rows - 1] + pitch + 12 : 60, Tr("NOTHING HERE"), Col(p->dim), 1);
  for (int k = 0; k < 4; k++) {
    if (S.top > 0) Fill(S.w / 2 - k, 30 + k, 2 * k + 1, 1, Col(p->title));
    if (S.top + lines < S.n) Fill(S.w / 2 - k, S.h - 31 - k, 2 * k + 1, 1, Col(p->title));
  }
  Mid(S.h - 24, Tr(!S.saves ? "FOLDERS, ROMS AND ZIPS" : SaveFiles_HasBattery(S.g->rom_crc) ? "ZIP, .SRM, .SAV OR .STATE" : "ZIP, .SAV OR .STATE"), Col(p->title), 1);
  Mid(S.h - 13, Tr(UiButtons_LowerAccepts() ? "A/CROSS OK  B/CIRCLE BACK" : "B/CIRCLE OK  A/CROSS BACK"), Col(p->dim), 1);
}

/* ── Saves: a title, up to three lines of text, then the lines to choose from ── */
static const char *SlotName(int slot) { static char b[2][40]; static int k; char *o = b[k ^= 1]; if (slot < 0) snprintf(o, 40, "%s", Tr("IN THE GAME")); else snprintf(o, 40, "%s %d", Tr("STATE"), slot + 1); return o; }
static const char *When(time_t t) { static char b[2][32]; static int k; char *o = b[k ^= 1]; const struct tm *m = localtime(&t); if (!m || !strftime(o, 32, "%Y-%m-%d %H:%M", m)) o[0] = 0; return o; }
static int Wanted(void) { int n = 0; for (int i = 0; i < S.haves; i++) n += S.want[i]; return n; }
enum { A_REPLACE, A_ALL, A_FREE, A_KEEP, A_STOP };
static int s_ask[5], s_asks;          /* the answers there are; only a state can go to a free slot */
static int SaveLines(void) {
  switch (S.page) {
  case P_SAVES: return 4;
  case P_CHOOSE: return S.haves + 2;
  case P_ASK: return s_asks;
  case P_SLOT: return kSaveSlots + 1;
  case P_GAME: case P_USE: return 2;
  default: return 1;
  }
}
static const char *SaveLine(int i, int *box, int *on) {
  static const char *const answer[] = { "REPLACE IT", "REPLACE ALL", "PUT IT IN A FREE SLOT", "KEEP MINE", "STOP HERE" };
  static char b[80];
  time_t t;
  *box = -1; *on = 1;
  switch (S.page) {
  case P_SAVES: if (i < 2) *on = S.haves > 0; return i == 0 ? "EXPORT EVERYTHING" : i == 1 ? "EXPORT SOME" : i == 2 ? "IMPORT" : "BACK";
  case P_CHOOSE:
    if (i < S.haves) { *box = S.want[i]; snprintf(b, sizeof b, "%-11s %s", SlotName(S.have[i].slot), When(S.have[i].when)); return b; }
    if (i > S.haves) return "BACK";
    *on = Wanted() > 0; return "EXPORT THE TICKED ONES";
  case P_GAME: return i ? "DO NOT TAKE THEM" : "THEY ARE FROM THIS GAME";
  case P_USE: return i ? "DO NOT TAKE IT" : "USE IT";
  case P_SLOT:
    if (i == kSaveSlots) return "DO NOT TAKE IT";
    snprintf(b, sizeof b, "%-9s %-16s", SlotName(i), SaveFiles_There(i, &t) ? When(t) : Tr("FREE")); return b;
  case P_ASK: return s_ask[i] == A_KEEP && S.put[S.bag.f[S.item].slot + 1] ? "KEEP THE FIRST" : answer[s_ask[i]];
  default: return "OK";
  }
}
/* A title, up to five lines of text, then the lines to choose from. Those that would stand under the last one are reached by
 * moving on; the chosen one is always there. */
static void DrawSaves(void) {
  const QmPalette *p = S.g->palette;
  const int n = SaveLines(), pitch = S.touch ? (S.w > S.h ? 25 : 30) : 14, chars = S.w / 8 - 2;
  static const char *const title[] = { "", "", "EXPORT / IMPORT SAVES", "EXPORT SOME", "WHICH GAME IS IT FROM?", "IS THIS THE RIGHT ONE?", "WHICH SLOT?", "ONE IS THERE ALREADY", "DONE" };
  char l[5][160] = { "" };
  uint32_t c[5];
  int texts = 0;
  const SaveFile *f = S.item < S.bag.n ? &S.bag.f[S.item] : NULL;
  for (int i = 0; i < 5; i++) c[i] = Col(p->text);
  S.cx = S.w / 2;
  const int bad = S.page == P_DONE && S.bad, twice = S.page == P_ASK && f && S.put[f->slot + 1];
  Mid(8, Tr(bad ? "THAT DID NOT WORK" : twice ? "TWO FOR ONE PLACE" : title[S.page]), Col(bad ? p->alarm : p->title), 1);
  switch (S.page) {
  case P_SAVES: snprintf(l[0], 160, "%s", Tr(S.haves ? "FOR YOUR PHONE, DECK OR PC" : "THERE ARE NO SAVES HERE YET")); snprintf(l[1], 160, "%s", Tr("ONE ZIP WITH ALL YOU CHOOSE")); c[0] = c[1] = Col(p->dim); texts = 2; break;
  case P_CHOOSE: snprintf(l[0], 160, "%s", Tr("TICK WHAT GOES INTO THE ZIP")); c[0] = Col(p->dim); texts = 2; break;
  case P_GAME: {
    int k = 0;
    for (int i = S.bag.n - 1; i >= 0; i--) if (S.bag.f[i].ask & kAsk_Game) { k++; snprintf(l[0], 160, "%s", S.bag.f[i].name); }
    if (k > 1) snprintf(l[1], 160, "%s %d %s", Tr("AND"), k - 1, Tr("MORE"));
    snprintf(l[2], 160, "%s", Tr("A SAVE STATE DOES NOT TELL")); snprintf(l[3], 160, "%s", Tr("ITS GAME, NOR DOES THE NAME")); c[0] = Col(p->value); texts = 4; break;
  }
  case P_USE: snprintf(l[0], 160, "%s", f->name); snprintf(l[1], 160, "%s", Tr("USE IT AS WHAT WAS SAVED")); snprintf(l[2], 160, "%s", Tr("IN THE GAME?")); c[0] = Col(p->value); texts = 3; break;
  case P_SLOT: snprintf(l[0], 160, "%s", f->name); snprintf(l[1], 160, "%s", Tr("THE NAME SAYS NO SLOT")); c[0] = Col(p->value); texts = 2; break;
  case P_ASK: {
    time_t mine = 0;
    SaveFiles_There(f->slot, &mine);
    snprintf(l[0], 160, "%s", SlotName(f->slot)); c[0] = Col(p->value);
    if (twice) { snprintf(l[1], 160, "%s %s", Tr("THE FIRST:"), S.put_name[f->slot + 1]); snprintf(l[2], 160, "%s %s", Tr("THIS ONE:"), f->name); texts = 3; break; }
    snprintf(l[1], 160, "%-10s %s", Tr("HERE:"), When(mine)); snprintf(l[2], 160, "%-10s %s", Tr("IMPORTED:"), When(f->when));
    snprintf(l[3], 160, "%s", f->name); c[3] = Col(p->dim); texts = 4; break;
  }
  default: for (int i = 0; i < 5; i++) { snprintf(l[i], 160, "%s", S.told[i]); if (l[i][0]) texts = i + 1; } if (texts < 3) texts = 3; break;
  }
  for (int i = 0; i < texts; i++) Mid(24 + i * 11, Fit(l[i], chars, S.page == P_DONE && i == 2 && !S.bag.refused), c[i], 1);
  const int top = 24 + texts * 11 + 6, room = SDL_max(1, (S.h - 24 - top) / pitch), from = SDL_clamp(S.line - room + 1, 0, SDL_max(0, n - room));
  S.row_h = pitch - (S.touch ? 2 : 1); S.rows = 0; S.top = from;
  for (int i = from; i < n && i < from + room; i++) {
    int box, on; const char *s = SaveLine(i, &box, &on);
    const int y = top + (i - from) * pitch + (pitch - 8) / 2, was = S.sel;
    S.sel = i == S.line ? i - from : -1; Row(i - from, y, s, on, box); S.sel = was;
  }
  for (int k = 0; k < 4; k++) {
    if (from + room < n) Fill(S.w / 2 - k, S.h - 19 - k, 2 * k + 1, 1, Col(p->title));
    if (from > 0) Fill(S.w / 2 - k, top - 5 + k, 2 * k + 1, 1, Col(p->title));
  }
  Mid(S.h - 13, Tr(UiButtons_LowerAccepts() ? "A/CROSS OK  B/CIRCLE BACK" : "B/CIRCLE OK  A/CROSS BACK"), Col(p->dim), 1);
}
static void SavesPage(void) { SaveFiles_Free(&S.bag); S.haves = SaveFiles_List(S.g->rom_crc, S.have); memset(S.want, 0, sizeof S.want); S.page = P_SAVES; S.line = S.haves ? 0 : 2; S.saves = 1; }
static void Done(int bad, const char *a, const char *b, const char *c) {
  S.bad = bad; S.page = P_DONE; S.line = 0; S.told[3][0] = S.told[4][0] = 0;
  snprintf(S.told[0], 160, "%s", a); snprintf(S.told[1], 160, "%s", b); snprintf(S.told[2], 160, "%s", c);
}
static void Export(int all) {
  char name[100], text[60];
  const char *why;
  SaveFiles_ZipName(S.g->rom_crc, name, sizeof name);
#ifdef __ANDROID__
  snprintf(S.zip, sizeof S.zip, "export.tmp");
#else
  char dir[kPath];
  SaveFiles_Folder(dir, sizeof dir - 120);
  snprintf(S.zip, sizeof S.zip, "%.900s%c%s", dir, kSlash, name);
  for (int k = 2; SaveFiles_Exists(S.zip) && k < 100; k++) {          /* two in one minute: the first stays */
    SaveFiles_ZipName(S.g->rom_crc, name, sizeof name); snprintf(name + strlen(name) - 4, sizeof name - strlen(name) + 4, "_%d.zip", k);
    snprintf(S.zip, sizeof S.zip, "%.900s%c%s", dir, kSlash, name);
  }
#endif
  why = SaveFiles_Export(S.g->rom_crc, S.g->version, S.have, all ? NULL : S.want, S.haves, S.zip);
  if (why) { Done(1, Tr(why), "", ""); return; }
#ifdef __ANDROID__
  (void)text; S.saves = 2; StartScreen_AndroidGive(S.zip, name);
#else
  snprintf(text, sizeof text, "%d %s", all ? S.haves : Wanted(), Tr("IN THE ZIP"));
  Done(0, text, name, !strcmp(dir, ".") ? Tr("BESIDE THE PROGRAM") : dir);
#endif
}
/* what was refused, on the lines from a: never without a word */
static void Refused(int a) {
  if (!S.bag.refused) return;
  if (S.bag.refused > 1) snprintf(S.told[a], 160, "%d %s", S.bag.refused, Tr("REFUSED, THE FIRST:")); else snprintf(S.told[a], 160, "%s", Tr("REFUSED:"));
  snprintf(S.told[a + 1], 160, "%s", S.bag.refused_name); snprintf(S.told[a + 2], 160, "%s", Tr(S.bag.why));
}
static void Store(SaveFile *f) {
  const int k = f->slot + 1, old = !S.put[k] && SaveFiles_There(f->slot, NULL);
  if (!SaveFiles_Put(f, !S.put[k])) { S.failed++; return; }
  S.taken += !S.put[k]; S.replaced += old; S.put[k] = 1; snprintf(S.put_name[k], sizeof S.put_name[k], "%s", f->name);
}
/* One after the other. A question where the content and the name do not say what belongs where, and where one is there already. */
static void Import(void) {
  if (S.item == 0 && !S.all) for (int i = 0; i < S.bag.n; i++) if (S.bag.f[i].ask & kAsk_Game) { S.page = P_GAME; S.line = 1; return; }
  for (; S.item < S.bag.n; S.item++) {
    SaveFile *f = &S.bag.f[S.item];
    if (f->ask & kAsk_Use) { S.page = P_USE; S.line = 0; return; }
    if (f->ask & kAsk_Slot) { S.page = P_SLOT; const int s = SaveFiles_FreeSlot(&S.bag); S.line = s < 0 ? kSaveSlots : s; return; }
    if (SaveFiles_There(f->slot, NULL)) {
      if (SaveFiles_Same(f)) { S.same++; continue; }
      if (S.all < 2 || S.put[f->slot + 1]) {          /* "all" does not choose between two for one place */
        int more = 0;
        for (int i = S.item + 1; i < S.bag.n; i++) more |= S.bag.f[i].slot != kSaveUnknown && SaveFiles_There(S.bag.f[i].slot, NULL) && !SaveFiles_Same(&S.bag.f[i]);
        s_asks = 0; s_ask[s_asks++] = A_REPLACE;
        if (more && S.all < 2) s_ask[s_asks++] = A_ALL;
        if (f->slot >= 0 && SaveFiles_FreeSlot(&S.bag) >= 0) s_ask[s_asks++] = A_FREE;
        s_ask[s_asks++] = A_KEEP;
        if (S.item + 1 < S.bag.n) s_ask[s_asks++] = A_STOP;
        S.page = P_ASK; S.line = s_asks - 1; for (int i = 0; i < s_asks; i++) if (s_ask[i] == A_KEEP) S.line = i;          /* the harmless answer first */
        return;
      }
    }
    Store(f);
  }
  char a[160], b[160] = "";
  snprintf(a, sizeof a, "%d %s", S.taken, Tr("IMPORTED"));
  if (S.same) snprintf(b, sizeof b, "%d %s%s", S.same, Tr("ALREADY HERE"), S.skipped ? "  " : "");
  if (S.skipped) snprintf(b + strlen(b), sizeof b - strlen(b), "%d %s", S.skipped, Tr("NOT TAKEN"));
  if (S.failed) Done(1, Tr("SOMETHING COULD NOT BE STORED"), a, b);
  else Done(0, a, b, S.replaced ? Tr("OLD ONES ARE KEPT AS .BEFORE") : "");
  if (S.bag.refused) { if (!b[0]) Refused(1); else Refused(2); }
}
static void ImportFrom(const char *path, const char *name) {
  SaveFiles_Free(&S.bag); memset(S.put, 0, sizeof S.put);
  S.item = S.taken = S.replaced = S.same = S.skipped = S.failed = S.all = 0; S.saves = 1;
  const char *why = SaveFiles_Open(S.g->rom_crc, path, name, &S.bag);
  if (why) { char more[60] = ""; if (S.bag.refused > 1) snprintf(more, sizeof more, "%s %d %s", Tr("AND"), S.bag.refused - 1, Tr("MORE")); Done(1, Tr(why), S.bag.refused ? S.bag.refused_name : name && name[0] ? name : Base(path), more); return; }
  Import();
}
static void Files(void);
static void SaveAccept(void) {
  if (S.page == P_DONE) SavesPage();
  else if (S.page == P_CHOOSE) {
    if (S.line < S.haves) S.want[S.line] ^= 1;
    else if (S.line > S.haves) SavesPage();
    else if (Wanted()) Export(0);
  } else if (S.page == P_SAVES) {
    if (S.line == 3) { S.page = P_START; S.saves = 0; }
    else if (S.line == 2) Files();
    else if (!S.haves) return;
    else if (S.line == 1) { S.page = P_CHOOSE; S.line = 0; }
    else Export(1);
  } else if (S.page == P_GAME) {
    S.all = 1;          /* asked once, for all of them */
    if (S.line) { int k = 0; for (int i = 0; i < S.bag.n; i++) if (S.bag.f[i].ask & kAsk_Game) { S.skipped++; free(S.bag.f[i].data); free(S.bag.f[i].pic); } else S.bag.f[k++] = S.bag.f[i]; S.bag.n = k; }
    Import();
  } else if (S.page == P_USE || S.page == P_SLOT) {
    SaveFile *f = &S.bag.f[S.item];
    if (S.line == (S.page == P_USE ? 1 : kSaveSlots)) { S.skipped++; S.item++; if (!S.all) S.all = 1; }
    else { if (S.page == P_SLOT) f->slot = S.line; f->ask = 0; }
    Import();
  } else {
    SaveFile *f = &S.bag.f[S.item];
    const int a = s_ask[S.line];
    if (a == A_STOP) { S.skipped += S.bag.n - S.item; S.item = S.bag.n; }
    else if (a == A_KEEP) { S.skipped++; S.item++; }
    else {
      if (a == A_FREE) f->slot = SaveFiles_FreeSlot(&S.bag);
      if (a == A_ALL) S.all = 2;
      Store(f);
      S.item++;
    }
    Import();
  }
}
static void SaveBack(void) {
  if (S.page == P_SAVES) { S.page = P_START; S.saves = 0; }
  else if (S.page == P_GAME || S.page == P_USE || S.page == P_SLOT) { S.line = SaveLines() - 1; SaveAccept(); }          /* back takes nothing */
  else if (S.page == P_ASK) { S.line = s_asks - 1; for (int i = 0; i < s_asks; i++) if (s_ask[i] == A_KEEP) S.line = i; SaveAccept(); }          /* back keeps what is here */
  else SavesPage();
}

/* ── The update (update.h) ── */
enum { D_ASK, D_TAKE, D_STOP, D_AGAIN, D_RESTART, D_BACK };
static int UpdateLines(const UpdateInfo *u, int does[2]) {
  switch (u->state) {
  case kUp_Asking: case kUp_Loading: does[0] = D_STOP; return 1;
  case kUp_There: does[0] = D_TAKE; does[1] = D_BACK; return 2;
  case kUp_NoAnswer: does[0] = D_ASK; does[1] = D_BACK; return 2;
  case kUp_Failed: does[0] = D_TAKE; does[1] = D_BACK; return 2;
  case kUp_Installing: return 0;
#ifndef __ANDROID__
  case kUp_Done: does[0] = D_RESTART; return 1;
#endif
  default: does[0] = D_BACK; return 1;
  }
}
static void DrawUpdate(void) {
  const QmPalette *p = S.g->palette;
  const int chars = S.w / 8 - 2, pitch = S.touch ? 30 : 14;
  UpdateInfo u;
  char b[120];
  int does[2], y = 34, bar = 0;
  Update_Look(&u);
  const int n = UpdateLines(&u, does);
  S.cx = S.w / 2;
  Mid(8, Tr("UPDATE"), Col(p->title), 1);
#define LINE(s, c) (Mid(y, Fit(s, chars, 0), Col(c), 1), y += 13)
  switch (u.state) {
  case kUp_Latest: snprintf(b, sizeof b, "v%s %s", S.g->version, Tr("IS THE LATEST")); LINE(b, p->on); break;
  case kUp_There:
    snprintf(b, sizeof b, "v%s %s", u.version, Tr("IS THERE")); LINE(b, p->on);
    snprintf(b, sizeof b, "%s v%s", Tr("YOU HAVE"), S.g->version); LINE(b, p->dim); y += 5;
    for (int i = 0; i < 4; i++) if (u.news[i][0]) LINE(u.news[i], p->text);
    LINE(Tr("SAVES, SETTINGS AND ROM STAY"), p->dim); break;
  case kUp_NoAnswer: LINE(Tr(u.why), p->alarm); LINE(Tr("THE GAME STARTS WITHOUT IT"), p->dim); break;
  case kUp_Loading: snprintf(b, sizeof b, "%s v%s", Tr("FETCHING"), u.version); LINE(b, p->text); bar = 1; break;
  case kUp_Installing: LINE(Tr("CHECKING AND REPLACING"), p->text); LINE(Tr("PLEASE WAIT"), p->dim); break;
  case kUp_Done: snprintf(b, sizeof b, "%s v%s", Tr("UPDATED TO"), u.version);
#ifdef __ANDROID__
    LINE(Tr("THE PHONE ASKS YOU NOW"), p->on);
#else
    LINE(b, p->on);
#endif
    break;
  case kUp_Failed: LINE(Tr(u.why), p->alarm); LINE(Tr("NOTHING WAS CHANGED"), p->text); break;
  default: LINE(Tr("ASKING GITHUB"), p->text); break;
  }
#undef LINE
  if (bar) {
    const int w = SDL_min(240, S.w - 24), x = S.cx - w / 2;
    Box(x, y + 2, w, 12, Col(p->mid));
    if (u.size > 0) Fill(x + 2, y + 4, (int)((int64_t)(w - 4) * SDL_min(u.got, u.size) / u.size), 8, Col(p->value));
    y += 20;
    snprintf(b, sizeof b, "%ld.%ld / %ld.%ld MB", u.got / 1000000, u.got / 100000 % 10, u.size / 1000000, u.size / 100000 % 10); Mid(y, b, Col(p->dim), 1); y += 13;
  }
  y += 10;
  S.row_h = pitch - 2; S.rows = 0; S.top = 0;
  S.line = n ? SDL_clamp(S.line, 0, n - 1) : 0;
  for (int i = 0; i < n; i++, y += pitch) {
    if (does[i] == D_TAKE && u.state == kUp_There) snprintf(b, sizeof b, "%s (%ld.%ld MB)", Tr("UPDATE NOW"), u.size / 1000000, u.size / 100000 % 10);
    else snprintf(b, sizeof b, "%s", does[i] == D_STOP ? "STOP" : does[i] == D_RESTART ? "RESTART" : does[i] == D_BACK ? (u.state == kUp_There ? "NOT NOW" : "BACK") : "TRY AGAIN");
    const int was = S.sel;
    S.sel = i == S.line ? i : -1; Row(i, y + (pitch - 8) / 2, b, 1, -1); S.sel = was;
  }
  Mid(S.h - 12, Tr(UiButtons_LowerAccepts() ? "A/CROSS OK  B/CIRCLE BACK" : "B/CIRCLE OK  A/CROSS BACK"), Col(p->dim), 1);
}
static void UpdateDo(int back) {
  UpdateInfo u;
  int does[2];
  Update_Look(&u);
  const int n = UpdateLines(&u, does);
  if (!n) return;          /* the files are changing places: that is over in a moment */
  switch (back ? (does[0] == D_STOP ? D_STOP : does[0] == D_RESTART ? D_RESTART : D_BACK) : does[SDL_clamp(S.line, 0, n - 1)]) {
  case D_ASK: Update_Ask(); break;
  case D_TAKE: Update_Take(); S.line = 0; break;
  case D_STOP: Update_Stop(); if (u.state == kUp_Asking) S.page = P_START; break;
  case D_RESTART: S.again = 1; break;
  default: S.page = P_START; break;
  }
}

/* ── Files ── */
static int IsRom(const char *n) {
  const size_t l = strlen(n);
  if (S.saves) return l > 4 && (!SDL_strcasecmp(n + l - 4, ".zip") || !SDL_strcasecmp(n + l - 4, ".srm") || !SDL_strcasecmp(n + l - 4, ".sav") || (l > 6 && !SDL_strcasecmp(n + l - 6, ".state")));
  return l > 4 && (rom_zip_is_rom_name((const uint8_t *)n, l) || !SDL_strcasecmp(n + l - 4, ".zip"));
}
static int Before(const void *a, const void *b) { const Entry *x = a, *y = b; return x->dir != y->dir ? y->dir - x->dir : SDL_strcasecmp(x->name, y->name); }
static void Add(const char *n, int dir) {
  if (S.n >= kNames || strlen(n) >= sizeof S.e[0].name) return;
  snprintf(S.e[S.n].name, sizeof S.e[0].name, "%s", n); S.e[S.n++].dir = dir;
}
/* Above the folders: to the other drives, and one folder up. The mark begins below them. */
static void Above(void) {
  const int top = kSlash == '/' ? strlen(S.dir) <= 1 : strlen(S.dir) <= 3;
  Add(Tr(kSlash == '/' ? "SD CARD / OTHER DRIVES" : "OTHER DRIVES"), kDrives);
  if (!top) Add(Tr("UP ONE FOLDER"), kUp);
}
static void Sorted(void) {
  qsort(S.e, (size_t)S.n, sizeof *S.e, Before);
  while (S.at < S.n && S.e[S.at].dir >= kUp) S.at++;
  if (S.at == S.n) S.at = 0;
}
#ifdef _WIN32
static void List(void) {
  S.n = S.at = S.top = 0;
  if (!S.dir[0]) { char d[4] = "A:\\"; const DWORD m = GetLogicalDrives(); for (int i = 0; i < 26; i++) if (m >> i & 1) { d[0] = (char)('A' + i); Add(d, 1); } return; }
  Above();
  wchar_t w[kPath]; char u[kPath + 4], n[780];
  WIN32_FIND_DATAW f;
  snprintf(u, sizeof u, "%s%s*", S.dir, S.dir[strlen(S.dir) - 1] == '\\' ? "" : "\\");
  if (!MultiByteToWideChar(CP_UTF8, 0, u, -1, w, kPath)) return;
  HANDLE h = FindFirstFileW(w, &f);
  if (h != INVALID_HANDLE_VALUE) do {
    if (f.dwFileAttributes & (FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM) || f.cFileName[0] == '.') continue;
    if (!WideCharToMultiByte(CP_UTF8, 0, f.cFileName, -1, n, sizeof n, NULL, NULL)) continue;      /* a name longer than any we keep */
    const int dir = (f.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != 0;
    if (dir || IsRom(n)) Add(n, dir);
  } while (FindNextFileW(h, &f));
  if (h != INVALID_HANDLE_VALUE) FindClose(h);
  Sorted();
}
static FILE *Open(const char *p) { wchar_t w[kPath]; return MultiByteToWideChar(CP_UTF8, 0, p, -1, w, kPath) ? _wfopen(w, L"rb") : NULL; }
#else
static char s_place[kPlaces][kPath];          /* where the lines of DRIVES AND PLACES lead */
static void Place(const char *name, const char *path) {
  DIR *d = S.n < kPlaces ? opendir(path) : NULL;
  if (!d) return;
  closedir(d);
  for (int i = 0; i < S.n; i++) if (!strcmp(s_place[i], path)) return;
  snprintf(s_place[S.n], kPath, "%s", path); Add(name, 1);
}
/* Memory cards, sticks and other disks, where a Linux puts them (the Steam Deck: /run/media). Only what a file could be kept on. */
static void Mounted(const char *list) {
  FILE *f = fopen(list, "r");
  char l[2 * kPath], dev[128], path[kPath], type[64], name[200];
  while (f && fgets(l, sizeof l, f)) {
    if (sscanf(l, "%127s %1023s %63s", dev, path, type) != 3 || !strcmp(type, "tmpfs") || !strcmp(type, "overlay")) continue;
    if (strncmp(path, "/run/media/", 11) && strncmp(path, "/media/", 7) && strncmp(path, "/mnt/", 5)) continue;
    char *to = path;
    for (const char *s = path; *s; to++) {          /* a space in the name is written \\040 */
      if (s[0] == '\\' && s[1] >= '0' && s[1] <= '3' && s[2] && s[3]) { *to = (char)((s[1] - '0') << 6 | (s[2] - '0') << 3 | (s[3] - '0')); s += 4; }
      else *to = *s++;
    }
    *to = 0;
    /* a memory card says so: its own name is often only mmcblk0p1 */
    if (!strncmp(dev, "/dev/mmcblk", 11)) snprintf(name, sizeof name, "%s (%.150s)", Tr("SD CARD"), Base(path)); else snprintf(name, sizeof name, "%.190s", Base(path));
    Place(name, path);
  }
  if (f) fclose(f);
}
static void List(void) {
  S.n = S.at = S.top = 0;
  if (!S.dir[0]) {
    const char *home = getenv("HOME");
    if (home && home[0]) Place(Tr("HOME FOLDER"), home);
    Mounted("/proc/mounts");
    Place(Tr("WHOLE COMPUTER"), "/");
    return;
  }
  Above();
  DIR *d = opendir(S.dir);
  struct dirent *e;
  if (d) {
    while ((e = readdir(d)) != NULL) {
      char p[kPath + 300]; struct stat st;
      if (e->d_name[0] == '.') continue;
      snprintf(p, sizeof p, "%s/%s", S.dir[1] ? S.dir : "", e->d_name);
      if (stat(p, &st) != 0) continue;
      if (S_ISDIR(st.st_mode) || (S_ISREG(st.st_mode) && IsRom(e->d_name))) Add(e->d_name, S_ISDIR(st.st_mode) != 0);
    }
    closedir(d);
  }
  Sorted();
}
static FILE *Open(const char *p) { return fopen(p, "rb"); }
#endif

/* Asked to end (Steam does it with SIGTERM) while the display takes no more pictures: gone after five seconds all the same. SDL only passes the
 * request on when the program next looks for events, and one that waits for the display never does. The game has the same from its host. */
#if defined(__linux__) && !defined(__ANDROID__)
#include <signal.h>
#include <unistd.h>
static void (*s_asked[2])(int);
/* Passes each request on only once: where the host's guard (ExitGuard_Signals) stands before AND behind this one, the two would call each other
 * for ever, setting the alarm anew each time (found by the Robotrek port). */
static void Asked(int sig) {
  static volatile sig_atomic_t armed; void (*next)(int) = s_asked[sig == SIGINT];
  s_asked[sig == SIGINT] = NULL;
  if (!armed) { armed = 1; alarm(5); }
  if (next) next(sig);
}
static void EndsWhenAsked(void) {
  for (int i = 0; i < 2; i++) {
    void (*was)(int) = signal(i ? SIGINT : SIGTERM, Asked);
    if (was == SIG_DFL || was == SIG_IGN || was == SIG_ERR) { if (was != SIG_ERR) signal(i ? SIGINT : SIGTERM, was); }          /* nobody waits for it: as it was */
    else if (was != Asked) s_asked[i] = was;
  }
}
#else
static void EndsWhenAsked(void) { }
#endif

int StartScreen_RomIsRight(const StartGame *g, const char *path) {
  FILE *f = path && path[0] ? Open(path) : NULL;
  if (!f) return 0;
  uint8_t *d = NULL;
  size_t n = 0;
  int right = 0;
  if (!fseek(f, 0, SEEK_END)) { const long l = ftell(f); if (l > 0 && l <= 256L << 20 && (d = malloc((size_t)l)) != NULL) { rewind(f); n = fread(d, 1, (size_t)l, f); } }
  fclose(f);
  if (d && n) {
    rom_zip_unwrap(&d, &n);
    right = rom_zip_crc(d, n) == g->rom_crc || (n > 512 && rom_zip_crc(d + 512, n - 512) == g->rom_crc);
  }
  free(d);
  return right;
}
int StartScreen_Skipped(const StartGame *g, const char *rom) {
  UiButtons_Load();
  if (!UiButtons_SkipStart() || !StartScreen_RomIsRight(g, rom)) return 0;
  KeepPlace_Game(g->rom_crc, g->version); KeepPlace_Take(1);          /* without the screen he goes on by himself; RESET GAME leads to the title */
  return 1;
}

static void Take(const char *path) {
  if (StartScreen_RomIsRight(S.g, path)) { snprintf(S.rom, sizeof S.rom, "%s", path); S.state = 1; S.sel = S.goon ? L_GOON : L_PLAY; }
  else { S.state = S.state == 1 ? 1 : 2; snprintf(S.wrong, sizeof S.wrong, "%s", Base(path)); S.sel = L_ROM; }
}
static void Files(void) {
#ifdef __ANDROID__
  StartScreen_AndroidPick();          /* the phone has its own list; the answer comes to Picked() */
  return;
#endif
  if (!S.dir[0]) {
    const char *home = getenv(kSlash == '/' ? "HOME" : "USERPROFILE");
    if (S.saves) { SaveFiles_Folder(S.dir, sizeof S.dir); if (S.dir[1]) { List(); S.page = P_FILES; return; } S.dir[0] = 0; }          /* where exports go */
    /* No ROM known yet: first the choice of places, the memory card among them; the home folder is one step further. (On a Deck with the ROMs on
     * its card the card was hard to find.) With a ROM known, its folder. */
    snprintf(S.dir, sizeof S.dir, "%s", S.rom[0] ? S.rom : S.saves && home ? home : "");
    if (!S.dir[0]) { List(); S.page = P_FILES; return; }
    if (S.rom[0]) { char *b = (char *)Base(S.dir); if (b > S.dir) b[-1] = 0; }
    if (kSlash == '\\' && strlen(S.dir) == 2) strcat(S.dir, "\\");
  }
  List(); S.page = P_FILES;
}
#ifdef __ANDROID__
/* The copy the app made is kept as the ROM, a zip as it is; anything else goes again. */
static void Picked(void) {
  const char *path, *name, *keep = getenv("START_ROM");
  if (!StartScreen_AndroidPicked(&path, &name)) return;
  if (S.saves == 2) {          /* the phone has stored the export, or not */
    remove(S.zip); S.saves = 1;
    if (!strcmp(name, "-")) S.page = P_SAVES; else if (name[0] == '+') Done(0, Tr("THE ZIP IS STORED"), name + 1, ""); else Done(1, Tr(name), "", "");
    return;
  }
  if (S.saves) {
    if (path[0]) { static char own[256]; snprintf(own, sizeof own, "%s", name); ImportFrom(path, own); remove(path); }
    else if (name[0]) Done(1, Tr(name), "", "");
    return;
  }
  S.note = NULL;
  if (!path[0]) { static char why[80]; snprintf(why, sizeof why, "%s", name); if (why[0]) { S.note = why; S.bad = 1; } return; }
  if (keep && StartScreen_RomIsRight(S.g, path) && rename(path, keep) == 0) Take(keep);
  else { S.state = S.state == 1 ? 1 : 2; snprintf(S.wrong, sizeof S.wrong, "%s", name); if (S.state == 1) { S.note = "ANOTHER FILE, THE ROM STAYS"; S.bad = 1; } }
  remove(path);
}
#endif
static void Up(void) {
  char was[256];
  const size_t n = strlen(S.dir);
  if (!S.dir[0]) { if (S.saves) SavesPage(); else S.page = P_START; return; }
  if (n <= (kSlash == '\\' ? 3 : 1)) { snprintf(was, sizeof was, "%s", S.dir); S.dir[0] = 0; }
  else {
    snprintf(was, sizeof was, "%s", Base(S.dir));
    char *b = (char *)Base(S.dir); b[b > S.dir + 1 && !(kSlash == '\\' && b == S.dir + 3) ? -1 : 0] = 0;
    if (!S.dir[0] && kSlash == '/') strcpy(S.dir, "/");
  }
  List();
  for (int i = 0; i < S.n; i++) if (!strcmp(S.e[i].name, was)) S.at = i;
}

/* ── What the player does ── */
static void Accept(void) {
  if (S.page == P_UPDATE) { UpdateDo(0); return; }
  if (S.page > P_FILES) { SaveAccept(); return; }
  if (S.page) {
    char p[kPath + 300];
    if (S.at >= S.n) return;
    if (S.e[S.at].dir == kDrives) { S.dir[0] = 0; List(); return; }
    if (S.e[S.at].dir == kUp) { Up(); return; }
#ifndef _WIN32
    if (!S.dir[0]) { snprintf(S.dir, sizeof S.dir, "%s", s_place[S.at]); List(); return; }
#endif
    const size_t n = strlen(S.dir);
    snprintf(p, sizeof p, "%s%s%s", S.dir, n && S.dir[n - 1] != kSlash ? (char[2]){ kSlash, 0 } : "", S.e[S.at].name);
    if (strlen(p) >= kPath) return;
    if (S.e[S.at].dir) { snprintf(S.dir, sizeof S.dir, "%s", p); List(); }
    else if (S.saves) { char own[256]; snprintf(own, sizeof own, "%s", S.e[S.at].name); ImportFrom(p, own); }
    else { S.page = 0; Take(p); }
    return;
  }
  switch (S.sel) {
  case L_GOON: case L_PLAY: if (S.state == 1) S.play = 1; else S.sel = L_ROM; break;
  case L_ROM: S.note = NULL; if (S.saves) S.dir[0] = 0; S.saves = 0; Files(); break;
  case L_SAVES: S.note = NULL; S.dir[0] = 0; SavesPage(); break;
  case L_EXIT: S.quit = 1; break;
  case L_SKIP: UiButtons_SetSkipStart(!UiButtons_SkipStart()); break;
  case L_UPDATE: S.note = NULL; S.line = 0; S.page = P_UPDATE; Update_Ask(); break;
  }
}
static void Back(void) { if (S.page == P_UPDATE) UpdateDo(1); else if (S.page > P_FILES) SaveBack(); else if (S.page) Up(); else S.sel = L_EXIT; }          /* never out of the program by a slip */
static void Move(int d) {
  if (S.page == P_UPDATE) { S.line = S.rows > 1 ? (S.line + (d > 0 ? 1 : S.rows - 1)) % S.rows : 0; return; }
  if (S.page > P_FILES) { const int n = SaveLines(); S.line = d > 1 || d < -1 ? SDL_clamp(S.line + d, 0, n - 1) : (S.line + d + n) % n; }
  else if (S.page) { if (S.n) S.at = d > 1 || d < -1 ? SDL_clamp(S.at + d, 0, S.n - 1) : (S.at + d + S.n) % S.n; }
  else do S.sel = (S.sel + (d > 0 ? 1 : L_N - 1)) % L_N; while (Gone(S.sel));
}
/* One push acts once, however often it arrives (as in the menu): after one source another is not listened to for a moment. */
static int Mine(int src) {
  const uint32_t t = SDL_GetTicks();
  if (S.by && S.by != src && t - S.by_t < 250) return 0;
  S.by = src; S.by_t = t;
  return 1;
}
static void Tap(int x, int y) {
  if (!S.page && Side() && x < S.w / 2) return;          /* beside the cartridge there are no lines */
  for (int i = 0; i < S.rows; i++) if (y >= S.row_y[i] - (S.row_h - 8) / 2 && y < S.row_y[i] - (S.row_h - 8) / 2 + S.row_h) {
    if (!Mine(3)) return;
    if (S.page == P_UPDATE) { S.line = i; Accept(); }
    else if (S.page > P_FILES) { if (S.top + i < SaveLines()) { S.line = S.top + i; Accept(); } }
    else if (S.page) { const int at = S.top + i; if (at < S.n) { S.at = at; Accept(); } } else { S.sel = i; Accept(); }
    return;
  }
  if (S.page && y > S.h - 30 && Mine(3)) Back();
}
static void Event(const SDL_Event *e, const SDL_Rect *at) {
  switch (e->type) {
  case SDL_QUIT: S.quit = 1; break;
  case SDL_KEYDOWN:
    if (e->key.repeat && e->key.keysym.sym != SDLK_UP && e->key.keysym.sym != SDLK_DOWN) break;
    if (!Mine(1)) break;
    switch (e->key.keysym.sym) {
    case SDLK_UP: Move(-1); break;
    case SDLK_DOWN: Move(1); break;
    case SDLK_PAGEUP: case SDLK_LEFT: if (S.page) Move(-Lines()); break;
    case SDLK_PAGEDOWN: case SDLK_RIGHT: if (S.page) Move(Lines()); break;
    case SDLK_RETURN: case SDLK_KP_ENTER: case SDLK_SPACE: Accept(); break;
    case SDLK_ESCAPE: case SDLK_BACKSPACE: case SDLK_AC_BACK: Back(); break;
    default: break;
    }
    break;
  case SDL_CONTROLLERDEVICEADDED: SDL_GameControllerOpen(e->cdevice.which); break;
  case SDL_CONTROLLERBUTTONUP: if (S.hold && (e->cbutton.button == SDL_CONTROLLER_BUTTON_DPAD_UP || e->cbutton.button == SDL_CONTROLLER_BUTTON_DPAD_DOWN)) S.hold = 0; break;
  case SDL_CONTROLLERBUTTONDOWN:
    if (!Mine(16 + e->cbutton.which)) break;
    switch (e->cbutton.button) {
    case SDL_CONTROLLER_BUTTON_DPAD_UP: Move(-1); S.hold = -1; S.hold_t = S.step_t = SDL_GetTicks(); break;
    case SDL_CONTROLLER_BUTTON_DPAD_DOWN: Move(1); S.hold = 1; S.hold_t = S.step_t = SDL_GetTicks(); break;
    case SDL_CONTROLLER_BUTTON_LEFTSHOULDER: case SDL_CONTROLLER_BUTTON_DPAD_LEFT: if (S.page) Move(-Lines()); break;
    case SDL_CONTROLLER_BUTTON_RIGHTSHOULDER: case SDL_CONTROLLER_BUTTON_DPAD_RIGHT: if (S.page) Move(Lines()); break;
    case SDL_CONTROLLER_BUTTON_START: if (!S.page && S.state == 1) { S.play = 1; if (S.goon && S.sel != L_PLAY) S.sel = L_GOON; } break;
    case SDL_CONTROLLER_BUTTON_A: if (UiButtons_LowerAccepts()) Accept(); else Back(); break;
    case SDL_CONTROLLER_BUTTON_B: if (UiButtons_LowerAccepts()) Back(); else Accept(); break;
    default: break;
    }
    break;
  case SDL_CONTROLLERAXISMOTION:
    if (e->caxis.axis != SDL_CONTROLLER_AXIS_LEFTY) break;
    if (S.way && (S.way < 0 ? -e->caxis.value : e->caxis.value) < 11000) S.way = S.hold = 0;
    if (!S.way && abs(e->caxis.value) > 18000 && SDL_GetTicks() - S.dir_t > 90 && Mine(2)) {
      S.way = e->caxis.value < 0 ? -1 : 1; S.dir_t = S.hold_t = S.step_t = SDL_GetTicks(); S.hold = S.way; Move(S.way);
    }
    break;
  case SDL_MOUSEBUTTONDOWN:
    if (e->button.button == SDL_BUTTON_LEFT && at->w > 0 && at->h > 0) Tap((e->button.x - at->x) * S.w / at->w, (e->button.y - at->y) * S.h / at->h);
    break;
  case SDL_MOUSEWHEEL: if (S.page && e->wheel.y) Move(e->wheel.y > 0 ? -3 : 3); break;
  case SDL_DROPFILE: {          /* a save dropped on the window is taken as one, anything else as the ROM */
    const char *f = e->drop.file; const size_t l = strlen(f);
    SaveBag b;
    const int zip = l > 4 && !SDL_strcasecmp(f + l - 4, ".zip"), save = l > 4 && (!SDL_strcasecmp(f + l - 4, ".srm") || !SDL_strcasecmp(f + l - 4, ".sav") || (l > 6 && !SDL_strcasecmp(f + l - 6, ".state")));
    const int in = zip && !StartScreen_RomIsRight(S.g, f) && !SaveFiles_Open(S.g->rom_crc, f, NULL, &b);
    if (in) SaveFiles_Free(&b);
    if (in || save) ImportFrom(f, NULL); else { S.page = P_START; S.saves = 0; Take(f); }
    SDL_free(e->drop.file); break;
  }
  default: break;
  }
}

/* For tests: START_SCRIPT="..Ds" presses one button every few pictures (U D, A accept, B back, . wait), s writes the screen to
 * $START_SHOTS/start_<n>.ppm, w the whole window to window_<n>.ppm; T0640,0360 taps there in the window. The screen closes when the script ends. */
static int s_shoot;
static void WindowShot(SDL_Renderer *r) {
  static int n;
  char f[600];
  const char *d = getenv("START_SHOTS");
  int w = 0, h = 0;
  if (!s_shoot) return;
  s_shoot = 0;
  SDL_GetRendererOutputSize(r, &w, &h);
  uint8_t *dots = w > 0 && h > 0 ? malloc((size_t)w * h * 3) : NULL;
  snprintf(f, sizeof f, "%s/window_%02d.ppm", d ? d : ".", n++);
  FILE *o = dots && SDL_RenderReadPixels(r, NULL, SDL_PIXELFORMAT_RGB24, dots, w * 3) == 0 ? fopen(f, "wb") : NULL;
  if (o) { fprintf(o, "P6\n%d %d\n255\n", w, h); fwrite(dots, 3, (size_t)w * h, o); fclose(o); }
  free(dots);
}
static void ScriptStep(const SDL_Rect *at) {
  static const char *p = (const char *)1; static int pump, n;
  if (p == (const char *)1) p = getenv("START_SCRIPT");
  if (!p || ++pump % 4) return;
  switch (*p) {
  case 'U': Move(-1); break;
  case 'D': Move(1); break;
  case 'A': Accept(); break;
  case 'B': Back(); break;
  case 'w': s_shoot = 1; break;
  case 'T': { int x, y; if (sscanf(p + 1, "%4d,%4d", &x, &y) == 2) { SDL_Event e; SDL_zero(e); e.type = SDL_MOUSEBUTTONDOWN; e.button.button = SDL_BUTTON_LEFT; e.button.x = x; e.button.y = y; Event(&e, at); p += 9; } break; }
  case 's': {
    char f[600]; const char *d = getenv("START_SHOTS");
    snprintf(f, sizeof f, "%s/start_%02d.ppm", d ? d : ".", n++);
    FILE *o = fopen(f, "wb");
    if (o) { fprintf(o, "P6\n%d %d\n255\n", S.w, S.h); for (int i = 0; i < S.w * S.h; i++) { fputc(C[i] >> 16 & 255, o); fputc(C[i] >> 8 & 255, o); fputc(C[i] & 255, o); } fclose(o); }
    break;
  }
  case 0: S.quit = 1; return;
  default: break;
  }
  p++;
}

int StartScreen_Run(const StartGame *g, const char *first, char *rom, size_t cap) {
  memset(&S, 0, sizeof S);
  S.g = g;
  KeepPlace_Game(g->rom_crc, g->version); S.goon = KeepPlace_There();
  S.can = Update_Can(g->repo, g->package, g->version);
  UiButtons_Load();
#ifdef __ANDROID__
  S.touch = 1;
#else
  S.touch = getenv("START_TOUCH") != NULL;
#endif
  if (SDL_InitSubSystem(SDL_INIT_VIDEO | SDL_INIT_GAMECONTROLLER) != 0) return kStart_NoWindow;
  EndsWhenAsked();
  S.e = malloc(sizeof *S.e * kNames);
#ifdef _WIN32
  if (!SDL_GetHint(SDL_HINT_RENDER_DRIVER)) SDL_SetHint(SDL_HINT_RENDER_DRIVER, "direct3d11");      /* others stay black on some PCs */
#endif
  SDL_Rect d = { 0, 0, 1280, 800 };
  SDL_GetDisplayUsableBounds(0, &d);
  int ww = SDL_min(1280, d.w * 9 / 10), wh = SDL_min(800, d.h * 9 / 10);
  const char *force = getenv("START_SIZE");
  if (force) sscanf(force, "%dx%d", &ww, &wh);
#ifdef __ANDROID__
  const Uint32 hidden = 0, whole = SDL_WINDOW_FULLSCREEN;          /* without the phone's status bar, and beside its camera too, as the game */
#else
  const char *desk = getenv("XDG_CURRENT_DESKTOP");   /* a Steam Deck in Gaming Mode stretches a window to its screen */
  const Uint32 whole = desk && !strcmp(desk, "gamescope") ? SDL_WINDOW_FULLSCREEN_DESKTOP : 0;
  /* Shown only when its first picture is there. Opened at once it was black for a few pictures: empty at first, and SDL makes the window anew when it
   * takes OpenGL (seen on the Steam Deck). Full screen: as large as the screen from the beginning, so that the first picture fits. */
  const Uint32 hidden = SDL_WINDOW_HIDDEN;
  if (whole && !force) { SDL_Rect all; if (SDL_GetDisplayBounds(0, &all) == 0 && all.w > 0 && all.h > 0) { ww = all.w; wh = all.h; } }
#endif
  SDL_Window *w = S.e ? SDL_CreateWindow(g->title, SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED, ww, wh, SDL_WINDOW_RESIZABLE | SDL_WINDOW_ALLOW_HIGHDPI | whole | hidden) : NULL;
  SDL_Renderer *r = w ? SDL_CreateRenderer(w, -1, SDL_RENDERER_PRESENTVSYNC) : NULL;
  if (w && !r) r = SDL_CreateRenderer(w, -1, SDL_RENDERER_SOFTWARE);
  SDL_Texture *t = NULL;
  int result = kStart_NoWindow, tw = 0, th = 0, seen = !hidden;
  if (r) {
    for (int i = 0; i < SDL_NumJoysticks(); i++) if (SDL_IsGameController(i)) SDL_GameControllerOpen(i);
    S.sel = L_ROM;
    if (first && first[0]) { if (StartScreen_RomIsRight(g, first)) Take(first); }
    if (S.can) Update_Tidy();
    while (!S.quit && !S.play && !S.again) {
      int ow, oh, cw, ch;
      SDL_Event e;
      SDL_GetRendererOutputSize(r, &ow, &oh); SDL_GetWindowSize(w, &cw, &ch);
      if (ow < 1 || oh < 1) { ow = ww; oh = wh; }
      if (oh > ow) { S.w = 256; S.h = SDL_clamp(256 * oh / ow, 240, kMaxH); } else { S.h = 224; S.w = SDL_clamp(224 * ow / oh, 256, kMaxW); if (S.touch && S.w < 472) { S.w = 472; S.h = SDL_min(472 * oh / ow, kMaxH); } }
      SDL_Rect to = { 0, 0, ow, oh };          /* the canvas has the window's shape, but for the limits above */
      if (S.w * oh > S.h * ow) { to.h = S.h * ow / S.w; to.y = (oh - to.h) / 2; } else { to.w = S.w * oh / S.h; to.x = (ow - to.w) / 2; }
      const SDL_Rect in = { to.x * cw / ow, to.y * ch / oh, SDL_max(1, to.w * cw / ow), SDL_max(1, to.h * ch / oh) };
      while (SDL_PollEvent(&e)) Event(&e, &in);
#ifdef __ANDROID__
      Picked();
#endif
      DrawLock(true);
      const uint32_t now = SDL_GetTicks();
      if (S.hold && now - S.hold_t > 450 && now - S.step_t > 170) { S.step_t = now; Move(S.hold); }
      Fill(0, 0, S.w, S.h, Col(g->palette->bg));
      for (int y = 0; y < S.h; y += 2) Fill(0, y, S.w, 1, Col(g->palette->stripe));
      if (S.page == P_UPDATE) DrawUpdate(); else if (S.page > P_FILES) DrawSaves(); else if (S.page) DrawFiles(); else DrawStart();
      if (!t || tw != S.w || th != S.h) {
        if (t) SDL_DestroyTexture(t);
        t = SDL_CreateTexture(r, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, S.w, S.h); tw = S.w; th = S.h;
        if (!t) { DrawLock(false); break; }
        SDL_SetTextureBlendMode(t, SDL_BLENDMODE_NONE);
      }
      SDL_UpdateTexture(t, NULL, C, S.w * 4);
      const SDL_Rect from = { 0, 0, S.w, S.h };
      SDL_SetRenderDrawColor(r, g->palette->bg >> 16 & 255, g->palette->bg >> 8 & 255, g->palette->bg & 255, 255);
      SDL_RenderClear(r);
      if (!SharpScale_Copy(r, t, &from, &to)) { SDL_SetTextureScaleMode(t, SDL_ScaleModeNearest); SDL_RenderCopy(r, t, &from, &to); }
      WindowShot(r);
      SDL_RenderPresent(r);
      DrawLock(false);
      if (!seen) { seen = 1; SDL_ShowWindow(w); SDL_RaiseWindow(w); continue; }          /* and the same picture again at once, now that it is seen */
      ScriptStep(&in);
      SDL_Delay(8);
    }
    result = S.play ? kStart_Play : kStart_Quit;
    if (S.play) {
      KeepPlace_Take(S.sel == L_GOON);
      snprintf(rom, cap, "%s", S.rom);
#ifdef _WIN32
      for (const char *c = S.rom; *c; c++) if (*c & 0x80) {          /* the host opens files with the old functions: the short name has plain letters only */
        wchar_t w1[kPath], w2[kPath];
        MultiByteToWideChar(CP_UTF8, 0, S.rom, -1, w1, kPath);
        if (GetShortPathNameW(w1, w2, kPath)) WideCharToMultiByte(CP_UTF8, 0, w2, -1, rom, (int)cap, NULL, NULL);
        break;
      }
#endif
    }
  }
  SharpScale_Reset();
  if (t) SDL_DestroyTexture(t);
  if (r) SDL_DestroyRenderer(r);
  if (w) SDL_DestroyWindow(w);
  free(S.e); SaveFiles_Free(&S.bag);
  Update_Leave();
  if (S.again) { SDL_Quit(); Update_Restart(); }          /* goes on as the new program */
  return result;
}
