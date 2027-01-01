/* save_files.c - see save_files.h. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#ifdef _WIN32
#include <windows.h>
#include <direct.h>
#include <sys/utime.h>
#define utime _utime
#define utimbuf _utimbuf
#else
#include <utime.h>
#endif
#include "rom_zip.h"
#include "safe_file.h"
#include "save_files.h"

/* The three games keep their saved games in blocks. Behind the data of a block stand two words, the sum and the exclusive or of
 * its words, both counted from a start value. The blocks differ in size, so a file tells which game it is from. */
/* battery 0: the game keeps none. block 0: no check words known, the name has to tell (kAsk_Use). v0, v1: the versions of
 * the states this build loads; least, most: their size. */
typedef struct { uint32_t rom_crc; const char *title, *file; int battery, block, pair; uint16_t from; uint32_t v0, v1; size_t least, most; } Game;
static const Game kGames[] = {
  { 0x31B965DBu, "SOUL BLAZER",      "SoulBlazer",     8192, 0x400, 0x3FA, 0x3652, 11, 11,  300000,  800000 },
  { 0x1C3848C0u, "ILLUSION OF GAIA", "IllusionOfGaia", 8192, 0x200, 0x1FC, 0x3652,  6,  9,  300000,  800000 },
  { 0x974523FFu, "TERRANIGMA",       "Terranigma",     8192, 0x600, 0x5FA, 0x5236, 11, 12, 1000000, 2000000 },
  { 0xEAC3358Du, "ACTRAISER",        "ActRaiser",      8192, 0x1FF0, 0x1FEC, 0, 20, 20, 800000, 2000000 },          /* its own project; the line is from there */
};
/* other games of ours, known only by their names */
static const char *const kOthers[][2] = { { "ActRaiser2", "ACTRAISER 2" } };
enum { kGameN = 4, kStateMost = 4 << 20, kPicMost = 1 << 20, kIn = 64 << 20 };
static const Game *Find(uint32_t crc) { for (int i = 0; i < kGameN; i++) if (kGames[i].rom_crc == crc) return &kGames[i]; return NULL; }

static void P16(uint8_t *p, uint32_t v) { p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); }
static void P32(uint8_t *p, uint32_t v) { P16(p, v); P16(p + 2, v >> 16); }
static uint32_t W(const uint8_t *p) { return (uint32_t)p[0] | (uint32_t)p[1] << 8; }
static int BatteryOf(const Game *g, const uint8_t *d, size_t n) {
  if (!g->block || n != (size_t)g->battery) return 0;
  for (int b = 0; b + g->block <= g->battery; b += 0x100) {
    uint32_t sum = g->from, x = g->from, any = 0;
    for (int i = 0; i < g->pair; i += 2) { const uint32_t w = W(d + b + i); sum += w; x ^= w; any |= w; }
    if (any && (sum & 0xFFFF) == W(d + b + g->pair) && x == W(d + b + g->pair + 2)) return 1;
  }
  return 0;
}
/* 1: a save state of this game that this build can load */
static int StateOf(const Game *g, const uint8_t *d, size_t n) {
  if (n < 0x40) return 0;
  const uint8_t *h = !memcmp(d, "RSGUARD", 7) ? d + 0x30 : d;
  const uint32_t v = (uint32_t)W(h + 4) | W(h + 6) << 16;
  return !memcmp(h, "SLTR", 4) && v >= g->v0 && v <= g->v1 && n >= g->least && n < g->most;
}
static int IsState(const uint8_t *d, size_t n) { return n >= 0x40 && (!memcmp(d, "SLTR", 4) || (!memcmp(d, "RSGUARD", 7) && !memcmp(d + 0x30, "SLTR", 4))); }

