/* update.c - see update.h. Before anything is replaced: the address is built here (only the version comes from the answer, and only as three numbers), the
 * size and the SHA-256 that GitHub gives must fit, every file is unpacked beside the old ones, and the program in it must name the promised version. Then
 * the files change places; when one cannot, all go back. The old ones are kept until the new program has started. */
#include <SDL.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rom_zip.h"
#include "update.h"
enum { kPath = 1024, kFiles = 400, kAnswerMax = 2 << 20, kPackageMax = 96 << 20 };
static struct {
  char repo[80], package[40], own[24], base[kPath], exe[kPath], name[128];
  SDL_mutex *lock; SDL_Thread *thread; SDL_atomic_t stop, busy;
  UpdateInfo i; char sha[65]; long size;
} U;

/* ── The system: files, and one download ── */
#ifdef _WIN32
#include <windows.h>
#include <winhttp.h>
static wchar_t *Wide(const char *s, wchar_t *w) { if (!MultiByteToWideChar(CP_UTF8, 0, s, -1, w, kPath)) w[0] = 0; for (wchar_t *p = w; *p; p++) if (*p == '/') *p = '\\'; return w; }
static FILE *Open(const char *p, const char *m) { wchar_t w[kPath], n[8]; return _wfopen(Wide(p, w), Wide(m, n)); }
static int Rename(const char *a, const char *b) { wchar_t x[kPath], y[kPath]; return MoveFileExW(Wide(a, x), Wide(b, y), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH) != 0; }
static void MakeDir(const char *p) { wchar_t w[kPath]; CreateDirectoryW(Wide(p, w), NULL); }
static void Delete(const char *p) { wchar_t w[kPath]; DeleteFileW(Wide(p, w)); }
static void DeleteDir(const char *p) { wchar_t w[kPath]; RemoveDirectoryW(Wide(p, w)); }
static int There(const char *p) { wchar_t w[kPath]; return GetFileAttributesW(Wide(p, w)) != INVALID_FILE_ATTRIBUTES; }
static void Runnable(const char *p) { (void)p; }
static void OwnExe(char *out) { wchar_t w[kPath]; const DWORD n = GetModuleFileNameW(NULL, w, kPath); out[0] = 0; if (n && n < kPath) WideCharToMultiByte(CP_UTF8, 0, w, -1, out, kPath, NULL, NULL); for (char *p = out; *p; p++) if (*p == '\\') *p = '/'; }
/* 1: whole, 0: no connection or refused, -1: stopped, -2: cannot be written. ask: GitHub's "there is no release" (404) is an answer too */
static int Fetch(const char *url, const char *to, long max, int ask) {
  wchar_t host[200], path[kPath], w[kPath];
  URL_COMPONENTS c = { .dwStructSize = sizeof c, .lpszHostName = host, .dwHostNameLength = 200, .lpszUrlPath = path, .dwUrlPathLength = kPath };
  HINTERNET s = NULL, h = NULL, r = NULL;
  DWORD code = 0, len = sizeof code;
  FILE *f = NULL;
  int ok = 0;
  long got = 0;
  if (!MultiByteToWideChar(CP_UTF8, 0, url, -1, w, kPath) || !WinHttpCrackUrl(w, 0, 0, &c)) return 0;
  const int tls = c.nScheme == INTERNET_SCHEME_HTTPS;
  s = WinHttpOpen(L"Quintet-Recomp-Updater", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, WINHTTP_NO_PROXY_NAME, WINHTTP_NO_PROXY_BYPASS, 0);
  if (!s) s = WinHttpOpen(L"Quintet-Recomp-Updater", WINHTTP_ACCESS_TYPE_DEFAULT_PROXY, WINHTTP_NO_PROXY_NAME, WINHTTP_NO_PROXY_BYPASS, 0);
  if (s) { WinHttpSetTimeouts(s, 10000, 10000, 15000, 15000); h = WinHttpConnect(s, host, c.nPort, 0); }
  if (h) r = WinHttpOpenRequest(h, L"GET", path, NULL, WINHTTP_NO_REFERER, WINHTTP_DEFAULT_ACCEPT_TYPES, tls ? WINHTTP_FLAG_SECURE : 0);
  /* a redirect from https to http is refused by WinHTTP's own policy */
  if (r && WinHttpSendRequest(r, WINHTTP_NO_ADDITIONAL_HEADERS, 0, WINHTTP_NO_REQUEST_DATA, 0, 0, 0) && WinHttpReceiveResponse(r, NULL) &&
      WinHttpQueryHeaders(r, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, WINHTTP_HEADER_NAME_BY_INDEX, &code, &len, WINHTTP_NO_HEADER_INDEX) && (code == 200 || (ask && code == 404))) {
    f = Open(to, "wb");
    if (!f) ok = -2;
    while (f) {
      static uint8_t b[1 << 16];
      DWORD n = 0;
      if (SDL_AtomicGet(&U.stop)) { ok = -1; break; }
      if (!WinHttpReadData(r, b, sizeof b, &n)) break;
      if (!n) { ok = 1; break; }
      got += (long)n;
      if (got > max) break;
      if (fwrite(b, 1, n, f) != n) { ok = -2; break; }
      SDL_LockMutex(U.lock); U.i.got = got; SDL_UnlockMutex(U.lock);
    }
    if (f && fclose(f) && ok == 1) ok = -2;
  }
  if (r) WinHttpCloseHandle(r);
  if (h) WinHttpCloseHandle(h);
  if (s) WinHttpCloseHandle(s);
  return ok;
}
#else
#include <errno.h>
#include <signal.h>
#include <sys/stat.h>
#include <unistd.h>
static FILE *Open(const char *p, const char *m) { return fopen(p, m); }
static int Rename(const char *a, const char *b) { return rename(a, b) == 0; }
static void MakeDir(const char *p) { mkdir(p, 0755); }
static void Delete(const char *p) { unlink(p); }
static void DeleteDir(const char *p) { rmdir(p); }
static int There(const char *p) { struct stat st; return stat(p, &st) == 0; }
static void Runnable(const char *p) { chmod(p, 0755); }
static long SizeOf(const char *p) { struct stat st; return stat(p, &st) == 0 ? (long)st.st_size : 0; }
static void OwnExe(char *out) { const ssize_t n = readlink("/proc/self/exe", out, kPath - 1); out[n > 0 ? n : 0] = 0; }
#ifdef __ANDROID__
int Update_AndroidFetch(const char *url, const char *to, long max, int ask);          /* quintet_android.c; as Fetch */
int Update_AndroidInstall(const char *apk);                                   /* the phone's installer asks; 1: it has the file */
int Update_AndroidStopped(void) { return SDL_AtomicGet(&U.stop); }
void Update_AndroidGot(long got) { SDL_LockMutex(U.lock); U.i.got = got; SDL_UnlockMutex(U.lock); }
static int Fetch(const char *url, const char *to, long max, int ask) { return Update_AndroidFetch(url, to, max, ask); }
#else
#include <fcntl.h>
#include <spawn.h>
#include <sys/wait.h>
extern char **environ;
static int Fetch(const char *url, const char *to, long max, int ask) {
  char limit[24], *env[600];
  int n = 0, st = 0;
  /* Steam gives its games libraries of its own; the system's curl needs the system's */
  for (char **e = environ; *e && n < 598; e++) if (strncmp(*e, "LD_LIBRARY_PATH=", 16) && strncmp(*e, "LD_PRELOAD=", 11)) env[n++] = *e;
  env[n] = NULL;
  snprintf(limit, sizeof limit, "%ld", max);
  const char *proto = strncmp(url, "https:", 6) ? "=http" : "=https";          /* http: only the test's own machine, see Address() */
  const char *const a[] = { "curl", ask ? "-sSL" : "-sSfL", "--proto", proto, "--proto-redir", proto, "--max-redirs", "5", "--connect-timeout", "10", "--speed-limit", "200", "--speed-time", "20",
                            "--max-filesize", limit, "-A", "Quintet-Recomp-Updater", "-o", to, "--", url, NULL };
  posix_spawn_file_actions_t fa;
  pid_t pid = 0;
  posix_spawn_file_actions_init(&fa);
  for (int k = 0; k < 3; k++) posix_spawn_file_actions_addopen(&fa, k, "/dev/null", k ? O_WRONLY : O_RDONLY, 0);
  const int e = posix_spawnp(&pid, "curl", &fa, NULL, (char *const *)a, env);
  posix_spawn_file_actions_destroy(&fa);
  if (e) return 0;
  for (;;) {
    const pid_t r = waitpid(pid, &st, WNOHANG);
    if (r == pid) break;
    if (r < 0 && errno != EINTR) return 0;
    const long got = SizeOf(to);
    SDL_LockMutex(U.lock); U.i.got = got; SDL_UnlockMutex(U.lock);
    if (SDL_AtomicGet(&U.stop) || got > max) { kill(pid, SIGKILL); waitpid(pid, &st, 0); return got > max ? 0 : -1; }
    SDL_Delay(40);
  }
  return !WIFEXITED(st) ? 0 : WEXITSTATUS(st) == 0 ? 1 : WEXITSTATUS(st) == 23 ? -2 : 0;          /* 23: could not be written */
}
#endif
#endif

