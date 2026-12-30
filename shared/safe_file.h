/* Settings are written beside the old file and take its place only when complete, so a full disk leaves the
 * old settings as they were:  char tmp[N]; FILE *f = SafeOpen(tmp, sizeof tmp, path, "wb"); ... SafeClose(f, tmp, path); */
#ifndef QUINTET_SAFE_FILE_H
#define QUINTET_SAFE_FILE_H
#include <stdio.h>
#ifdef _WIN32
#include <io.h>
#ifdef __cplusplus
extern "C"
#endif
__declspec(dllimport) int __stdcall MoveFileExA(const char *from, const char *to, unsigned long flags);
#endif

static inline FILE *SafeOpen(char *tmp, size_t cap, const char *path, const char *mode) {
  if (!path || !path[0]) return NULL;
  const int n = snprintf(tmp, cap, "%s.new", path);
  return n > 0 && (size_t)n < cap ? fopen(tmp, mode) : NULL;
}

/* 1: the new file is in place; 0: something could not be written, the old file is untouched. */
static inline int SafeClose(FILE *f, const char *tmp, const char *path) {
  int ok = !ferror(f) && fflush(f) == 0;
  ok = fclose(f) == 0 && ok;
#ifdef _WIN32
  ok = ok && MoveFileExA(tmp, path, 1 /* replace */ | 8 /* write through */);
#else
  ok = ok && rename(tmp, path) == 0;
#endif
  if (!ok) {
    remove(tmp);
    fprintf(stderr, "Unable to write %s; the old file was kept\n", path);
  }
  return ok;
}
#endif