/* ── Files ── */
static FILE *Open(const char *p, const char *mode) {
#ifdef _WIN32
  wchar_t w[1100], m[8];
  if (!MultiByteToWideChar(CP_UTF8, 0, p, -1, w, 1100)) return NULL;
  MultiByteToWideChar(CP_UTF8, 0, mode, -1, m, 8);
  return _wfopen(w, m);
#else
  return fopen(p, mode);
#endif
}
static uint8_t *Read(const char *p, size_t most, size_t *n) {
  FILE *f = Open(p, "rb");
  uint8_t *d = NULL;
  *n = 0;
  if (!f) return NULL;
  if (!fseek(f, 0, SEEK_END)) {
    const long l = ftell(f);
    if (l > 0 && (size_t)l <= most && (d = malloc((size_t)l)) != NULL) { rewind(f); if ((*n = fread(d, 1, (size_t)l, f)) != (size_t)l) { free(d); d = NULL; *n = 0; } }
  }
  fclose(f);
  return d;
}
static void Name(int slot, char *out, size_t cap) { if (slot == kSaveBattery) snprintf(out, cap, "save.srm"); else snprintf(out, cap, "save%d.sav", slot); }
static void Path(int slot, const char *tail, char *out, size_t cap) { char n[32]; Name(slot, n, sizeof n); snprintf(out, cap, "saves/%s%s", n, tail); }
int SaveFiles_There(int slot, time_t *when) {
  char p[64]; struct stat st;
  Path(slot, "", p, sizeof p);
  if (stat(p, &st) != 0 || st.st_size <= 0) return 0;
  if (when) *when = st.st_mtime;
  return 1;
}
int SaveFiles_HasBattery(uint32_t crc) { const Game *g = Find(crc); return g && g->battery > 0; }
int SaveFiles_List(uint32_t crc, SaveFile *out) {
  int n = 0;
  for (int s = SaveFiles_HasBattery(crc) ? kSaveBattery : 0; s < kSaveSlots; s++) { SaveFile f = { .slot = s }; if (SaveFiles_There(s, &f.when)) out[n++] = f; }
  return n;
}
void SaveFiles_ZipName(uint32_t crc, char *out, size_t cap) {
  const Game *g = Find(crc);
  const time_t now = time(NULL); const struct tm *t = localtime(&now);
  char d[32] = "";
  if (t) strftime(d, sizeof d, "_%Y-%m-%d_%H%M", t);
  snprintf(out, cap, "%s_saves%s.zip", g ? g->file : "Game", d);
}
static int IsDir(const char *p) {
#ifdef _WIN32
  wchar_t w[1100];
  if (!MultiByteToWideChar(CP_UTF8, 0, p, -1, w, 1100)) return 0;
  const DWORD a = GetFileAttributesW(w);
  return a != INVALID_FILE_ATTRIBUTES && (a & FILE_ATTRIBUTE_DIRECTORY);
#else
  struct stat st;
  return stat(p, &st) == 0 && S_ISDIR(st.st_mode);
#endif
}
void SaveFiles_Folder(char *out, size_t cap) {
#ifdef _WIN32
  wchar_t w[1024]; char h[1024] = "";
  if (GetEnvironmentVariableW(L"USERPROFILE", w, 1024)) WideCharToMultiByte(CP_UTF8, 0, w, -1, h, sizeof h, NULL, NULL);
  snprintf(out, cap, "%s\\Downloads", h);
#else
  /* the folder has another name in other languages: the desktop keeps it in a small file */
  const char *home = getenv("HOME");
  char p[1100], l[600]; FILE *f;
  snprintf(out, cap, "%s/Downloads", home ? home : "");
  snprintf(p, sizeof p, "%s/.config/user-dirs.dirs", home ? home : "");
  if (home && (f = fopen(p, "r")) != NULL) {
    while (fgets(l, sizeof l, f)) if (!strncmp(l, "XDG_DOWNLOAD_DIR=\"$HOME/", 24)) { char *e = strchr(l + 24, '"'); if (e && e > l + 24) { *e = 0; snprintf(out, cap, "%s/%s", home, l + 24); } }
    fclose(f);
  }
#endif
  if (!IsDir(out)) snprintf(out, cap, ".");
}

int SaveFiles_Exists(const char *p) { FILE *f = Open(p, "rb"); if (f) fclose(f); return f != NULL; }