/* ── SHA-256 (FIPS 180-4) ── */
static void Sha256(const uint8_t *d, size_t n, char hex[65]) {
  static const uint32_t k[64] = { 0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2 };
  uint32_t h[8] = { 0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19 }, w[64];
  const uint64_t bits = (uint64_t)n * 8;
  const size_t blocks = (n + 8) / 64 + 1;
#define ROR(x, r) ((x) >> (r) | (x) << (32 - (r)))
  for (size_t b = 0; b < blocks; b++) {
    for (int i = 0; i < 16; i++) {
      w[i] = 0;
      for (int j = 0; j < 4; j++) {
        const size_t at = b * 64 + (size_t)i * 4 + (size_t)j;
        const uint8_t v = at < n ? d[at] : at == n ? 0x80 : at >= blocks * 64 - 8 ? (uint8_t)(bits >> (8 * (blocks * 64 - 1 - at))) : 0;
        w[i] = w[i] << 8 | v;
      }
    }
    for (int i = 16; i < 64; i++) w[i] = w[i - 16] + (ROR(w[i - 15], 7) ^ ROR(w[i - 15], 18) ^ w[i - 15] >> 3) + w[i - 7] + (ROR(w[i - 2], 17) ^ ROR(w[i - 2], 19) ^ w[i - 2] >> 10);
    uint32_t s[8];
    memcpy(s, h, sizeof s);
    for (int i = 0; i < 64; i++) {
      const uint32_t x = s[7] + (ROR(s[4], 6) ^ ROR(s[4], 11) ^ ROR(s[4], 25)) + ((s[4] & s[5]) ^ (~s[4] & s[6])) + k[i] + w[i], y = (ROR(s[0], 2) ^ ROR(s[0], 13) ^ ROR(s[0], 22)) + ((s[0] & s[1]) ^ (s[0] & s[2]) ^ (s[1] & s[2]));
      for (int j = 7; j > 0; j--) s[j] = s[j - 1];
      s[4] += x; s[0] = x + y;
    }
    for (int i = 0; i < 8; i++) h[i] += s[i];
  }
#undef ROR
  for (int i = 0; i < 8; i++) snprintf(hex + i * 8, 9, "%08x", (unsigned)h[i]);
}

