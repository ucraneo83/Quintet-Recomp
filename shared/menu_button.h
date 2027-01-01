/* The MENU button of a touch screen, at the top left of the window, over the finished picture (Steam Deck, touch PCs; the
 * Android app draws its own, TouchPad.java, and this one looks the same). The menu says what to draw
 * (SnesDesktopHostGame.menu_button, quintet_menu.c Qm_Button); here it is put on the window, for SDL's renderer and for
 * OpenGL. Part of the Quintet Enhanced Recomp, PolyForm Noncommercial 1.0.0. */
#ifndef MENU_BUTTON_H
#define MENU_BUTTON_H
#include <stdint.h>

/* A phone held upright: the black strip above the picture, where MENU stands (PadLayout.java, strip). */
static inline int MenuStrip(int w, int h) {
  const float by_height = .05f * (float)h, by_width = .14f * (float)w;
  return (int)(by_height > by_width ? by_height : by_width);
}

/* Its dots (0xAARRGGBB, size by size) and its place in a window of w by h dots, or NULL: not there. In host_main.c. */
const uint32_t *snesrecomp_menu_button(int w, int h, int *x, int *y, int *size);

#ifdef MENU_BUTTON_SDL
static SDL_Texture *s_mb_texture;
static int s_mb_size;
/* before the renderer goes: its textures go with it */
static void MenuButton_Reset(void) {
  if (s_mb_texture) SDL_DestroyTexture(s_mb_texture);
  s_mb_texture = NULL;
}
static void MenuButton_Draw(SDL_Renderer *r, int w, int h) {
  int x, y, size;
  const uint32_t *dots = w > 0 && h > 0 ? snesrecomp_menu_button(w, h, &x, &y, &size) : NULL;
  if (!dots) return;
  if (!s_mb_texture || size != s_mb_size) {
    MenuButton_Reset();
    s_mb_texture = SDL_CreateTexture(r, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STATIC, size, size);
    if (!s_mb_texture) return;
    s_mb_size = size;
    SDL_SetTextureBlendMode(s_mb_texture, SDL_BLENDMODE_BLEND);
  }
  /* each time: Direct3D can lose what a texture holds */
  SDL_UpdateTexture(s_mb_texture, NULL, dots, size * 4);
  SDL_Rect from = { 0, 0, size, size }, to = { x, y, size, size };
  snesrecomp_sdl_render_texture(r, s_mb_texture, &from, &to);
}
#endif

#ifdef MENU_BUTTON_GL
/* `program` and `vao`: the ones that draw the picture (a quad over the viewport) */
static void MenuButton_Draw(GLuint program, GLuint vao, int w, int h) {
  int x, y, size;
  GLuint texture = 0;
  const uint32_t *dots = w > 0 && h > 0 ? snesrecomp_menu_button(w, h, &x, &y, &size) : NULL;
  if (!dots) return;
  glGenTextures(1, &texture);
  glActiveTexture(GL_TEXTURE0);
  glBindTexture(GL_TEXTURE_2D, texture);
  glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, size, size, 0, GL_BGRA, GL_UNSIGNED_INT_8_8_8_8_REV, dots);
  glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
  glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
  glViewport(x, h - y - size, size, size);
  glUseProgram(program);
  glUniform1i(glGetUniformLocation(program, "exactNearest"), 0);
  glUniform2f(glGetUniformLocation(program, "evenPixels"), 0.0f, 0.0f);
  glEnable(GL_BLEND);
  glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
  glBindVertexArray(vao);
  glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
  glDisable(GL_BLEND);
  glBindTexture(GL_TEXTURE_2D, 0);
  glDeleteTextures(1, &texture);
}
#endif
#endif
