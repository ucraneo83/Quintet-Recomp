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
#include "sharp_scale.h"
#include "snes_overlay_draw.h"
#include "start_screen.h"
#include "ui_buttons.h"

#ifdef __ANDROID__
void StartScreen_AndroidPick(void);                    /* quintet_android.c */
int StartScreen_AndroidPicked(const char **path, const char **name);
#endif
enum { kMaxW = 600, kMaxH = 640, kNames = 2000, kPath = 1024 };
typedef struct { char name[256]; int dir; } Entry;
static uint32_t C[kMaxW * kMaxH];
static struct {
  const StartGame *g;
  int w, h, page, sel, state;        /* page: 0 start, 1 files; state: 0 no ROM, 1 the right one, 2 another file */
  char rom[kPath], wrong[256], dir[kPath];
  Entry *e; int n, at, top;
  int row_y[40], row_h, rows;        /* what a finger or the mouse can hit */
  int by; uint32_t by_t, dir_t, hold_t, step_t; int way, hold;
  int touch, cx;                     /* made for fingers; the middle and width of the column being drawn */
  int saves;                         /* the list is for a save, not for the ROM */
  const char *note; int bad;         /* what just happened; bad: it went wrong */
  int quit, play;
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
  if (sel) Fill(S.cx - 116, y - (S.row_h - 8) / 2, 232, S.row_h, Col(p->row));
  if (box >= 0) { Box(x, y - 1, 10, 10, Col(sel ? p->sel : p->text)); if (box) Fill(x + 2, y + 1, 6, 6, Col(p->value)); }
  Text(x + (box >= 0 ? 14 : 0), y, b, Col(!on ? p->mid : sel ? p->sel : p->text), 1);
  S.row_y[i] = y; S.rows = i + 1;
}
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
enum { L_PLAY, L_ROM, L_SAVE, L_EXIT, L_SKIP, L_OK, L_N };
/* A game without a save file (ActRaiser 2 keeps none) has no line IMPORT SAVE. */
static int Lacks(int i) { return i == L_SAVE && !S.g->save_file; }
static void DrawStart(void) {
  const int n = L_N - (S.g->save_file == NULL);
  const QmPalette *p = S.g->palette;
  /* For fingers the lines are about 48 dp high: upright under each other if there is room, sideways beside the cartridge. */
  const int side = Side(), tall = !side && S.h > 260, down = side ? (S.h - 224) / 2 : 0;
  const int step = side ? 32 : tall ? SDL_clamp((S.h - 175) / n, 11, 30) : 11, top = side ? 14 + down : tall ? (S.h - 172 - (step - 11) * n) / 3 : 0;
  const int end = side ? top + 140 : top + 125 + step * n, chars = side ? 29 : S.w / 8 - 2;
  S.cx = side ? S.w / 4 : S.w / 2;
  char b[200];
  if (S.g->version) Text(S.w - Len(S.g->version) * 8 - 6, S.h > 260 ? 6 : 1, S.g->version, Col(p->mid), 1);
  Mid(top + 12, S.g->title, Col(p->title), Len(S.g->title) * 16 <= (side ? 236 : S.w - 16) ? 2 : 1);
  Cartridge(S.cx - 42, top + 31, S.state == 1);
  if (S.state == 1) { Mid(top + 101, Fit(S.g->rom_name, chars, 0), Col(p->text), 1); Mid(top + 111, Tr(S.note ? S.note : "ROM FOUND"), Col(S.note && S.bad ? p->alarm : p->on), 1); }
  else {
    snprintf(b, sizeof b, "%s %s", Tr("NEEDED:"), S.g->rom_name); if (Len(b) > chars) snprintf(b, sizeof b, "%s", S.g->rom_name); Mid(top + 101, Fit(b, chars, 0), Col(p->text), 1);
    if (S.state == 2) { snprintf(b, sizeof b, "%s %s", Tr("ANOTHER FILE:"), S.wrong); Mid(top + 111, Fit(b, chars, 0), Col(p->alarm), 1); }
    else Mid(top + 111, Tr(S.note ? S.note : "YOUR OWN ROM, ALSO IN A ZIP"), Col(!S.note ? p->dim : S.bad ? p->alarm : p->on), 1);
  }
  S.row_h = step > 12 ? step - 2 : step;
  const int y = side ? 16 + down + (step - 8) / 2 : top + 125 + (step - 8) / 2, left = S.cx;
  if (side) S.cx = S.w - 124;
  Row(L_PLAY, y, "PLAY", S.state == 1, -1);
  Row(L_ROM, y + step, "CHOOSE ROM", 1, -1);
  S.row_y[L_SAVE] = -1000;
  if (!Lacks(L_SAVE)) Row(L_SAVE, y + step * 2, "IMPORT SAVE", 1, -1);
  Row(L_EXIT, y + step * (n - 3), "EXIT GAME", 1, -1);
  Row(L_SKIP, y + step * (n - 2), "SKIP THIS SCREEN NEXT TIME", 1, UiButtons_SkipStart());
  Row(L_OK, y + step * (n - 1), UiButtons_LowerAccepts() ? "MENU ACCEPTS: A/CROSS" : "MENU ACCEPTS: B/CIRCLE", 1, -1);
  S.cx = left;
#ifdef __ANDROID__
  Mid(end + 10, Tr("IN THE GAME: THE MENU BUTTON"), Col(p->dim), 1);
#else
  Mid(end + 3, Tr("MENU IN THE GAME: ESC"), Col(p->dim), 1);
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
  Mid(8, Tr(S.saves ? "IMPORT SAVE" : "CHOOSE ROM"), Col(p->title), 1);
  Mid(20, Fit(S.dir[0] ? S.dir : Tr("DRIVES"), S.w / 8 - 2, 1), Col(p->dim), 1);
  if (S.at < S.top) S.top = S.at;
  if (S.at >= S.top + lines) S.top = S.at - lines + 1;
  S.rows = 0; S.row_h = pitch;
  for (int i = S.top; i < S.n && i < S.top + lines; i++) {
    const int y = 34 + (pitch - 8) / 2 + (i - S.top) * pitch, sel = i == S.at;
    if (sel) Fill(8, y - (pitch - 8) / 2, S.w - 16, pitch, Col(p->row));
    Text(16, y, Fit(S.e[i].name, chars - 2, 0), Col(sel ? p->sel : S.e[i].dir ? p->value : p->text), 1);
    if (S.e[i].dir) Text(S.w - 24, y, ">", Col(sel ? p->sel : p->value), 1);
    S.row_y[S.rows++] = y;
    if (S.rows == 40) break;
  }
  if (!S.n) Mid(60, Tr("NOTHING HERE"), Col(p->dim), 1);
  for (int k = 0; k < 4; k++) {
    if (S.top > 0) Fill(S.w / 2 - k, 30 + k, 2 * k + 1, 1, Col(p->title));
    if (S.top + lines < S.n) Fill(S.w / 2 - k, S.h - 31 - k, 2 * k + 1, 1, Col(p->title));
  }
  Mid(S.h - 24, Tr(S.saves ? "FOLDERS AND SAVES (.SRM .SAV)" : "FOLDERS, ROMS AND ZIPS"), Col(p->title), 1);
  Mid(S.h - 13, Tr(UiButtons_LowerAccepts() ? "A/CROSS OK  B/CIRCLE BACK" : "B/CIRCLE OK  A/CROSS BACK"), Col(p->dim), 1);
}

