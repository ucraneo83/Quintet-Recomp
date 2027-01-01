/* The update (shared/update.c) as a small program of its own: update_unit [stop]. Compiled twice by update.py, as version OWN 1.3.0 and 1.4.0. */
#include <SDL.h>
#include <stdio.h>
#include <string.h>
#include "update.h"
#include <signal.h>
#include <sys/resource.h>
const char kOwn[] = "\0" OWN;
int main(int c, char **v) {
  UpdateInfo i;
  int last = -1;
  if (c > 1 && !strcmp(v[1], "full")) { const struct rlimit l = { 200000, 200000 }; signal(SIGXFSZ, SIG_IGN); setrlimit(RLIMIT_FSIZE, &l); }
  SDL_Init(0); setvbuf(stdout, NULL, _IONBF, 0);
  printf("RUNNING %s\n", kOwn + 1);
  if (!Update_Can("owner/repo", "Game", kOwn + 1)) { puts("NOT OFFERED"); return 0; }
  Update_Tidy(); Update_Ask();
  for (int n = 0; n < 1500; n++) {
    Update_Look(&i);
    if (i.state != last) { printf("STATE %d %s [%s] [%s] %ld %s\n", last = i.state, i.version, i.news[0], i.news[1], i.size, i.why ? i.why : ""); if (i.state == kUp_There) { if (n && c > 1 && !strcmp(v[1], "stopped")) return 0; Update_Take(); } }
    if (c > 1 && !strcmp(v[1], "stop") && i.state == kUp_Loading && i.got > 1000) { Update_Stop(); v[1] = "stopped"; }
    if (i.state == kUp_Done) { SDL_Quit(); Update_Restart(); puts("NO RESTART"); return 2; }
    if (i.state == kUp_Latest || i.state == kUp_NoAnswer || i.state == kUp_Failed) return 0;
    SDL_Delay(10);
  }
  puts("NO END"); return 1;
}
