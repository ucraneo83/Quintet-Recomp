/* gl_show.h - does an OpenGL picture reach the screen? If not, show it through Direct3D 11.   (PolyForm Noncommercial 1.0.0)
 * On some Windows PCs (seen: Windows 11 build 26300, Intel UHD Graphics, driver 27.20.100.8280) OpenGL draws without any error,
 * and glReadPixels gives the right picture, but the window stays black or white. Here the first call shows a dark test colour and asks
 * Windows' compositor what is in the window. If the colour is not there, every finished picture is read back and shown by SDL2's
 * Direct3D 11 renderer on the same window. Everywhere else it is SDL_GL_SwapWindow().
 * The Direct3D window is looked at as well, a few times in the first seconds: once in about 25 starts it stayed black although the
 * picture was there. Then Direct3D is started anew. GL_SHOW_TEST=1: its first renderer shows nothing, to test that.
 * Use: GlShow_Swap(window) for SDL_GL_SwapWindow(window); GlShow_Close() before the context and the window go.
 * GL_SHOW=0 never checks, GL_SHOW=1 always takes Direct3D 11, GL_SHOW_LOG=1 says what was chosen. */
#ifndef GL_SHOW_H
#define GL_SHOW_H
#if defined(_WIN32) && defined(SDL_MAJOR_VERSION) && SDL_MAJOR_VERSION == 2
#include <SDL_syswm.h>
#include <stdlib.h>
#include <stdio.h>
#ifndef GL_SHOW_CALL
#define GL_SHOW_CALL __stdcall
#endif
static struct { int state /* 0 not looked yet, 1 OpenGL, 2 Direct3D 11 */, w, h; SDL_Renderer *r; SDL_Texture *t; void *px; unsigned shown; int black, good, again; } s_gls;

static HWND GlShow_Window(SDL_Window *w) { SDL_SysWMinfo i; SDL_VERSION(&i.version); return SDL_GetWindowWMInfo(w, &i) ? i.info.win.window : NULL; }

/* what the compositor has in the middle of the window: 1 the colour, 0 something else, -1 cannot tell */
static int GlShow_Arrives(HWND h, int r, int g, int b) {
  RECT c; HDC screen, dc; HBITMAP m; HGDIOBJ old; int k, hit = 0, ok;
  if (!h || !GetClientRect(h, &c) || c.right < 32 || c.bottom < 32) return -1;
  screen = GetDC(NULL); dc = CreateCompatibleDC(screen); m = CreateCompatibleBitmap(screen, c.right, c.bottom); old = SelectObject(dc, m);
  ok = PrintWindow(h, dc, 1 | 2 /* client area, as composed */);
  for (k = 1; ok && k < 8; k++) {
    COLORREF p = GetPixel(dc, c.right * k / 8, c.bottom * k / 8);
    hit += abs(GetRValue(p) - r) < 7 && abs(GetGValue(p) - g) < 7 && abs(GetBValue(p) - b) < 7;
  }
  SelectObject(dc, old); DeleteObject(m); DeleteDC(dc); ReleaseDC(NULL, screen);
  return ok ? hit >= 5 : -1;
}
/* Is the window black where the picture (read back, its last line first) is not? 1 yes, 0 no, -1 cannot tell: fewer than four bright places. The bright
 * places are counted first, because asking Windows for the window takes 30 ms and more. */