/* ── Files ── */
static int IsRom(const char *n) {
  const size_t l = strlen(n);
  if (S.saves) return l > 4 && (!SDL_strcasecmp(n + l - 4, ".srm") || !SDL_strcasecmp(n + l - 4, ".sav"));
  return l > 4 && (rom_zip_is_rom_name((const uint8_t *)n, l) || !SDL_strcasecmp(n + l - 4, ".zip"));
}
static int Before(const void *a, const void *b) { const Entry *x = a, *y = b; return x->dir != y->dir ? y->dir - x->dir : SDL_strcasecmp(x->name, y->name); }
static void Add(const char *n, int dir) {
  if (S.n >= kNames || strlen(n) >= sizeof S.e[0].name) return;
  snprintf(S.e[S.n].name, sizeof S.e[0].name, "%s", n); S.e[S.n++].dir = dir;
}
#ifdef _WIN32
static void List(void) {
  S.n = S.at = S.top = 0;
  if (!S.dir[0]) { char d[4] = "A:\\"; const DWORD m = GetLogicalDrives(); for (int i = 0; i < 26; i++) if (m >> i & 1) { d[0] = (char)('A' + i); Add(d, 1); } return; }
  wchar_t w[kPath]; char u[kPath + 4], n[780];
  WIN32_FIND_DATAW f;
  snprintf(u, sizeof u, "%s%s*", S.dir, S.dir[strlen(S.dir) - 1] == '\\' ? "" : "\\");
  MultiByteToWideChar(CP_UTF8, 0, u, -1, w, kPath);
  HANDLE h = FindFirstFileW(w, &f);
  if (h != INVALID_HANDLE_VALUE) do {
    if (f.dwFileAttributes & (FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM) || f.cFileName[0] == '.') continue;
    WideCharToMultiByte(CP_UTF8, 0, f.cFileName, -1, n, sizeof n, NULL, NULL);
    const int dir = (f.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != 0;
    if (dir || IsRom(n)) Add(n, dir);
  } while (FindNextFileW(h, &f));
  if (h != INVALID_HANDLE_VALUE) FindClose(h);
  qsort(S.e, (size_t)S.n, sizeof *S.e, Before);
}
static FILE *Open(const char *p) { wchar_t w[kPath]; MultiByteToWideChar(CP_UTF8, 0, p, -1, w, kPath); return _wfopen(w, L"rb"); }
static const char kSlash = '\\';
#else
static void List(void) {
  S.n = S.at = S.top = 0;
  DIR *d = opendir(S.dir[0] ? S.dir : "/");
  struct dirent *e;
  if (d) {
    while ((e = readdir(d)) != NULL) {
      char p[kPath + 300]; struct stat st;
      if (e->d_name[0] == '.') continue;
      snprintf(p, sizeof p, "%s/%s", S.dir, e->d_name);
      if (stat(p, &st) != 0) continue;
      if (S_ISDIR(st.st_mode) || (S_ISREG(st.st_mode) && IsRom(e->d_name))) Add(e->d_name, S_ISDIR(st.st_mode) != 0);
    }
    closedir(d);
  }
  qsort(S.e, (size_t)S.n, sizeof *S.e, Before);
}
static FILE *Open(const char *p) { return fopen(p, "rb"); }
static const char kSlash = '/';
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
int StartScreen_Skipped(const StartGame *g, const char *rom) { UiButtons_Load(); return UiButtons_SkipStart() && StartScreen_RomIsRight(g, rom); }

static void Take(const char *path) {
  if (StartScreen_RomIsRight(S.g, path)) { snprintf(S.rom, sizeof S.rom, "%s", path); S.state = 1; S.sel = L_PLAY; }
  else { S.state = S.state == 1 ? 1 : 2; snprintf(S.wrong, sizeof S.wrong, "%s", Base(path)); S.sel = L_ROM; }
}
/* A save of the same game from elsewhere. The present one stays beside it as ...before. */
static void Import(const char *path) {
  FILE *f = Open(path), *o;
  uint8_t *d = malloc(S.g->save_size + 1);
  const size_t n = f && d ? fread(d, 1, S.g->save_size + 1, f) : 0;
  char tmp[300], old[300];
  if (f) fclose(f);
  S.sel = L_SAVE; S.bad = 1;
  S.note = "THIS IS NOT A SAVE OF THE GAME";
  if (n == S.g->save_size) {
    S.note = "THE SAVE COULD NOT BE STORED";
    char dir[256]; snprintf(dir, sizeof dir, "%s", S.g->save_file); char *b = (char *)Base(dir);
#ifdef _WIN32
    if (b > dir) { b[-1] = 0; CreateDirectoryA(dir, NULL); }
#else
    if (b > dir) { b[-1] = 0; mkdir(dir, 0755); }
#endif
    snprintf(old, sizeof old, "%s.before", S.g->save_file);
    if ((f = fopen(S.g->save_file, "rb")) != NULL) {
      uint8_t *k = malloc(S.g->save_size);
      const size_t m = k ? fread(k, 1, S.g->save_size, f) : 0;
      fclose(f);
      if ((o = SafeOpen(tmp, sizeof tmp, old, "wb")) != NULL) { fwrite(k, 1, m, o); if (!SafeClose(o, tmp, old)) { free(k); free(d); return; } }
      else { free(k); free(d); return; }
      free(k);
    }
    if ((o = SafeOpen(tmp, sizeof tmp, S.g->save_file, "wb")) != NULL) { fwrite(d, 1, n, o); if (SafeClose(o, tmp, S.g->save_file)) { S.note = f ? "SAVE TAKEN, THE OLD ONE IS KEPT" : "SAVE TAKEN"; S.bad = 0; } }
  }
  free(d);
}
static void Files(void) {
#ifdef __ANDROID__
  StartScreen_AndroidPick();          /* the phone has its own list; the answer comes to Picked() */
  return;
#endif
  if (!S.dir[0]) {
    const char *home = getenv(kSlash == '/' ? "HOME" : "USERPROFILE");
    snprintf(S.dir, sizeof S.dir, "%s", S.rom[0] ? S.rom : home ? home : "");
    if (S.rom[0]) { char *b = (char *)Base(S.dir); if (b > S.dir) b[-1] = 0; }
    if (kSlash == '\\' && strlen(S.dir) == 2) strcat(S.dir, "\\");
  }
  List(); S.page = 1;
}
#ifdef __ANDROID__
/* The copy the app made is kept as the ROM, a zip as it is; anything else goes again. */
static void Picked(void) {
  const char *path, *name, *keep = getenv("START_ROM");
  if (!StartScreen_AndroidPicked(&path, &name)) return;
  S.note = NULL;
  if (!path[0]) { static char why[80]; snprintf(why, sizeof why, "%s", name); if (why[0]) { S.note = why; S.bad = 1; } return; }
  if (S.saves) Import(path);
  else if (keep && StartScreen_RomIsRight(S.g, path) && rename(path, keep) == 0) Take(keep);
  else { S.state = S.state == 1 ? 1 : 2; snprintf(S.wrong, sizeof S.wrong, "%s", name); if (S.state == 1) { S.note = "ANOTHER FILE, THE ROM STAYS"; S.bad = 1; } }
  remove(path);
}
#endif
static void Up(void) {
  char was[256];
  const size_t n = strlen(S.dir);
  if (kSlash == '\\' ? !S.dir[0] : n <= 1) { S.page = 0; return; }
  if (kSlash == '\\' && n <= 3) { snprintf(was, sizeof was, "%s", S.dir); S.dir[0] = 0; }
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
  if (S.page) {
    char p[kPath + 300];
    if (S.at >= S.n) return;
    const size_t n = strlen(S.dir);
    snprintf(p, sizeof p, "%s%s%s", S.dir, n && S.dir[n - 1] != kSlash ? (char[2]){ kSlash, 0 } : "", S.e[S.at].name);
    if (strlen(p) >= kPath) return;
    if (S.e[S.at].dir) { snprintf(S.dir, sizeof S.dir, "%s", p); List(); }
    else { S.page = 0; if (S.saves) Import(p); else Take(p); }
    return;
  }
  switch (S.sel) {
  case L_PLAY: if (S.state == 1) S.play = 1; else S.sel = L_ROM; break;
  case L_ROM: S.saves = 0; S.note = NULL; Files(); break;
  case L_SAVE: if (S.g->save_file) { S.saves = 1; S.note = NULL; Files(); } break;
  case L_EXIT: S.quit = 1; break;
  case L_SKIP: UiButtons_SetSkipStart(!UiButtons_SkipStart()); break;
  case L_OK: UiButtons_Set(!UiButtons_LowerAccepts()); break;
  }
}
static void Back(void) { if (S.page) Up(); else S.sel = L_EXIT; }          /* never out of the program by a slip */
static void Move(int d) {
  if (S.page) { if (S.n) S.at = d > 1 || d < -1 ? SDL_clamp(S.at + d, 0, S.n - 1) : (S.at + d + S.n) % S.n; }
  else do S.sel = (S.sel + (d > 0 ? 1 : L_N - 1)) % L_N; while (Lacks(S.sel));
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
    if (S.page) { const int at = S.top + i; if (at < S.n) { S.at = at; Accept(); } } else { S.sel = i; Accept(); }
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
    case SDL_CONTROLLER_BUTTON_START: if (!S.page && S.state == 1) S.play = 1; break;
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
  case SDL_DROPFILE: S.page = 0; S.saves = 0; Take(e->drop.file); SDL_free(e->drop.file); break;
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
  UiButtons_Load();
#ifdef __ANDROID__
  S.touch = 1;
#else
  S.touch = getenv("START_TOUCH") != NULL;
#endif
  if (SDL_InitSubSystem(SDL_INIT_VIDEO | SDL_INIT_GAMECONTROLLER) != 0) return kStart_NoWindow;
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
  const Uint32 whole = SDL_WINDOW_FULLSCREEN;          /* without the phone's status bar, and beside its camera too, as the game */
#else
  const Uint32 whole = 0;
#endif
  SDL_Window *w = S.e ? SDL_CreateWindow(g->title, SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED, ww, wh, SDL_WINDOW_RESIZABLE | SDL_WINDOW_ALLOW_HIGHDPI | whole) : NULL;
  SDL_Renderer *r = w ? SDL_CreateRenderer(w, -1, SDL_RENDERER_PRESENTVSYNC) : NULL;
  if (w && !r) r = SDL_CreateRenderer(w, -1, SDL_RENDERER_SOFTWARE);
  SDL_Texture *t = NULL;
  int result = kStart_NoWindow, tw = 0, th = 0;
  if (r) {
    for (int i = 0; i < SDL_NumJoysticks(); i++) if (SDL_IsGameController(i)) SDL_GameControllerOpen(i);
    S.sel = L_ROM;
    if (first && first[0]) { if (StartScreen_RomIsRight(g, first)) Take(first); }
    while (!S.quit && !S.play) {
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
      if (S.page) DrawFiles(); else DrawStart();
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
      ScriptStep(&in);
      SDL_Delay(8);
    }
    result = S.play ? kStart_Play : kStart_Quit;
    if (S.play) {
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
  free(S.e);
  return result;
}