/* ── The little picture: 128 x 112 dots; inside the program a head of 12 bytes and the dots, outside a PNG (not compressed) ── */
enum { kPicW = 128, kPicH = 112, kPicIn = 12 + kPicW * kPicH * 4, kRaw = (kPicW * 3 + 1) * kPicH };
static uint32_t BE(const uint8_t *p) { return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3]; }
static uint8_t *Big(uint8_t *p, uint32_t v) { p[0] = (uint8_t)(v >> 24); p[1] = (uint8_t)(v >> 16); p[2] = (uint8_t)(v >> 8); p[3] = (uint8_t)v; return p + 4; }
static uint8_t *Chunk(uint8_t *p, const char *kind, const uint8_t *d, uint32_t n) {
  p = Big(p, n); memcpy(p, kind, 4); if (n) memcpy(p + 4, d, n);
  return Big(p + 4 + n, rom_zip_crc(p, n + 4));
}
static uint8_t *ToPng(const uint8_t *in, size_t n, size_t *out_n) {
  static const uint8_t sign[8] = { 0x89, 'P', 'N', 'G', 13, 10, 26, 10 }, head[13] = { 0, 0, 0, kPicW, 0, 0, 0, kPicH, 8, 2, 0, 0, 0 };
  if (n != kPicIn || rom_zip_le(in, 4) != 0x42485453u || rom_zip_le(in + 4, 4) != kPicW || rom_zip_le(in + 8, 4) != kPicH) return NULL;
  uint8_t *z = malloc(kRaw + 11), *o = malloc(kRaw + 200), *p = z;
  if (!z || !o) { free(z); free(o); return NULL; }
  *p++ = 0x78; *p++ = 1; *p++ = 1; *p++ = kRaw & 255; *p++ = kRaw >> 8; *p++ = ~kRaw & 255; *p++ = (~kRaw >> 8) & 255;
  uint32_t a = 1, b = 0;
  for (int y = 0; y < kPicH; y++) {
    *p++ = 0;
    for (int x = 0; x < kPicW; x++) { const uint8_t *q = in + 12 + (y * kPicW + x) * 4; *p++ = q[2]; *p++ = q[1]; *p++ = q[0]; }
  }
  for (const uint8_t *q = z + 7; q < p; q++) { a = (a + *q) % 65521; b = (b + a) % 65521; }
  p = Big(p, b << 16 | a);
  uint8_t *e = o; memcpy(e, sign, 8); e += 8;
  e = Chunk(e, "IHDR", head, 13); e = Chunk(e, "IDAT", z, (uint32_t)(p - z)); e = Chunk(e, "IEND", NULL, 0);
  free(z); *out_n = (size_t)(e - o);
  return o;
}
/* Only pictures as written above; for any other the state goes without one. */
static uint8_t *FromPng(const uint8_t *d, size_t n, size_t *out_n) {
  if (n < 33 + 12 || memcmp(d, "\x89PNG", 4) || BE(d + 16) != kPicW || BE(d + 20) != kPicH || d[24] != 8 || d[25] != 2 || d[28]) return NULL;
  uint8_t *z = malloc(n), *raw = malloc(kRaw), *o = malloc(kPicIn);
  size_t l = 0; int ok = 0;
  for (size_t at = 8; z && at + 12 <= n;) {
    const uint32_t m = BE(d + at);
    if (m > n - at - 12) break;
    if (!memcmp(d + at + 4, "IDAT", 4)) { memcpy(z + l, d + at + 8, m); l += m; }
    at += 12 + (size_t)m;
  }
  if (z && raw && o && l > 6 && rom_zip_inflate(z + 2, l - 2, raw, kRaw)) {
    ok = 1;
    P32(o, 0x42485453u); P32(o + 4, kPicW); P32(o + 8, kPicH);
    for (int y = 0; y < kPicH && ok; y++) {
      const uint8_t *q = raw + y * (kPicW * 3 + 1);
      if (*q++) ok = 0;
      for (int x = 0; x < kPicW; x++, q += 3) { uint8_t *w = o + 12 + (y * kPicW + x) * 4; w[0] = q[2]; w[1] = q[1]; w[2] = q[0]; w[3] = 255; }
    }
  }
  free(z); free(raw);
  if (!ok) { free(o); return NULL; }
  *out_n = kPicIn;
  return o;
}