static int GlShow_Black(HWND h) {
  RECT c; HDC screen, dc; HBITMAP m; HGDIOBJ old; int k, lit = 0, dark = 0, ok;
  if (!h || !GetClientRect(h, &c) || c.right < 32 || c.bottom < 32) return -1;
  for (k = 0; k < 12 * 12; k++) {
    const unsigned p = ((unsigned *)s_gls.px)[(size_t)(s_gls.h - 1 - s_gls.h * (k / 12 * 2 + 1) / 24) * s_gls.w + s_gls.w * (k % 12 * 2 + 1) / 24];
    lit += ((p >> 16) & 255) + ((p >> 8) & 255) + (p & 255) >= 120;
  }
  if (lit < 4) return -1;
  lit = 0;
  screen = GetDC(NULL); dc = CreateCompatibleDC(screen); m = CreateCompatibleBitmap(screen, c.right, c.bottom); old = SelectObject(dc, m);
  ok = PrintWindow(h, dc, 1 | 2);
  for (k = 0; ok && k < 12 * 12; k++) {
    const int fx = k % 12 * 2 + 1, fy = k / 12 * 2 + 1; const unsigned p = ((unsigned *)s_gls.px)[(size_t)(s_gls.h - 1 - s_gls.h * fy / 24) * s_gls.w + s_gls.w * fx / 24]; COLORREF q;
    if (((p >> 16) & 255) + ((p >> 8) & 255) + (p & 255) < 120) continue;
    q = GetPixel(dc, c.right * fx / 24, c.bottom * fy / 24); lit++; dark += GetRValue(q) + GetGValue(q) + GetBValue(q) < 12;
  }
  SelectObject(dc, old); DeleteObject(m); DeleteDC(dc); ReleaseDC(NULL, screen);
  return ok && lit >= 4 ? dark == lit : -1;
}
static void GlShow_Renderer(SDL_Window *window) {
  int i, n = SDL_GetNumRenderDrivers(); SDL_RendererInfo d;
  for (i = 0; i < n && !s_gls.r; i++)
    if (!SDL_GetRenderDriverInfo(i, &d) && !strcmp(d.name, "direct3d11"))
      s_gls.r = SDL_CreateRenderer(window, i, SDL_RENDERER_ACCELERATED | (SDL_GL_GetSwapInterval() ? SDL_RENDERER_PRESENTVSYNC : 0));
}
typedef void (GL_SHOW_CALL *GlShowInt2)(unsigned, int);
typedef void (GL_SHOW_CALL *GlShowUint)(unsigned);
typedef void (GL_SHOW_CALL *GlShowBind)(unsigned, unsigned);
typedef void (GL_SHOW_CALL *GlShowGet)(unsigned, int *);
typedef void (GL_SHOW_CALL *GlShowGetF)(unsigned, float *);
typedef void (GL_SHOW_CALL *GlShowColor)(float, float, float, float);
typedef unsigned char (GL_SHOW_CALL *GlShowIs)(unsigned);
typedef void (GL_SHOW_CALL *GlShowRead)(int, int, int, int, unsigned, unsigned, void *);
#define GLS(type, name) ((type)SDL_GL_GetProcAddress(name))

