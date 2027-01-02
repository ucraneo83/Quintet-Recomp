/* The settings menu without a game: holding left or right, and saving on a full disk. Built and run by menu_unit.sh.
 * One push moves one line, also when it arrives twice (Steam can send the stick as keys, or as a second controller) and when the stick trembles.
 * Wanted: a switch or choice changes once a press however long it is held, a number goes on; what cannot be written
 * leaves the old file as it was. */
#include <assert.h>
#include <signal.h>
#include <sys/resource.h>
#include <unistd.h>
#include QUINTET_MENU
#include "util.h"
void WriteConfigFile(const char *filename);

static uint32_t t_now; static int t_bad, t_toggle, t_choice, t_sets;
uint32_t SDL_GetTicks(void) { return t_now; }
const char *snesrecomp_desktop_config_path(void) { return "./config.ini"; }
void snesrecomp_set_volume(int v) { g_config.volume = v; }
static int TGet(void *u) { return *(int *)u; }
static void TSet(void *u, int v) { *(int *)u = v; t_sets++; }
static const char *const kC[3] = { "A", "B", "C" };
static const QmItem kI[] = {
  { .kind = kQm_Toggle, .label = "T", .help = "", .get = TGet, .set = TSet, .ud = &t_toggle },
  { .kind = kQm_Choice, .label = "C", .help = "", .get = TGet, .set = TSet, .choices = kC, .count = 3, .ud = &t_choice } };
static const QmGame kG = { .ini = "menu.ini", .shapes = 2, .items = kI, .n_items = 2 };

