/* Test copies only (tests/play/mkplay.py puts it in): lets a program outside play the game.
 * One shared file with the machine's memory, one FIFO in each direction for the turn. */
#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>
typedef struct {
  uint32_t magic, op, mask, frames, flags, nstop, addr, len;
  uint32_t ran, reason, frame, x0, width, height, pitch, sramsize;
  struct { uint32_t addr, width, rel, value; } stop[16]; /* rel 0 ==  1 !=  2 <  3 >=  4 changed */
  char path[512];
  uint8_t data[4096];
  uint8_t wram[0x20000], vram[0x10000], cgram[512], oam[544], sram[0x8000];
  uint8_t pix[1024 * 256 * 4];
} PlayerShm;
enum { kPlRun, kPlSave, kPlLoad, kPlPoke, kPlQuit, kPlLook, kPlEvent };
static PlayerShm *g_pl;
static int g_pl_in = -1, g_pl_out = -1, g_pl_on = -1, g_pl_left, g_pl_shot;
static uint32_t g_pl_old[16];
static int PlayerOn(void) {
  if (g_pl_on >= 0) return g_pl_on;
  const char *d = getenv("QUINTET_PLAYER");
  if (!d) return g_pl_on = 0;
  char p[600];
  snprintf(p, sizeof p, "%s/shm", d);
  int f = open(p, O_RDWR);
  if (f < 0) return g_pl_on = 0;
  g_pl = (PlayerShm *)mmap(NULL, sizeof *g_pl, PROT_READ | PROT_WRITE, MAP_SHARED, f, 0);
  close(f);
  snprintf(p, sizeof p, "%s/out", d); g_pl_out = open(p, O_WRONLY);
  snprintf(p, sizeof p, "%s/in", d);  g_pl_in = open(p, O_RDONLY);
  g_script_controllers |= 1u;
  g_turbo = true;
  return g_pl_on = 1;
}
static uint32_t PlayerCond(int i) {
  uint32_t a = g_pl->stop[i].addr & 0x1ffff, v = g_ram[a];
  if (g_pl->stop[i].width == 2) v |= (uint32_t)g_ram[(a + 1) & 0x1ffff] << 8;
  return v;
}
static void PlayerPublish(uint32_t reason) {
  memcpy(g_pl->wram, g_ram, 0x20000);
  memcpy(g_pl->vram, g_ppu->vram, 0x10000);
  memcpy(g_pl->cgram, g_ppu->cgram, 512);
  memcpy(g_pl->oam, g_ppu->oam, 512);
  memcpy(g_pl->oam + 512, g_ppu->highOam, 32);
  if (g_sram && g_sram_size > 0) memcpy(g_pl->sram, g_sram, g_sram_size > 0x8000 ? 0x8000 : g_sram_size);
  g_pl->sramsize = (uint32_t)g_sram_size;
  g_pl->frame = (uint32_t)snes_frame_counter;
  g_pl->reason = reason;
  if (g_pl_shot) {
    const int w = g_game->native_widescreen ? g_snes_width : 256;
    g_pl->x0 = (uint32_t)g_ws_extra; g_pl->width = (uint32_t)w;
    g_pl->height = (uint32_t)g_snes_height; g_pl->pitch = (uint32_t)w * 4;
    if (w <= 1024 && g_snes_height <= 256) memcpy(g_pl->pix, g_my_pixels, (size_t)w * 4 * g_snes_height);
    g_pl_shot = 0;
  }
  char c = '.';
  if (write(g_pl_out, &c, 1) != 1 || read(g_pl_in, &c, 1) != 1) { g_script_quit = 1; g_pl->op = kPlQuit; }
}
static uint32 PlayerTick(void) {
  static int started;
  g_turbo = true;            /* the game may switch it off after a text */
  if (started && g_pl->op == kPlRun) {
    g_pl->ran++;
    uint32_t why = 0;
    for (uint32_t i = 0; i < g_pl->nstop && !why; i++) {
      uint32_t v = PlayerCond(i), k = g_pl->stop[i].value;
      switch (g_pl->stop[i].rel) {
        case 0: if (v == k) why = i + 1; break;
        case 1: if (v != k) why = i + 1; break;
        case 2: if (v < k) why = i + 1; break;
        case 3: if (v >= k) why = i + 1; break;
        case 4: if (v != g_pl_old[i]) why = i + 1; break;
      }
    }
    g_pl_left--;
    if (!why && g_pl_left > 0) {
      if ((g_pl->flags & 1) && (g_pl_left == 1 || g_pl->nstop)) { g_snes->disableRender = false; g_pl_shot = 1; }
      return g_pl->mask;
    }
    PlayerPublish(why);
  } else {
    PlayerPublish(0);
  }
  started = 1;
  for (;;) {
    switch (g_pl->op) {
      case kPlRun:
        g_pl->ran = 0;
        g_pl_left = (int)g_pl->frames;
        for (uint32_t i = 0; i < g_pl->nstop; i++) g_pl_old[i] = PlayerCond(i);
        if (g_pl->flags & 1) { g_pl_shot = 1; if (g_pl_left <= 1 || g_pl->nstop) g_snes->disableRender = false; }
        return g_pl->mask;
      case kPlSave: g_pl->len = RtlSaveSnapshot(g_pl->path) ? 1 : 0; break;
      case kPlLoad: g_pl->len = RtlLoadSnapshot(g_pl->path) ? 1 : 0; GameReset(); break;
      case kPlPoke:
        if (g_pl->addr + g_pl->len <= 0x20000u && g_pl->len <= sizeof g_pl->data)
          memcpy(g_ram + g_pl->addr, g_pl->data, g_pl->len);
        else if (g_pl->addr >= 0x700000u && g_sram && g_pl->addr - 0x700000u + g_pl->len <= (uint32_t)g_sram_size && g_pl->len <= sizeof g_pl->data)
          memcpy(g_sram + (g_pl->addr - 0x700000u), g_pl->data, g_pl->len);          /* as the game does when it saves */
        break;
      case kPlQuit: g_script_quit = 1; return 0;
      case kPlLook: break;
      case kPlEvent: { SDL_Event e; memset(&e, 0, sizeof e); e.type = g_pl->addr; SDL_PushEvent(&e); break; }          /* e.g. the app goes to the background */
    }
    PlayerPublish(0);
  }
}