/* ── GitHub's answer (JSON): only looked into, never changed. The text ends with a zero byte. ── */
static const char *Blank(const char *p) { while (*p == ' ' || *p == '\n' || *p == '\r' || *p == '\t') p++; return p; }
static const char *SkipText(const char *p) { for (p++; *p && *p != '"'; p++) if (*p == '\\' && p[1]) p++; return *p ? p + 1 : p; }
static const char *Skip(const char *p) {
  int deep = 0;
  for (p = Blank(p); *p;) {
    if (*p == '"') { p = SkipText(p); if (!deep) return p; continue; }
    if (*p == '{' || *p == '[') { deep++; p++; continue; }
    if (*p == '}' || *p == ']') { if (!deep) return p; p++; if (!--deep) return p; continue; }
    if (!deep && *p == ',') return p;
    p++;
  }
  return p;
}
static const char *Member(const char *p, const char *key) {          /* of the object at p */
  const size_t n = strlen(key);
  p = p ? Blank(p) : "";
  if (*p != '{') return NULL;
  for (p = Blank(p + 1); *p == '"';) {
    const char *name = p + 1, *end = SkipText(p);
    p = Blank(end);
    if (*p != ':') return NULL;
    p = Blank(p + 1);
    if ((size_t)(end - name) == n + 1 && !memcmp(name, key, n)) return p;
    p = Blank(Skip(p));
    if (*p == ',') p = Blank(p + 1);
  }
  return NULL;
}
static int Text(const char *p, char *out, size_t cap) {
  size_t n = 0;
  if (!p || *p != '"') { out[0] = 0; return 0; }
  for (p++; *p && *p != '"' && n + 1 < cap; p++) {
    char c = *p;
    if (c == '\\' && p[1]) { c = *++p; if (c == 'n' || c == 'r' || c == 't') c = ' '; else if (c == 'u') { c = '?'; for (int k = 0; k < 4 && p[1]; k++) p++; } }
    out[n++] = c;
  }
  out[n] = 0;
  return 1;
}
/* three numbers and nothing else, perhaps behind a v: it becomes part of an address */
static int Number(const char *s, int v[3]) {
  if (*s == 'v') s++;
  for (int k = 0; k < 3; k++) {
    int n = 0;
    for (v[k] = 0; *s >= '0' && *s <= '9'; s++, n++) v[k] = v[k] * 10 + (*s - '0');
    if (!n || n > 4 || (k < 2 && *s++ != '.')) return 0;
  }
  return *s == 0;
}
static int Newer(const char *a, const char *b) {
  int x[3], y[3];
  if (!Number(a, x) || !Number(b, y)) return 0;
  for (int k = 0; k < 3; k++) if (x[k] != y[k]) return x[k] > y[k];
  return 0;
}

