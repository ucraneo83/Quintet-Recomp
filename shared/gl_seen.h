/* gl_seen.h - Windows: this PC's graphics driver draws with OpenGL, but nothing of it reaches the window (gl_show.h finds out and shows the
 * pictures through Direct3D 11, which costs speed). The program remembers it in a file beside its settings, and from the next start on RENDERER =
 * AUTO takes Direct3D 11 at once. A new choice of RENDERER or HD MODE 7 forgets it, so a new driver gets its chance. (The idea: ActRaiser 1 and
 * 2 of the same maintainer.)   PolyForm Noncommercial 1.0.0. */
#ifndef GL_SEEN_H
#define GL_SEEN_H
#include <stdio.h>
#define GL_NOT_SEEN "opengl_not_shown.txt"
#ifdef _WIN32
static inline int  GlSeen_Bad(void) { static int bad = -1; if (bad < 0) { FILE *f = fopen(GL_NOT_SEEN, "r"); bad = f != NULL; if (f) fclose(f); } return bad; }
static inline void GlSeen_Remember(void) { FILE *f = fopen(GL_NOT_SEEN, "w"); if (f) { fputs("OpenGL draws here, but the window stays black: AUTO uses Direct3D 11.\n", f); fclose(f); } }
static inline void GlSeen_Forget(void) { remove(GL_NOT_SEEN); }
#else
static inline int  GlSeen_Bad(void) { return 0; }
static inline void GlSeen_Remember(void) { }
static inline void GlSeen_Forget(void) { }
#endif
#endif
