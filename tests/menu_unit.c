/* The settings menu without a game: holding left or right, and saving on a full disk. Built and run by menu_unit.sh.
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
static long Size(const char *p) { FILE *f = fopen(p, "rb"); if (!f) return -1; fseek(f, 0, SEEK_END); long n = ftell(f); fclose(f); return n; }
static void Full(int on) { struct rlimit r; getrlimit(RLIMIT_FSIZE, &r); r.rlim_cur = on ? 16 : r.rlim_max; setrlimit(RLIMIT_FSIZE, &r); }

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
  Check("down held 0.7 s: rows moved", M.sel[SCR_MAIN] >= 4, M.sel[SCR_MAIN]);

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
  return t_bad != 0;
}