static void GlShow_Swap(SDL_Window *window) {
  if (!s_gls.state) {
    const char *e = getenv("GL_SHOW"); int seen = e && e[0] == '0' ? 1 : e && e[0] == '1' ? 0 : -1;
    if (seen < 0) {
      int k, fb = 0; float c[4] = {0, 0, 0, 0}; unsigned char cut; const Uint32 from = SDL_GetTicks(); GlShowBind bind = GLS(GlShowBind, "glBindFramebuffer");
      if (SDL_GetWindowFlags(window) & (SDL_WINDOW_HIDDEN | SDL_WINDOW_MINIMIZED)) { SDL_GL_SwapWindow(window); return; }
      cut = GLS(GlShowIs, "glIsEnabled")(0x0C11); GLS(GlShowGetF, "glGetFloatv")(0x0C22, c); GLS(GlShowGet, "glGetIntegerv")(0x8CA6, &fb);
      if (cut) GLS(GlShowUint, "glDisable")(0x0C11);
      if (fb && bind) bind(0x8CA9, 0);
      GLS(GlShowColor, "glClearColor")(24 / 255.f, 12 / 255.f, 36 / 255.f, 1);
      for (k = 0; k < 12 && seen < 1 && (k < 5 || SDL_GetTicks() - from < 1000); k++) {           /* a window that has just opened may take a few pictures; one look can take a third of a second */
        GLS(GlShowUint, "glClear")(0x4000); SDL_GL_SwapWindow(window); SDL_Delay(k < 3 ? 17 : 40);
        if (k >= 2) seen = GlShow_Arrives(GlShow_Window(window), 24, 12, 36);
      }
      GLS(GlShowColor, "glClearColor")(c[0], c[1], c[2], c[3]);
      if (fb && bind) bind(0x8CA9, (unsigned)fb);
      if (cut) GLS(GlShowUint, "glEnable")(0x0C11);
    }
    s_gls.state = seen == 0 ? 2 : 1;
    if (s_gls.state == 2) {
      GlShow_Renderer(window);
      if (!s_gls.r) s_gls.state = 1;
    }
    if (getenv("GL_SHOW_LOG")) { fprintf(stderr, "[gl_show] %s\n", s_gls.state == 2 ? "OpenGL does not reach the window: Direct3D 11" : "OpenGL"); fflush(stderr); }
    if (seen >= 0 && s_gls.state == 1) return;         /* the picture was overwritten by the test colour: the next one is 1/60 s away */
    if (seen == 0 && !(e && e[0] == '1')) return;
  }
  if (s_gls.state == 2) {
    int w, h, pbo = 0, fb = 0; GlShowBind buf = GLS(GlShowBind, "glBindBuffer"), bind = GLS(GlShowBind, "glBindFramebuffer"); GlShowGet get = GLS(GlShowGet, "glGetIntegerv");
    SDL_GL_GetDrawableSize(window, &w, &h);
    if (w < 1 || h < 1) return;
    if (!s_gls.t || !s_gls.px || w != s_gls.w || h != s_gls.h) {
      if (s_gls.t) SDL_DestroyTexture(s_gls.t);
      free(s_gls.px); s_gls.px = malloc((size_t)w * h * 4); s_gls.w = w; s_gls.h = h;
      s_gls.t = SDL_CreateTexture(s_gls.r, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, w, h);
      if (!s_gls.t || !s_gls.px) return;
      SDL_SetTextureBlendMode(s_gls.t, SDL_BLENDMODE_NONE);
    }
    get(0x88ED, &pbo); get(0x8CAA, &fb);
    if (pbo && buf) buf(0x88EB, 0);
    if (fb && bind) bind(0x8CA8, 0);
    GLS(GlShowInt2, "glPixelStorei")(0x0D05, 4);
    GLS(GlShowRead, "glReadPixels")(0, 0, w, h, 0x80E1, 0x1401, s_gls.px);
    if (pbo && buf) buf(0x88EB, (unsigned)pbo);
    if (fb && bind) bind(0x8CA8, (unsigned)fb);
    SDL_UpdateTexture(s_gls.t, NULL, s_gls.px, w * 4);
    SDL_RenderClear(s_gls.r); SDL_RenderCopyEx(s_gls.r, s_gls.t, NULL, NULL, 0, NULL, SDL_FLIP_VERTICAL);
    { const char *e = getenv("GL_SHOW_TEST"); if (!(e && e[0] == '1' && !s_gls.again)) SDL_RenderPresent(s_gls.r); }
    /* Black twice in a row, a tenth of a second apart: one look may fall between two pictures. Good twice: no more looks, each one costs a picture or two. */
    if (++s_gls.shown < 1200 && s_gls.good < 2 && s_gls.again < 3 && s_gls.shown % (s_gls.black ? 6 : 30) == 0 && !(SDL_GetWindowFlags(window) & (SDL_WINDOW_HIDDEN | SDL_WINDOW_MINIMIZED))) {
      const int k = GlShow_Black(GlShow_Window(window));
      if (k >= 0) { s_gls.black = k ? s_gls.black + 1 : 0; s_gls.good = k ? 0 : s_gls.good + 1; }
      if (s_gls.black >= 2) {
        SDL_DestroyTexture(s_gls.t); SDL_DestroyRenderer(s_gls.r); s_gls.t = NULL; s_gls.r = NULL; s_gls.black = s_gls.good = 0; s_gls.again++;
        GlShow_Renderer(window);
        if (!s_gls.r) s_gls.state = 1;
        if (getenv("GL_SHOW_LOG")) { fprintf(stderr, "[gl_show] the window stayed black: Direct3D 11 anew (%d)%s\n", s_gls.again, s_gls.r ? "" : ", failed"); fflush(stderr); }
      }
    }
    return;
  }
  SDL_GL_SwapWindow(window);
}
static int GlShow_Detour(void) { return s_gls.state == 2; }      /* OpenGL does not reach the window; going round costs speed */
static void GlShow_Close(void) {
  if (s_gls.t) SDL_DestroyTexture(s_gls.t);
  if (s_gls.r) SDL_DestroyRenderer(s_gls.r);
  free(s_gls.px); SDL_memset(&s_gls, 0, sizeof s_gls);
}
#else
#define GlShow_Swap(window) SDL_GL_SwapWindow(window)
#define GlShow_Close() ((void)0)
#define GlShow_Detour() 0
#endif
#endif