/* ── Talking to the screen ── */
static void Now(int state, const char *why) { SDL_LockMutex(U.lock); U.i.state = state; U.i.why = why; if (state == kUp_Loading) U.i.got = 0; SDL_UnlockMutex(U.lock); }
void Update_Look(UpdateInfo *out) { if (!U.lock) { memset(out, 0, sizeof *out); return; } SDL_LockMutex(U.lock); *out = U.i; SDL_UnlockMutex(U.lock); }
static void In(char *out, const char *dir, const char *file) { snprintf(out, kPath, "%s%s%s", U.base, dir, file); }
static uint8_t *Read(const char *path, long max, size_t *n) {
  FILE *f = Open(path, "rb");
  uint8_t *d = NULL;
  long l = 0;
  if (!f) return NULL;
  if (!fseek(f, 0, SEEK_END)) l = ftell(f);
  if (l > 0 && l <= max && (d = malloc((size_t)l + 1)) != NULL) { rewind(f); if (fread(d, 1, (size_t)l, f) != (size_t)l) { free(d); d = NULL; } else { d[l] = 0; *n = (size_t)l; } }
  fclose(f);
  return d;
}
/* Tests may put a server on this machine in GitHub's place (UPDATE_TEST_SERVER=http://127.0.0.1:PORT); any other value is ignored. */
static void Address(char *out, size_t cap, const char *real, const char *path) {
  const char *t = getenv("UPDATE_TEST_SERVER");
  int port = 0, used = 0;
  if (t && sscanf(t, "http://127.0.0.1:%5d%n", &port, &used) == 1 && !t[used] && port > 0) snprintf(out, cap, "http://127.0.0.1:%d%s", port, path);
  else snprintf(out, cap, "%s%s", real, path);
}
#ifdef _WIN32
#define PACKAGE "-Windows.zip"
#elif defined(__ANDROID__)
#define PACKAGE "-Android.apk"
#else
#define PACKAGE "-SteamDeck.tar.gz"
#endif

