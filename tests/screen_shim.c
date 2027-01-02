/* A screen that takes only SCREEN_HZ pictures a second, for a finished program: cc -shared -fPIC -o screen.so screen_shim.c -ldl; LD_PRELOAD=screen.so SCREEN_HZ=40 PROGRAM. PolyForm Noncommercial 1.0.0. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <math.h>
#include <stdlib.h>
#include <time.h>
static void wait_for_screen(void) {
    static double hz = -1;
    if (hz < 0) { const char *t = getenv("SCREEN_HZ"); hz = t ? atof(t) : 0; }
    if (hz <= 0) return;
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    const double now = (double)t.tv_sec + t.tv_nsec * 1e-9, next = (floor(now * hz) + 1) / hz;
    t.tv_sec = (time_t)next; t.tv_nsec = (long)((next - floor(next)) * 1e9);
    while (clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &t, NULL) == EINTR) { }
}
void SDL_RenderPresent(void *r) { static void (*real)(void *); if (!real) real = (void (*)(void *))dlsym(RTLD_NEXT, "SDL_RenderPresent"); real(r); wait_for_screen(); }
void SDL_GL_SwapWindow(void *w) { static void (*real)(void *); if (!real) real = (void (*)(void *))dlsym(RTLD_NEXT, "SDL_GL_SwapWindow"); real(w); wait_for_screen(); }