/* ── A zip without compression ── */
typedef struct { FILE *f; uint32_t at; uint8_t *list; size_t used, room; int n, bad; } Zip;
static void Add(Zip *z, const char *name, const uint8_t *d, size_t n, time_t when) {
  const struct tm *t = localtime(&when);
  const uint32_t l = (uint32_t)strlen(name), crc = rom_zip_crc(d, n);
  const uint32_t tim = t ? (uint32_t)(t->tm_hour << 11 | t->tm_min << 5 | t->tm_sec / 2) : 0, day = t && t->tm_year >= 80 ? (uint32_t)((t->tm_year - 80) << 9 | (t->tm_mon + 1) << 5 | t->tm_mday) : 33;
  uint8_t h[30] = { 'P', 'K', 3, 4, 20 }, c[46] = { 'P', 'K', 1, 2, 20, 0, 20 };
  if (z->bad) return;
  P16(h + 10, tim); P16(h + 12, day); P32(h + 14, crc); P32(h + 18, (uint32_t)n); P32(h + 22, (uint32_t)n); P16(h + 26, l);
  memcpy(c + 12, h + 10, 18); P32(c + 42, z->at);          /* time to the lengths, as in the first head */
  if (z->used + 46 + l > z->room) { uint8_t *m = realloc(z->list, z->room = (z->used + 46 + l) * 2); if (!m) { z->bad = 1; return; } z->list = m; }
  memcpy(z->list + z->used, c, 46); memcpy(z->list + z->used + 46, name, l); z->used += 46 + l; z->n++;
  if (fwrite(h, 1, 30, z->f) != 30 || fwrite(name, 1, l, z->f) != l || fwrite(d, 1, n, z->f) != n) z->bad = 1;
  z->at += 30 + l + (uint32_t)n;
}
const char *SaveFiles_Export(uint32_t crc, const char *version, const SaveFile *list, const unsigned char *want, int n, const char *path) {
  const Game *g = Find(crc);
  Zip z = { 0 };
  int took = 0;
  if (!g) return "THE FILE COULD NOT BE WRITTEN";
  z.f = Open(path, "wb");
  if (!z.f) return "THE FILE COULD NOT BE WRITTEN";
  for (int i = 0; i < n && !z.bad; i++) {
    char p[64], name[80]; size_t m, k; uint8_t *d, *png;
    if (want && !want[i]) continue;
    Path(list[i].slot, "", p, sizeof p);
    if (list[i].slot == kSaveBattery) snprintf(name, sizeof name, "%s.srm", g->file); else snprintf(name, sizeof name, "%s_slot%d.state", g->file, list[i].slot + 1);
    if ((d = Read(p, kStateMost, &m)) == NULL) { z.bad = 1; break; }
    Add(&z, name, d, m, list[i].when); free(d); took++;
    if (list[i].slot == kSaveBattery) continue;
    Path(list[i].slot, ".thumb", p, sizeof p); snprintf(name, sizeof name, "%s_slot%d.png", g->file, list[i].slot + 1);
    if ((d = Read(p, kPicMost, &m)) != NULL) { if ((png = ToPng(d, m, &k)) != NULL) { Add(&z, name, png, k, list[i].when); free(png); } free(d); }
  }
  char about[700];
  snprintf(about, sizeof about, "%s %s\r\n%s%s%s%s_slot1.state and so on: save states, only for this program; the .png is the picture of the state.\r\nBack into the game: start screen, EXPORT / IMPORT SAVES, IMPORT.\r\n",
           g->title, version ? version : "", g->battery ? g->file : "", g->battery ? ".srm: what was saved in the game, also for other emulators.\r\n" : "", "", g->file);
  Add(&z, "about.txt", (const uint8_t *)about, strlen(about), time(NULL));
  uint8_t e[22] = { 'P', 'K', 5, 6 };
  P16(e + 8, (uint32_t)z.n); P16(e + 10, (uint32_t)z.n); P32(e + 12, (uint32_t)z.used); P32(e + 16, z.at);
  if (!z.bad && (fwrite(z.list, 1, z.used, z.f) != z.used || fwrite(e, 1, 22, z.f) != 22)) z.bad = 1;
  if (ferror(z.f) || fflush(z.f)) z.bad = 1;
  if (fclose(z.f)) z.bad = 1;
  free(z.list);
  if (z.bad || !took) {
#ifdef _WIN32
    wchar_t w[1100]; if (MultiByteToWideChar(CP_UTF8, 0, path, -1, w, 1100)) _wremove(w);
#else
    remove(path);
#endif
    return took || z.bad ? "THE FILE COULD NOT BE WRITTEN" : "NOTHING IS CHOSEN";
  }
  return NULL;
}