/* ── What is there? ── */
static int Answer(char *json) {
  char tag[24], name[120], want[80], digest[80], *body = NULL;
  const char *a = Member(json, "assets");
  int v[3];
  if (!Member(json, "tag_name") && Text(Member(json, "status"), tag, sizeof tag) && !strcmp(tag, "404")) return 1;          /* no release yet: nothing newer */
  if (!Text(Member(json, "tag_name"), tag, sizeof tag) || !Number(tag, v) || !a || *a != '[') return 0;
  const char *pre = Member(json, "prerelease"), *draft = Member(json, "draft");
  if ((pre && *pre == 't') || (draft && *draft == 't')) return 0;
  SDL_LockMutex(U.lock);
  snprintf(U.i.version, sizeof U.i.version, "%d.%d.%d", v[0], v[1], v[2]);
  memset(U.i.news, 0, sizeof U.i.news);
  SDL_UnlockMutex(U.lock);
  const char *b = Member(json, "body");
  const size_t room = b ? (size_t)(Skip(b) - b) + 1 : 0;
  if (room && (body = malloc(room)) != NULL && Text(b, body, room)) {
    const char *s = strstr(body, "<!-- update:"), *e = s ? strstr(s, "-->") : NULL;
    if (e) for (int k = 0; k < 4 && s < e; k++) {
      s += k ? 1 : 12;
      const char *c = s;
      while (c < e && *c != '|') c++;
      while (s < c && *s == ' ') s++;
      int n = (int)(c - s);
      while (n && s[n - 1] == ' ') n--;
      SDL_LockMutex(U.lock); snprintf(U.i.news[k], sizeof U.i.news[k], "%.*s", n, s); SDL_UnlockMutex(U.lock);
      s = c;
    }
  }
  free(body);
  if (!Newer(tag, U.own)) return 1;
  snprintf(want, sizeof want, "%s%s", U.package, PACKAGE);
  for (a = Blank(a + 1); *a == '{';) {
    if (Text(Member(a, "name"), name, sizeof name) && !strcmp(name, want)) {
      const char *s = Member(a, "size");
      U.size = s ? strtol(s, NULL, 10) : 0;
      if (!Text(Member(a, "digest"), digest, sizeof digest) || strncmp(digest, "sha256:", 7) || strlen(digest) != 71 || U.size <= 0 || U.size > kPackageMax) return 0;
      memcpy(U.sha, digest + 7, 65);
      SDL_LockMutex(U.lock); U.i.size = U.size; SDL_UnlockMutex(U.lock);
      return 2;
    }
    a = Blank(Skip(a));
    if (*a == ',') a = Blank(a + 1);
  }
  return 0;          /* a release without a file for this system */
}
static int SDLCALL Ask(void *ud) {
  char path[200], url[300], to[kPath];
  size_t n = 0;
  (void)ud;
  snprintf(path, sizeof path, "/repos/%s/releases/latest", U.repo);
  Address(url, sizeof url, "https://api.github.com", path);
  In(to, "", "update.answer");
  const int r = Fetch(url, to, kAnswerMax, 1);
  char *json = r == 1 ? (char *)Read(to, kAnswerMax, &n) : NULL;
  const int is = json ? Answer(json) : 0;
  free(json);
  Delete(to);
  if (r == -1) Now(kUp_Idle, NULL);
  else if (r == -2) Now(kUp_NoAnswer, "THE GAME'S FOLDER CANNOT BE WRITTEN");
  else if (!r) Now(kUp_NoAnswer, "NO CONNECTION");
  else if (!is) Now(kUp_NoAnswer, "NO ANSWER THAT FITS");
  else Now(is == 2 ? kUp_There : kUp_Latest, NULL);
  SDL_AtomicSet(&U.busy, 0);
  return 0;
}