static void Check(const char *what, int ok, int got) { printf("%-58s %s (%d)\n", what, ok ? "ok" : "WRONG", got); t_bad += !ok; }
static void Panel(int ms) { int w, h; for (int i = 0; i < ms; i += 16) { t_now += 16; Qm_Panel(&w, &h); } }
static void Pad(int type, int b, int host) { SDL_Event e; memset(&e, 0, sizeof e); e.type = type; e.cbutton.button = (Uint8)b; Qm_Event(&e, host); }
static void Stick(int v) { SDL_Event e; memset(&e, 0, sizeof e); e.type = SDL_CONTROLLERAXISMOTION; e.caxis.axis = SDL_CONTROLLER_AXIS_LEFTX; e.caxis.value = (Sint16)v; Qm_Event(&e, -1); }
static void Key(int repeat) { SDL_Event e; memset(&e, 0, sizeof e); e.type = SDL_KEYDOWN; e.key.keysym.sym = SDLK_RIGHT; e.key.repeat = (Uint8)repeat; Qm_Event(&e, -1); }
/* how often the row changes while right is held for two seconds: d-pad, stick, keyboard */
static int Hold(int how) {
  t_sets = 0;
  if (how == 0) { Pad(SDL_CONTROLLERBUTTONDOWN, SDL_CONTROLLER_BUTTON_DPAD_RIGHT, kGamepadBtn_DpadRight); Panel(2000); Pad(SDL_CONTROLLERBUTTONUP, SDL_CONTROLLER_BUTTON_DPAD_RIGHT, kGamepadBtn_DpadRight); }
  else if (how == 1) { Stick(30000); Panel(2000); Stick(0); }
  else { Key(0); for (int i = 0; i < 50; i++) { Panel(32); Key(1); } }
  Panel(500);
  return t_sets;
}
/* one event of a controller (number `who`) or a key; the clock stands still between two that belong together */
static void PadOf(int who, int type, int b, int host) { SDL_Event e; memset(&e, 0, sizeof e); e.type = type; e.cbutton.which = who; e.cbutton.button = (Uint8)b; Qm_Event(&e, host); }
static void StickOf(int who, int axis, int v) { SDL_Event e; memset(&e, 0, sizeof e); e.type = SDL_CONTROLLERAXISMOTION; e.caxis.which = who; e.caxis.axis = (Uint8)axis; e.caxis.value = (Sint16)v; Qm_Event(&e, -1); }
static void KeyOf(int sym) { SDL_Event e; memset(&e, 0, sizeof e); e.type = SDL_KEYDOWN; e.key.keysym.sym = sym; Qm_Event(&e, -1); }
#define LY SDL_CONTROLLER_AXIS_LEFTY
#define LX SDL_CONTROLLER_AXIS_LEFTX
static int Rows(void) { const int n = M.scr == SCR_MAIN ? M.sel[SCR_MAIN] : 90 + M.scr; M.scr = SCR_MAIN; M.sel[SCR_MAIN] = 0; Panel(600); M.sel[SCR_MAIN] = 0; return n; }
/* the lines of SETTINGS that can be reached, and how they stand: with nothing to choose behind them they are not there */
static void Empty(void) {
  static const int want[4] = { MAIN_N, MAIN_N - 1, MAIN_N - 1, MAIN_N - 2 };
  static const char *const say[4] = { "SETTINGS with both pages: lines", "one shape: WIDESCREEN is not there", "no options: GAME OPTIONS is not there", "neither" };
  const QmGame *was = G;
  for (int k = 0; k < 4; k++) {
    QmGame g = *was; int n = 0, at = 0, gap = 1;
    if (k & 1) g.shapes = k == 3 ? 0 : 1;
    if (k & 2) g.n_items = 0;
    G = &g; M.scr = SCR_MAIN; M.sel[SCR_MAIN] = 0; Panel(32);
    do { Move(0, 1); n++; } while (M.sel[SCR_MAIN] && n < 30);
    for (int i = 0; i < MAIN_N; i++) if (M.row_y[i]) { if (at && M.row_y[i] != at + 13) gap = 0; at = M.row_y[i]; }
    Check(say[k], n == want[k] && gap, n);
    M.scr = SCR_WIDE; M.sel[SCR_WIDE] = 0; Adjust(1); Adjust(-1);          /* no shapes at all: must not divide by it */
    M.scr = SCR_MAIN; M.sel[SCR_MAIN] = 0;
  }
  G = was; Panel(600);
}
static void OnePush(void) {
  static const int shake[] = { 9000, 17000, 15800, 16300, 15500, 17500, 15000, 16100, 20000, 15900, 16200, 14000, 9000, 0 };
  M.scr = SCR_MAIN; M.sel[SCR_MAIN] = 0; Panel(600); int n;
  for (unsigned i = 0; i < sizeof shake / sizeof *shake; i++) { StickOf(1, LY, shake[i]); Panel(16); } n = Rows(); Check("one push of a trembling stick: rows moved", n == 1, n);
  StickOf(1, LY, 30000); Panel(16); KeyOf(SDLK_DOWN); Panel(100); StickOf(1, LY, 0); n = Rows(); Check("the stick, also sent as a key", n == 1, n);
  KeyOf(SDLK_DOWN); Panel(32); StickOf(1, LY, 30000); Panel(100); StickOf(1, LY, 0); n = Rows(); Check("the same, the key first", n == 1, n);
  StickOf(1, LY, 30000); Panel(16); PadOf(2, SDL_CONTROLLERBUTTONDOWN, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); Panel(80); PadOf(2, SDL_CONTROLLERBUTTONUP, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); StickOf(1, LY, 0); n = Rows(); Check("the stick, also sent as a second controller's d-pad", n == 1, n);
  StickOf(1, LY, 30000); Panel(16); StickOf(2, LY, 30000); Panel(80); StickOf(1, LY, 0); Panel(16); StickOf(2, LY, 200); Panel(16); StickOf(2, LY, 0); n = Rows(); Check("two controllers with the same stick", n == 1, n);
  PadOf(1, SDL_CONTROLLERBUTTONDOWN, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); PadOf(2, SDL_CONTROLLERBUTTONDOWN, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); Panel(80); PadOf(1, SDL_CONTROLLERBUTTONUP, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); PadOf(2, SDL_CONTROLLERBUTTONUP, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); n = Rows(); Check("two controllers with the same d-pad", n == 1, n);
  StickOf(1, LY, 26000); StickOf(1, LX, 15000); StickOf(1, LX, 17000); Panel(80); StickOf(1, LX, 0); StickOf(1, LY, 0); n = Rows(); Check("down, leaning to the right: rows moved", n == 1, n);
  for (int i = 0; i < 3; i++) { StickOf(1, LY, 30000); Panel(60); StickOf(1, LY, 0); Panel(60); } n = Rows(); Check("three quick pushes", n == 3, n);
  for (int i = 0; i < 3; i++) { PadOf(1, SDL_CONTROLLERBUTTONDOWN, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); Panel(48); PadOf(1, SDL_CONTROLLERBUTTONUP, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); Panel(48); } n = Rows(); Check("three quick presses of the d-pad", n == 3, n);
  StickOf(1, LY, 30000); Panel(1000); StickOf(1, LY, 0); n = M.sel[SCR_MAIN]; Rows(); Check("held for a second it still runs on", n >= 5, n);
  for (int lower = 0; lower < 2; lower++) {          /* which button accepts: the right one, or as chosen the lower one */
    static const int sdl[2] = { SDL_CONTROLLER_BUTTON_B, SDL_CONTROLLER_BUTTON_A }, own[2] = { kGamepadBtn_B, kGamepadBtn_A };
    M.scr = SCR_CONTROLS; M.sel[SCR_CONTROLS] = CTL_OK; if (UiButtons_LowerAccepts() != lower) Adjust(1); s_ui_lower_accepts = -1;
    Check(lower ? "the lower button accepts" : "swapped: the right button accepts, remembered", UiButtons_LowerAccepts() == lower && Qm_LowerAccepts() == lower, lower);
    Check("the footer says so", !strncmp(Buttons(0), lower ? "A/CROSS OK" : "B/CIRCLE OK", 10), lower); M.scr = SCR_MAIN;
    M.sel[SCR_MAIN] = MAIN_CONTROLS; PadOf(1, SDL_CONTROLLERBUTTONDOWN, sdl[lower], own[lower]); Panel(16); KeyOf(SDLK_RETURN); n = M.scr == SCR_CONTROLS; Panel(400); Check("accept, also sent as Enter: one page on, not two", n, M.scr);
    PadOf(1, SDL_CONTROLLERBUTTONDOWN, sdl[!lower], own[!lower]); Panel(16); KeyOf(SDLK_ESCAPE); n = M.open && M.scr == SCR_MAIN; Check("back, also sent as Esc: one page back", n, M.open); if (!M.open) Qm_Open(); Panel(600);
  }
  remove(UI_BUTTONS_FILE); UiButtons_Load(); Check("nothing chosen yet: the lower button accepts", UiButtons_LowerAccepts(), UiButtons_LowerAccepts());
  Close(); Panel(600); Qm_Open(); Panel(16); KeyOf(SDLK_ESCAPE); Check("opened with a button that is also sent as Esc: stays open", M.open, M.open); if (!M.open) Qm_Open(); Panel(600);
}
static long Size(const char *p) { FILE *f = fopen(p, "rb"); if (!f) return -1; fseek(f, 0, SEEK_END); long n = ftell(f); fclose(f); return n; }
static void Full(int on) { struct rlimit r; getrlimit(RLIMIT_FSIZE, &r); r.rlim_cur = on ? 16 : r.rlim_max; setrlimit(RLIMIT_FSIZE, &r); }

