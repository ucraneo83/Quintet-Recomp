/* The game's side of the Android app (android/): what the on-screen pad presses, and whether the settings menu is open.
 * The pad itself is TouchPad.java. */
#ifdef __ANDROID__
#include <jni.h>
#include <stdatomic.h>

#include "android_host.h"
#include "quintet_menu.h"

static atomic_int s_frames;
void Qm_AndroidFrame(void) { atomic_store(&s_frames, 1); }

/* 0: the game does not run yet, 1: it runs, 2: the settings menu is open (it listens to keys, not to the pad),
 * 3: the same, and B accepts, not A */
JNIEXPORT jint JNICALL Java_io_github_ucraneo83_quintet_Game_nativeState(JNIEnv *env, jclass cls) {
  (void)env; (void)cls;
  return !atomic_load(&s_frames) ? 0 : !Qm_IsOpen() ? 1 : Qm_LowerAccepts() ? 2 : 3;
}
JNIEXPORT void JNICALL Java_io_github_ucraneo83_quintet_Game_nativeButtons(JNIEnv *env, jclass cls, jint pad) {
  (void)env; (void)cls;
  snesrecomp_android_input((uint32_t)pad);
}
#endif