/* ── Unpack and change places ── */
typedef struct { char path[240]; uint8_t *data; size_t n; int had; } Part;
static Part *P;
static int s_parts;
static int Plain(const char *p) {          /* a path that stays inside the folder */
  if (!p[0] || p[0] == '/' || strlen(p) >= sizeof P->path) return 0;
  for (const char *s = p; *s; s++) if (*s == '\\' || *s == ':' || (unsigned char)*s < 32 || ((s == p || s[-1] == '/') && s[0] == '.' && (s[1] == '.' || s[1] == '/' || !s[1])) || (*s == '/' && s[1] == '/')) return 0;
  return 1;
}
static int Players(const char *p) {          /* never from a package: what the player made, and the file that only the unpacked folder needs */
  const char *e = strrchr(p, '.');
  if (!strncmp(p, "saves/", 6) || !strncmp(p, "msu1/", 5)) return 1;
  return !strchr(p, '/') && e && (!SDL_strcasecmp(e, ".ini") || !SDL_strcasecmp(e, ".cfg") || !SDL_strcasecmp(e, ".srm") || !SDL_strcasecmp(e, ".sfc") || !SDL_strcasecmp(e, ".smc") || !SDL_strcasecmp(e, ".zip") || !SDL_strcasecmp(e, ".desktop"));
}
static int Put(const char *name, size_t len, uint8_t *data, size_t n) {          /* takes data over; the package's own folder in front goes */
  char full[300];
  if (len >= sizeof full || s_parts >= kFiles) { free(data); return 0; }
  memcpy(full, name, len); full[len] = 0;
  const char *p = strchr(full, '/');
  if (!p || !Plain(p + 1)) { free(data); return 0; }
  if (Players(p + 1)) { free(data); return 1; }
  snprintf(P[s_parts].path, sizeof P[s_parts].path, "%s", p + 1);
  P[s_parts].data = data; P[s_parts].had = 0; P[s_parts++].n = n;
  return 1;
}
#ifdef _WIN32
static int Unpack(const uint8_t *z, size_t n) {
  size_t e;
  if (n < 22) return 0;
  for (e = n - 22; rom_zip_le(z + e, 4) != 0x06054B50u; --e) if (!e || n - e > 22u + 65535u) return 0;
  const uint32_t entries = rom_zip_le(z + e + 10, 2);
  size_t at = rom_zip_le(z + e + 16, 4);
  for (uint32_t i = 0; i < entries; i++) {
    if (at > n || n - at < 46 || rom_zip_le(z + at, 4) != 0x02014B50u) return 0;
    const size_t name = rom_zip_le(z + at + 28, 2), next = 46 + name + rom_zip_le(z + at + 30, 2) + rom_zip_le(z + at + 32, 2);
    if (next > n - at || !name) return 0;
    if (z[at + 46 + name - 1] != '/') {
      size_t got = 0;
      uint8_t *d = rom_zip_le(z + at + 24, 4) ? rom_zip_file(z, n, at, &got) : calloc(1, 1);
      if (!d || !Put((const char *)z + at + 46, name, d, got)) return 0;
    }
    at += next;
  }
  return s_parts > 0;
}
#else
/* "27 mtime=1798832770.533435\n18 path=long/name\n": only the path matters */
static int PaxPath(const uint8_t *d, size_t n, char *out, size_t cap) {
  for (size_t at = 0; at < n;) {
    size_t len = 0, k = at;
    while (k < n && d[k] >= '0' && d[k] <= '9' && len < n) len = len * 10 + (size_t)(d[k++] - '0');
    if (k >= n || d[k] != ' ' || len <= k - at + 1 || len > n - at || d[at + len - 1] != '\n') return 0;
    const size_t text = at + len - 1 - (k + 1);
    if (text > 5 && !memcmp(d + k + 1, "path=", 5)) { if (text - 5 >= cap) return 0; memcpy(out, d + k + 6, text - 5); out[text - 5] = 0; }
    at += len;
  }
  return 1;
}
static int Unpack(const uint8_t *z, size_t n) {          /* gzip, tar as tests/pack.py writes them */
  size_t at = 10, size;
  if (n < 30 || z[0] != 0x1F || z[1] != 0x8B || z[2] != 8 || z[3] & 0xE6) return 0;
  if (z[3] & 8) { while (at < n && z[at]) at++; at++; }
  size = rom_zip_le(z + n - 4, 4);
  if (at + 8 >= n || !size || size > (size_t)4 * kPackageMax) return 0;
  uint8_t *t = malloc(size);
  if (!t || !rom_zip_inflate(z + at, n - 8 - at, t, size) || rom_zip_crc(t, size) != rom_zip_le(z + n - 8, 4)) { free(t); return 0; }
  int ok = 1;
  char pax[260] = "";
  for (size_t p = 0; ok && p + 512 <= size && t[p];) {
    char num[13], name[260];
    memcpy(num, t + p + 124, 12); num[12] = 0;
    const size_t len = (size_t)strtoul(num, NULL, 8);
    const int type = t[p + 156];
    if (len > size - p - 512) { ok = 0; break; }
    snprintf(name, sizeof name, "%.155s%s%.100s", !memcmp(t + p + 257, "ustar", 5) ? (char *)t + p + 345 : "", !memcmp(t + p + 257, "ustar", 5) && t[p + 345] ? "/" : "", (char *)t + p);
    if (type == 'x') ok = PaxPath(t + p + 512, len, pax, sizeof pax);          /* more about the next entry */
    else if (pax[0]) { snprintf(name, sizeof name, "%s", pax); pax[0] = 0; }
    if (type == '0' || !type) {
      uint8_t *d = malloc(len + 1);
      if (d) { memcpy(d, t + p + 512, len); d[len] = 0; }
      ok = d && Put(name, strlen(name), d, len);
    } else if (type != '5' && type != 'x' && type != 'g') ok = 0;          /* links and the like are not in our packages */
    p += 512 + (len + 511) / 512 * 512;
  }
  free(t);
  return ok && s_parts > 0;
}
#endif
static void Folders(const char *dir, const char *file) {          /* makes the folders a file needs */
  char p[kPath];
  In(p, dir, file);
  for (char *s = p + strlen(U.base); *s; s++) if (*s == '/') { *s = 0; MakeDir(p); *s = '/'; }
}
static void Clear(const char *dir) {          /* the files named in its list, then their folders */
  char p[kPath], l[kPath];
  size_t n = 0;
  int left = 0;
  In(p, dir, "list.txt");
  char *t = (char *)Read(p, 1 << 20, &n);
  if (!t) return;
  for (int pass = 0; pass < 2; pass++) for (char *s = t, *e; *s; s = e + 1) {
    e = strchr(s, '\n');
    if (!e) break;
    snprintf(l, sizeof l, "%.*s", (int)(e - s), s);
    if (Plain(l)) {
      if (!pass) { In(p, dir, l); Delete(p); left |= There(p); }
      else for (char *c; (c = strrchr(l, '/')) != NULL;) { *c = 0; In(p, dir, l); DeleteDir(p); }
    }
  }
  free(t);
  if (left) return;          /* Windows: the program before this one is still closing and holds its files; the list stays, and the next start clears them (found by ActRaiser 1) */
  In(p, dir, "list.txt"); Delete(p);
  In(p, "", dir); p[strlen(p) - 1] = 0; DeleteDir(p);
}
static int WriteList(const char *dir) {
  char p[kPath];
  Folders(dir, "");
  In(p, dir, "list.txt");
  FILE *f = Open(p, "wb");
  if (!f) return 0;
  for (int i = 0; i < s_parts; i++) fprintf(f, "%s\n", P[i].path);
  return !fclose(f);
}
static int Names(const uint8_t *d, size_t n, const char *version) {          /* the program carries its version as a text of its own */
  const size_t v = strlen(version);
  for (size_t i = 1; i + v < n; i++) if (d[i] == (uint8_t)version[0] && !d[i - 1] && !memcmp(d + i, version, v + 1)) return 1;
  return 0;
}
static const char *Install(const char *package) {
  static const char kNew[] = "update.new/", kOld[] = "update.old/";
  char a[kPath], b[kPath];
  size_t n = 0;
  const char *why = NULL;
  int prog = -1, done = 0;
  uint8_t *z = Read(package, kPackageMax, &n);
  P = calloc(kFiles, sizeof *P); s_parts = 0;
  if (!z || !P || !Unpack(z, n)) why = "THE DOWNLOAD IS DAMAGED";
  free(z);
  for (int i = 0; !why && i < s_parts; i++) if (!strcmp(P[i].path, U.name)) prog = i;
  if (!why && (prog < 0 || !Names(P[prog].data, P[prog].n, U.i.version))) why = "NOT THE PROGRAM THAT WAS PROMISED";
  if (!why) {
    Clear(kOld); Clear(kNew);
    if (!WriteList(kNew) || !WriteList(kOld)) why = "THE GAME'S FOLDER CANNOT BE WRITTEN";
    for (int i = 0; !why && i < s_parts; i++) {
      Folders(kNew, P[i].path);
      In(a, kNew, P[i].path);
      FILE *f = Open(a, "wb");
      const int whole = f && fwrite(P[i].data, 1, P[i].n, f) == P[i].n;
      if ((f && fclose(f)) || !whole) why = "THE DISK IS FULL OR CANNOT BE WRITTEN";
      else if (i == prog || (P[i].n > 2 && !memcmp(P[i].data, "#!", 2))) Runnable(a);
    }
    for (; !why && done < s_parts; done++) {
      Folders(kOld, P[done].path); Folders("", P[done].path);
      In(a, "", P[done].path); In(b, kOld, P[done].path);
      P[done].had = There(a);
      if (P[done].had && !Rename(a, b)) { why = "A FILE COULD NOT BE REPLACED"; break; }
      In(b, kNew, P[done].path);
      if (!Rename(b, a)) { why = "A FILE COULD NOT BE REPLACED"; if (P[done].had) { In(b, kOld, P[done].path); Rename(b, a); } break; }
    }
    if (why) while (done-- > 0) {          /* everything back */
      In(a, "", P[done].path); In(b, kOld, P[done].path);
      if (P[done].had) Rename(b, a); else Delete(a);
    }
    Clear(kNew);
    if (why) Clear(kOld);
    else {          /* the installer's notes, if it was used */
      In(a, "", ".installed-version");
      FILE *f = There(a) ? Open(a, "wb") : NULL;
      if (f) { fprintf(f, "v%s\n", U.i.version); fclose(f); }
      In(a, "", ".installed-files");
      f = There(a) ? Open(a, "wb") : NULL;
      if (f) { for (int i = 0; i < s_parts; i++) fprintf(f, "./%s\n", P[i].path); fclose(f); }
    }
  }
  for (int i = 0; P && i < s_parts; i++) free(P[i].data);
  free(P); P = NULL;
  return why;
}
static int SDLCALL Take(void *ud) {
  char path[300], url[400], to[kPath], hex[65];
  size_t n = 0;
  const char *why = NULL;
  (void)ud;
  snprintf(path, sizeof path, "/%s/releases/download/v%s/%s%s", U.repo, U.i.version, U.package, PACKAGE);
  Address(url, sizeof url, "https://github.com", path);
  In(to, "", "update.package");
  const int r = Fetch(url, to, U.size, 0);
  if (r == 1) {
    Now(kUp_Installing, NULL);
    uint8_t *d = Read(to, kPackageMax, &n);
    if (!d || (long)n != U.size) why = "THE DOWNLOAD IS NOT WHOLE";
    else { Sha256(d, n, hex); if (strcmp(hex, U.sha)) why = "THE DOWNLOAD IS DAMAGED"; }
    free(d);
#ifdef __ANDROID__
    if (!why && !Update_AndroidInstall(to)) why = "THE PHONE DOES NOT TAKE IT";
#else
    if (!why) why = Install(to);
#endif
  } else if (r) why = r == -1 ? "" : "THE DISK IS FULL OR CANNOT BE WRITTEN";
  else why = "THE CONNECTION BROKE OFF";
#ifdef __ANDROID__
  if (why)
#endif
  Delete(to);
  if (!why) Now(kUp_Done, NULL); else if (!why[0]) Now(kUp_There, NULL); else Now(kUp_Failed, why);
  SDL_AtomicSet(&U.busy, 0);
  return 0;
}