/* One message at a time in the line under the rule: dots of each colour there. Two texts lay on each other (SAVED over PRESS AGAIN TO CONFIRM, the user's Steam Deck). */
static int Dots(uint32_t c) { int n = 0; for (int y = 176; y < 188; y++) for (int x = 8; x < LW - 8; x++) n += L[y * LW + x] == c; return n; }
static int MessageDots(int armed, const char *note, int restart, int *gold) {
  for (int i = 0; i < LW * LH; i++) L[i] = C_BG;
  M.scr = SCR_STATES; M.armed = armed; M.note = note; M.restart_note = restart; DrawStates(); *gold = Dots(C_GOLD); return Dots(C_RED);
}
static void Messages(void) {
  int g, g1, g2, r;
  r = MessageDots(1, NULL, 0, &g); Check("the question alone: red dots", r > 50 && g == 0, g);
  MessageDots(1, "SAVED", 1, &g); Check("the question covers SAVED and the restart", g == 0, g);
  MessageDots(0, "SAVED", 0, &g1); MessageDots(0, "SAVED", 1, &g2); Check("SAVED alone, also after a change that waits for a restart", g1 > 20 && g1 == g2, g2 - g1);
  M.scr = 0; M.armed = 0; M.note = NULL; M.restart_note = 0;
}
int main(void) {
  static const char *const by[3] = { "d-pad", "stick", "keyboard" };
  char what[96];
  signal(SIGXFSZ, SIG_IGN);
  FILE *f = fopen("config.ini", "wb"); fputs("# mine\n[GamepadMap]\nControls = A, B\n[Sound]\nVolume = 40\n", f); fclose(f);
  Qm_Install(&kG); Qm_Open();
  Enter(SCR_GAME);
  for (int row = 0; row < 2; row++) for (int h = 0; h < 3; h++) {
    M.sel[SCR_GAME] = row; const int n = Hold(h);
    snprintf(what, sizeof what, "%s held 2 s with the %s: changes", row ? "a choice" : "a switch", by[h]); Check(what, n == 1, n);
  }
  M.scr = SCR_MAIN; M.sel[SCR_MAIN] = MAIN_VOLUME;
  for (int h = 0; h < 3; h++) { g_config.volume = 0; Hold(h); snprintf(what, sizeof what, "volume held 2 s with the %s: goes on to", by[h]); Check(what, g_config.volume > 50, g_config.volume); }
  M.sel[SCR_MAIN] = 0; Pad(SDL_CONTROLLERBUTTONDOWN, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown); Panel(700); Pad(SDL_CONTROLLERBUTTONUP, SDL_CONTROLLER_BUTTON_DPAD_DOWN, kGamepadBtn_DpadDown);
  Check("down held 0.7 s: rows moved, not too many", M.sel[SCR_MAIN] >= 2 && M.sel[SCR_MAIN] <= 3, M.sel[SCR_MAIN]);
  Empty();
  OnePush();

  Qm_Save(); PadSave(); WriteConfigFile("config.ini"); keybinds_save();
  const char *file[3] = { "menu.ini", "config.ini", "keybinds.ini" }; long before[3];
  for (int i = 0; i < 3; i++) { before[i] = Size(file[i]); snprintf(what, sizeof what, "%s written: bytes", file[i]); Check(what, before[i] > 40, (int)before[i]); }
  Full(1); Qm_Save(); keybinds_save(); PadSave(); Full(0);
  for (int i = 0; i < 3; i++) { const long n = Size(file[i]); snprintf(what, sizeof what, "%s after a save on a full disk: bytes", file[i]); Check(what, n == before[i], (int)n); }
  Full(1); WriteConfigFile("config.ini"); Full(0);
  Check("config.ini after the host's save on a full disk: bytes", Size("config.ini") == before[1], (int)Size("config.ini"));
  Check("nothing left behind", Size("menu.ini.new") < 0 && Size("config.ini.new") < 0 && Size("keybinds.ini.new") < 0, 0);
  g_config.volume = 35; WriteConfigFile("config.ini"); char *s = ReadAll("config.ini");
  Check("saving works again; own comment kept", s && strstr(s, "Volume = 35") && strstr(s, "# mine"), 0);
  printf(t_bad ? "%d WRONG\n" : "all as wanted\n", t_bad);
  Messages();
  return t_bad != 0;
}