/* ── What the player gives us ── */
static const char *Base(const char *p) { const char *b = p; for (; *p; p++) if (*p == '/' || *p == '\\') b = p + 1; return b; }
static int Ends(const char *s, const char *e) {
  const size_t n = strlen(s), m = strlen(e);
  if (n < m) return 0;
  for (size_t i = 0; i < m; i++) { char c = s[n - m + i]; if (c >= 'A' && c <= 'Z') c = (char)(c + 32); if (c != e[i]) return 0; }
  return 1;
}
static char Low(char c) { return c >= 'A' && c <= 'Z' ? (char)(c + 32) : c; }
/* Starts name with word? Capitals, spaces and the like do not count. How far it reaches, else 0. */
static size_t Begins(const char *name, const char *word) {
  const char *p = name;
  for (; *word; word++) {
    while (*p == ' ' || *p == '_' || *p == '-' || *p == '.' || *p == '\'') p++;
    if (Low(*p) != Low(*word)) return 0;
    p++;
  }
  return (size_t)(p - name);
}
/* the title of another game of ours in the name, else NULL */
static const char *Another(const Game *g, const char *name) {
  /* the longest name that fits: ActRaiser2_slot1.state is not of ActRaiser (told by the ActRaiser project) */
  size_t most = 0;
  const char *title = NULL;
  for (int i = 0; i < kGameN; i++) if (Begins(name, kGames[i].file) && strlen(kGames[i].file) > most) { most = strlen(kGames[i].file); title = &kGames[i] == g ? NULL : kGames[i].title; }
  for (size_t i = 0; i < sizeof kOthers / sizeof kOthers[0]; i++) if (Begins(name, kOthers[i][0]) && strlen(kOthers[i][0]) > most) { most = strlen(kOthers[i][0]); title = kOthers[i][1]; }
  return title;
}
static int Number(const char *p, int from) {          /* a slot's number and then the end of the name: "3.state", "3 (1).state" */
  int s = 0, n = 0;
  for (; *p >= '0' && *p <= '9' && n < 4; p++, n++) s = s * 10 + *p - '0';
  s -= from;
  return n && s >= 0 && s < kSaveSlots && (*p == '.' || *p == ' ' || *p == '(') ? s : -1;
}
/* SoulBlazer_slot3.state, save2.sav: 2; else -1 */
static int SlotOf(const Game *g, const char *name) {
  const size_t n = Begins(name, g->file);
  if (n && Begins(name + n, "slot")) return Number(name + n + Begins(name + n, "slot"), 1);
  return Low(name[0]) == 's' && Low(name[1]) == 'a' && Low(name[2]) == 'v' && Low(name[3]) == 'e' ? Number(name + 4, 0) : -1;
}
static int IsName(const char *a, const char *b, const char *tail) {          /* a is b and tail, without regard to capitals */
  for (int k = 0; k < 2; k++, b = tail) for (; *b; a++, b++) if (Low(*a) != Low(*b)) return 0;
  return !*a;
}
static void Refuse(SaveBag *b, const char *name, const char *why) {
  if (!b->refused++) { snprintf(b->refused_name, sizeof b->refused_name, "%s", name); snprintf(b->why, sizeof b->why, "%s", why); }
}
/* Takes over d or frees it. */
static void Take(const Game *g, SaveBag *b, const char *name, uint8_t *d, size_t n, time_t when) {
  const char *why = NULL, *other = Another(g, name);
  char text[80];
  int slot = kSaveBattery, ask = 0;
  if (IsState(d, n)) {
    if (!StateOf(g, d, n)) why = "A STATE OF ANOTHER GAME OR VERSION";
    slot = SlotOf(g, name);
    if (slot < 0) { slot = kSaveUnknown; ask |= kAsk_Slot; }
    if (!Begins(name, g->file)) ask |= kAsk_Game;
  } else if (!g->battery) why = "THIS GAME HAS PASSWORDS, NO SAVES";
  else if (n != (size_t)g->battery) why = "THIS IS NOT A SAVE";
  else {
    if (g->block && !BatteryOf(g, d, n)) {
      why = "NO GAME IS SAVED IN THIS FILE";
      for (int i = 0; i < kGameN; i++) if (&kGames[i] != g && BatteryOf(&kGames[i], d, n)) { snprintf(text, sizeof text, "THIS IS A SAVE OF %s", kGames[i].title); why = text; }
    }
    if (!IsName(name, g->file, ".srm") && !IsName(name, "save", ".srm")) ask |= kAsk_Use;
  }
  if (!why && other) { snprintf(text, sizeof text, "THE NAME SAYS %s", other); why = text; }
  for (int i = 0; i < b->n && !why; i++) if (b->f[i].slot == slot && slot != kSaveUnknown && b->f[i].size == n && !memcmp(b->f[i].data, d, n)) { free(d); return; }          /* the same twice */
  if (!why && b->n >= kSaveBag) why = "TOO MANY FILES";
  if (why) { Refuse(b, name, why); free(d); return; }
  SaveFile *f = &b->f[b->n++];
  memset(f, 0, sizeof *f);
  f->slot = slot; f->data = d; f->size = n; f->when = when; f->ask = ask; snprintf(f->name, sizeof f->name, "%.79s", name);
}
static int Order(const void *a, const void *b) { const SaveFile *x = a, *y = b; return x->slot != y->slot ? x->slot - y->slot : strcmp(x->name, y->name); }
/* a.state and a.png belong together, save0.sav and save0.sav.thumb too */
static SaveFile *Whose(SaveBag *b, const char *pic) {
  for (int i = 0; i < b->n; i++) {
    char s[80]; snprintf(s, sizeof s, "%s", b->f[i].name);
    char *dot = strrchr(s, '.');
    if (IsName(pic, b->f[i].name, ".thumb")) return &b->f[i];
    if (dot) { *dot = 0; if (IsName(pic, s, ".png")) return &b->f[i]; }
  }
  return NULL;
}
const char *SaveFiles_Open(uint32_t crc, const char *path, const char *name, SaveBag *bag) {
  static char why[80];
  const Game *g = Find(crc);
  size_t n, e;
  memset(bag, 0, sizeof *bag);
  uint8_t *z = g ? Read(path, kIn, &n) : NULL;
  if (!z) return "THE FILE COULD NOT BE READ";
  if (n < 22 || rom_zip_le(z, 4) != 0x04034B50u) {
    Take(g, bag, Base(name && name[0] ? name : path), z, n, time(NULL));
    snprintf(why, sizeof why, "%s", bag->why);
    return bag->n ? NULL : why;
  }
  for (e = n - 22; rom_zip_le(z + e, 4) != 0x06054B50u; --e) if (!e || n - e > 22u + 65535u) { free(z); return "THE ZIP IS DAMAGED"; }
  const uint32_t entries = rom_zip_le(z + e + 10, 2);
  uint64_t spent = 0;    /* what the files say they unpack to: a made-up list may promise thousands of big ones */
  int sure = 0;          /* a battery memory of this game is in it and none of another: its states are of this game too */
  for (int look = 0; look < 2; look++) {          /* the pictures in a second round, when their states are known */
    size_t at = rom_zip_le(z + e + 16, 4);
    for (uint32_t i = 0; i < entries; i++) {
      char full[300]; size_t got = 0, m = 0;
      if (at > n || n - at < 46 || rom_zip_le(z + at, 4) != 0x02014B50u) { SaveFiles_Free(bag); free(z); return "THE ZIP IS DAMAGED"; }
      const size_t l = rom_zip_le(z + at + 28, 2), next = 46 + l + rom_zip_le(z + at + 30, 2) + rom_zip_le(z + at + 32, 2);
      if (next > n - at) { SaveFiles_Free(bag); free(z); return "THE ZIP IS DAMAGED"; }
      snprintf(full, sizeof full, "%.*s", (int)(l < 299 ? l : 299), (const char *)z + at + 46);
      const char *b = Base(full);
      const int pic = Ends(b, ".thumb") || Ends(b, ".png");
      if (b[0] && b[0] != '.' && strncmp(full, "__MACOSX", 8) && (look ? pic : !pic && (Ends(b, ".srm") || Ends(b, ".sav") || Ends(b, ".state")))) {
        spent += rom_zip_le(z + at + 24, 4);
        if (spent > 1u << 29) { SaveFiles_Free(bag); free(z); return "THE ZIP HOLDS TOO MUCH"; }
        SaveFile *f = look ? Whose(bag, b) : NULL;
        uint8_t *d = look && (!f || f->pic) ? NULL : rom_zip_file(z, n, at, &got), *p;
        const uint32_t t = rom_zip_le(z + at + 12, 2), day = rom_zip_le(z + at + 14, 2);
        struct tm tm = { .tm_sec = (int)(t & 31) * 2, .tm_min = (int)(t >> 5 & 63), .tm_hour = (int)(t >> 11), .tm_mday = (int)(day & 31), .tm_mon = (int)(day >> 5 & 15) - 1, .tm_year = (int)(day >> 9) + 80, .tm_isdst = -1 };
        if (!look) {
          if (!d) Refuse(bag, b, "THE FILE IN THE ZIP IS DAMAGED");
          else {
            if (g->block && BatteryOf(g, d, got)) sure |= 1;
            for (int k = 0; k < kGameN; k++) if (&kGames[k] != g && BatteryOf(&kGames[k], d, got)) sure |= 2;
            Take(g, bag, b, d, got, mktime(&tm));
          }
        } else if (d) {
          if (Ends(b, ".png")) { p = FromPng(d, got, &m); free(d); d = p; got = m; }
          if (d && got <= kPicMost) { f->pic = d; f->pic_size = got; } else free(d);
        }
      }
      at += next;
    }
  }
  free(z);
  if (sure == 1) for (int i = 0; i < bag->n; i++) bag->f[i].ask &= ~kAsk_Game;
  qsort(bag->f, (size_t)bag->n, sizeof bag->f[0], Order);
  if (bag->n) return NULL;
  snprintf(why, sizeof why, "%s", bag->refused ? bag->why : "NO SAVES IN THIS FILE");
  return why;
}
int SaveFiles_FreeSlot(const SaveBag *b) {
  for (int s = 0; s < kSaveSlots; s++) { int used = SaveFiles_There(s, NULL); for (int i = 0; i < b->n; i++) used |= b->f[i].slot == s; if (!used) return s; }
  return -1;
}
int SaveFiles_Same(const SaveFile *f) {
  char p[64]; size_t n;
  Path(f->slot, "", p, sizeof p);
  uint8_t *d = Read(p, kStateMost, &n);
  const int same = d && n == f->size && !memcmp(d, f->data, n);
  free(d);
  return same;
}
static int Store(const char *path, const uint8_t *d, size_t n) {
  char tmp[80];
  FILE *f = SafeOpen(tmp, sizeof tmp, path, "wb");
  if (!f) return 0;
  if (fwrite(d, 1, n, f) != n) { fclose(f); remove(tmp); return 0; }
  return SafeClose(f, tmp, path);
}
int SaveFiles_Put(const SaveFile *f, int keep) {
  char p[64], old[80]; size_t n; uint8_t *d;
#ifdef _WIN32
  _mkdir("saves");
#else
  mkdir("saves", 0755);
#endif
  for (int pic = 0; pic < 2 && keep; pic++) {          /* the old one first beside it; without that nothing is replaced */
    if (pic && f->slot == kSaveBattery) break;
    Path(f->slot, pic ? ".thumb" : "", p, sizeof p); snprintf(old, sizeof old, "saves/%s.before", p + 6);
    if ((d = Read(p, kStateMost, &n)) != NULL) { const int ok = Store(old, d, n); free(d); if (!ok && !pic) return 0; }
  }
  Path(f->slot, "", p, sizeof p);
  if (!Store(p, f->data, f->size)) return 0;
  struct utimbuf t = { .actime = f->when, .modtime = f->when };
  if (f->when > 0) utime(p, &t);
  if (f->slot == kSaveBattery) { rename("saves/suspend.sav", "saves/suspend.sav.before"); remove("saves/continue.txt"); return 1; }          /* the place kept when a phone closed the app holds the old battery memory and would bring it back */
  Path(f->slot, ".thumb", p, sizeof p);
  if (!f->pic) remove(p); else Store(p, f->pic, f->pic_size);
  return 1;
}
void SaveFiles_Free(SaveBag *b) { for (int i = 0; i < b->n; i++) { free(b->f[i].data); free(b->f[i].pic); } memset(b, 0, sizeof *b); }
