/* update.h - CHECK FOR UPDATE on the start screen: the latest public release on GitHub, downloaded, checked and put in the place of this one.
 * Nothing goes to the internet before Update_Ask(). The means are the system's own (Windows: WinHTTP; Linux, Steam Deck: the curl that is there;
 * Android: the system's HTTPS and its installer, which asks the player). Only files of the package are replaced: ROM, saves and settings are not in it.
 * (The user, 2027-01-01. PolyForm Noncommercial 1.0.0) */
#ifndef UPDATE_H
#define UPDATE_H
enum { kUp_Idle, kUp_Asking, kUp_Latest, kUp_There, kUp_NoAnswer, kUp_Loading, kUp_Installing, kUp_Done, kUp_Failed };
typedef struct UpdateInfo {
  int state;
  char version[24];                  /* 1.4.0 */
  char news[4][64];                  /* from the line "<!-- update: one | two -->" in the release's text */
  long size, got;                    /* bytes of the package */
  const char *why;                   /* kUp_NoAnswer, kUp_Failed: for the screen */
} UpdateInfo;
int  Update_Can(const char *repo, const char *package, const char *version);   /* "owner/name", "SoulBlazer", "1.3.0": is there anything to offer here? NULL: no */
void Update_Ask(void);               /* in the background; then look */
void Update_Take(void);              /* kUp_There: download, check, replace */
void Update_Stop(void);              /* while asking or loading; changes nothing */
void Update_Leave(void);             /* before the program goes on or ends: waits for the thread; a download is given up */
void Update_Look(UpdateInfo *out);
int  Update_Restart(void);           /* kUp_Done, after SDL_Quit: starts the new program; comes back only when that fails */
void Update_Tidy(void);              /* this program runs: the old one's files go */
#endif
