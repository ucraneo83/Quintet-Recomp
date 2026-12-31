/* ui_buttons.h - which button accepts in our own screens (settings menu, launcher, start screen), and one place that remembers it.
 * (PolyForm Noncommercial 1.0.0)
 * The lower button (A on an Xbox controller, Cross) accepts and the right one (B, Circle) goes back; an option swaps them. The buttons in the game are another matter. The choice is a line in ui.ini beside the saves; the Android start screen
 * (PickRom.java) reads it too. Call UiButtons_Load() when a screen opens, then ask UiButtons_LowerAccepts(). */
#ifndef UI_BUTTONS_H
#define UI_BUTTONS_H
#include <stdio.h>
#include <string.h>
#include "safe_file.h"
#define UI_BUTTONS_FILE "ui.ini"
static int s_ui_lower_accepts = -1;
static inline void UiButtons_Load(void) {
  char line[80];
  FILE *f = fopen(UI_BUTTONS_FILE, "r");
  s_ui_lower_accepts = 1;
  if (!f) return;
  while (fgets(line, sizeof line, f)) if (!strncmp(line, "accept=right", 12)) s_ui_lower_accepts = 0;
  fclose(f);
}
static inline int UiButtons_LowerAccepts(void) { if (s_ui_lower_accepts < 0) UiButtons_Load(); return s_ui_lower_accepts; }
static inline void UiButtons_Set(int lower) {
  char tmp[64];
  FILE *f = SafeOpen(tmp, sizeof tmp, UI_BUTTONS_FILE, "w");
  s_ui_lower_accepts = lower != 0;
  if (!f) return;
  fprintf(f, "accept=%s\n", lower ? "lower" : "right");
  SafeClose(f, tmp, UI_BUTTONS_FILE);
}
#endif