/* ── From the screen ── */
int Update_Can(const char *repo, const char *package, const char *version) {
  int v[3];
  if (!repo || !repo[0] || !package || !version || !Number(version, v)) return 0;
  if (!U.lock) U.lock = SDL_CreateMutex();
  snprintf(U.repo, sizeof U.repo, "%s", repo); snprintf(U.package, sizeof U.package, "%s", package); snprintf(U.own, sizeof U.own, "%s", version);
#ifdef __ANDROID__
  const char *d = SDL_AndroidGetInternalStoragePath();
  if (!d) return 0;
  snprintf(U.base, sizeof U.base, "%s/", d);
#else
  if (!U.exe[0]) OwnExe(U.exe);
  snprintf(U.base, sizeof U.base, "%s", U.exe);
  char *s = strrchr(U.base, '/');
  if (!s) return 0;
  snprintf(U.name, sizeof U.name, "%s", s + 1);
  s[1] = 0;
#endif
  return U.lock != NULL;
}
static void Begin(int state, SDL_ThreadFunction f, const char *name) {
  if (SDL_AtomicGet(&U.busy)) return;
  if (U.thread) { SDL_WaitThread(U.thread, NULL); U.thread = NULL; }
  SDL_AtomicSet(&U.stop, 0); SDL_AtomicSet(&U.busy, 1);
  Now(state, NULL);
  U.thread = SDL_CreateThread(f, name, NULL);
  if (!U.thread) { SDL_AtomicSet(&U.busy, 0); Now(kUp_Failed, "NOT ENOUGH MEMORY"); }
}
void Update_Ask(void) { Begin(kUp_Asking, Ask, "update"); }
void Update_Take(void) { if (U.i.state == kUp_There || U.i.state == kUp_Failed) Begin(kUp_Loading, Take, "update"); }
void Update_Stop(void) { SDL_AtomicSet(&U.stop, 1); }
void Update_Leave(void) { if (!U.thread) return; Update_Stop(); SDL_WaitThread(U.thread, NULL); U.thread = NULL; }
void Update_Tidy(void) {
#ifndef __ANDROID__
  char p[kPath];
  if (!U.base[0]) return;
  Clear("update.old/"); Clear("update.new/");
  In(p, "", "update.package"); Delete(p);
  In(p, "", "update.answer"); Delete(p);
#endif
}
int Update_Restart(void) {
#ifdef _WIN32
  wchar_t w[kPath], line[kPath + 2];
  STARTUPINFOW si = { .cb = sizeof si };
  PROCESS_INFORMATION pi;
  _snwprintf(line, kPath + 2, L"\"%ls\"", Wide(U.exe, w));
  line[kPath + 1] = 0;
  if (CreateProcessW(w, line, NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi)) { CloseHandle(pi.hThread); CloseHandle(pi.hProcess); ExitProcess(0); }
#elif !defined(__ANDROID__)
  char *const a[] = { U.exe, NULL };
  alarm(0);          /* a clock for the end of this program would go on in the next */
  signal(SIGTERM, SIG_DFL); signal(SIGINT, SIG_DFL);
  for (int fd = 3; fd < 256; fd++) fcntl(fd, F_SETFD, FD_CLOEXEC);
  /* this program's messages may go to its log file: the next one opens its own, and would take this for somebody who reads along */
  for (int fd = 1; fd < 3; fd++) { struct stat st; const int none = fstat(fd, &st) == 0 && S_ISREG(st.st_mode) ? open("/dev/null", O_WRONLY) : -1; if (none >= 0) { dup2(none, fd); close(none); } }
  execv(U.exe, a);
#endif
  return 0;
}
