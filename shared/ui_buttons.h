/* ui_buttons.h - what our own screens (start screen, settings menu, Android start screen) remember together: which button accepts,
 * and whether the start screen is skipped.   (PolyForm Noncommercial 1.0.0)
 * The lower button (A on an Xbox controller, Cross) accepts and the right one (B, Circle) goes back; an option swaps them. The buttons in
 * the game are another matter. Kept in ui.ini beside the saves. Call UiButtons_Load() when a screen opens, then ask. */
#ifndef UI_BUTTONS_H
#define UI_BUTTONS_H
#include <stdio.h>
#include <string.h>
#include "safe_file.h"
#define UI_BUTTONS_FILE "ui.ini"
static int s_ui_lower_accepts = -1, s_ui_skip_start;
static inline void UiButtons_Load(void) {
  char line[80];
  FILE *f = fopen(UI_BUTTONS_FILE, "r");
  s_ui_lower_accepts = 1;
  s_ui_skip_start = 0;
  if (!f) return;
  while (fgets(line, sizeof line, f)) {
    if (!strncmp(line, "accept=right", 12)) s_ui_lower_accepts = 0;
    if (!strncmp(line, "skipstart=1", 11)) s_ui_skip_start = 1;
  }
  fclose(f);
}
static inline int UiButtons_LowerAccepts(void) { if (s_ui_lower_accepts < 0) UiButtons_Load(); return s_ui_lower_accepts; }
static inline int UiButtons_SkipStart(void) { if (s_ui_lower_accepts < 0) UiButtons_Load(); return s_ui_skip_start; }
static inline void UiButtons_Save(void) {
  char tmp[64];
  FILE *f = SafeOpen(tmp, sizeof tmp, UI_BUTTONS_FILE, "w");
  if (!f) return;
  fprintf(f, "accept=%s\nskipstart=%d\n", s_ui_lower_accepts ? "lower" : "right", s_ui_skip_start);
  SafeClose(f, tmp, UI_BUTTONS_FILE);
}
static inline void UiButtons_Set(int lower) { UiButtons_SkipStart(); s_ui_lower_accepts = lower != 0; UiButtons_Save(); }
static inline void UiButtons_SetSkipStart(int skip) { UiButtons_SkipStart(); s_ui_skip_start = skip != 0; UiButtons_Save(); }
#endif
