/* The game's side of the Android app (android/): what the on-screen pad presses, and whether the settings menu is open.
 * The pad itself is TouchPad.java. */
#ifdef __ANDROID__
#include <jni.h>
#include <stdatomic.h>
#include <stdio.h>
#include <SDL.h>

#include "android_host.h"
#include "quintet_menu.h"

static atomic_int s_frames;
void Qm_AndroidFrame(void) { atomic_store(&s_frames, 1); }

/* 0: the game does not run yet, 1: it runs, 2: the settings menu is open (it listens to keys, not to the pad),
 * 3: the same, and B accepts, not A */
static atomic_int s_touch;
int Qm_AndroidTouch(void) { return atomic_load(&s_touch); }          /* the buttons on the screen are there */
JNIEXPORT jint JNICALL Java_io_github_ucraneo83_quintet_Game_nativeState(JNIEnv *env, jclass cls, jboolean controller) {
  atomic_store(&s_touch, !controller);
  (void)env; (void)cls;
  return !atomic_load(&s_frames) ? 0 : !Qm_IsOpen() ? 1 : Qm_LowerAccepts() ? 2 : 3;
}
/* The player can hide MENU (CONTROLS, MENU BUTTON); a tap on its place brings it back for a few seconds. */
JNIEXPORT jboolean JNICALL Java_io_github_ucraneo83_quintet_Game_nativeMenuShown(JNIEnv *env, jclass cls) {
  (void)env; (void)cls;
  return Qm_ButtonState() != 0;
}
JNIEXPORT void JNICALL Java_io_github_ucraneo83_quintet_Game_nativeMenuPeek(JNIEnv *env, jclass cls) {
  (void)env; (void)cls;
  Qm_ButtonPeek();
}
/* Fast forward's button on the screen: it may come down and up between two pictures, so the presses are counted. */
static atomic_int s_fast_presses, s_fast_down;
int Qm_AndroidFast(int *presses) { *presses = atomic_load(&s_fast_presses); return atomic_load(&s_fast_down); }
JNIEXPORT void JNICALL Java_io_github_ucraneo83_quintet_Game_nativeFast(JNIEnv *env, jclass cls, jboolean down) {
  (void)env; (void)cls;
  if (down) atomic_fetch_add(&s_fast_presses, 1);
  atomic_store(&s_fast_down, down ? 1 : 0);
}
/* Files for the start screen: Game.pick() asks the phone, nativePicked() brings the copy and the file's own name. */
static char s_path[600], s_name[300];
static atomic_int s_picked;
void StartScreen_AndroidPick(void) {
  JNIEnv *env = (JNIEnv *)SDL_AndroidGetJNIEnv();
  jobject game = (jobject)SDL_AndroidGetActivity();
  jclass cls = (*env)->GetObjectClass(env, game);
  atomic_store(&s_picked, 0);
  (*env)->CallVoidMethod(env, game, (*env)->GetMethodID(env, cls, "pick", "()V"));
  (*env)->DeleteLocalRef(env, cls); (*env)->DeleteLocalRef(env, game);
}
/* Game.give(): the player chooses a place, the phone copies the file there; nativePicked() brings "" and how it went. */
void StartScreen_AndroidGive(const char *file, const char *name) {
  JNIEnv *env = (JNIEnv *)SDL_AndroidGetJNIEnv();
  jobject game = (jobject)SDL_AndroidGetActivity();
  jclass cls = (*env)->GetObjectClass(env, game);
  jstring f = (*env)->NewStringUTF(env, file), n = (*env)->NewStringUTF(env, name);
  atomic_store(&s_picked, 0);
  (*env)->CallVoidMethod(env, game, (*env)->GetMethodID(env, cls, "give", "(Ljava/lang/String;Ljava/lang/String;)V"), f, n);
  (*env)->DeleteLocalRef(env, f); (*env)->DeleteLocalRef(env, n); (*env)->DeleteLocalRef(env, cls); (*env)->DeleteLocalRef(env, game);
}
int StartScreen_AndroidPicked(const char **path, const char **name) {
  if (!atomic_exchange(&s_picked, 0)) return 0;
  *path = s_path; *name = s_name;
  return 1;
}
/* The update (update.c, Update.java). The class is looked for through the activity: this thread is not one of Java's own. */
int Update_AndroidStopped(void);
void Update_AndroidGot(long got);
static jclass UpdateClass(JNIEnv *env, jobject game) {
  jclass cls = (*env)->GetObjectClass(env, game), loader = (*env)->FindClass(env, "java/lang/ClassLoader");
  jobject l = (*env)->CallObjectMethod(env, game, (*env)->GetMethodID(env, cls, "getClassLoader", "()Ljava/lang/ClassLoader;"));
  jstring n = (*env)->NewStringUTF(env, "io.github.ucraneo83.quintet.Update");
  jclass u = (jclass)(*env)->CallObjectMethod(env, l, (*env)->GetMethodID(env, loader, "loadClass", "(Ljava/lang/String;)Ljava/lang/Class;"), n);
  if ((*env)->ExceptionCheck(env)) { (*env)->ExceptionClear(env); u = NULL; }
  return u;
}
int Update_AndroidFetch(const char *url, const char *to, long max, int ask) {
  JNIEnv *env = (JNIEnv *)SDL_AndroidGetJNIEnv();
  int r = 0;
  if ((*env)->PushLocalFrame(env, 16)) return 0;
  jclass u = UpdateClass(env, (jobject)SDL_AndroidGetActivity());
  if (u) r = (*env)->CallStaticIntMethod(env, u, (*env)->GetStaticMethodID(env, u, "fetch", "(Ljava/lang/String;Ljava/lang/String;JZ)I"), (*env)->NewStringUTF(env, url), (*env)->NewStringUTF(env, to), (jlong)max, (jboolean)(ask != 0));
  if ((*env)->ExceptionCheck(env)) { (*env)->ExceptionClear(env); r = 0; }
  (*env)->PopLocalFrame(env, NULL);
  return r;
}
int Update_AndroidInstall(const char *apk) {
  JNIEnv *env = (JNIEnv *)SDL_AndroidGetJNIEnv();
  int r = 0;
  if ((*env)->PushLocalFrame(env, 16)) return 0;
  jobject game = (jobject)SDL_AndroidGetActivity();
  jclass u = UpdateClass(env, game);
  if (u) r = (*env)->CallStaticBooleanMethod(env, u, (*env)->GetStaticMethodID(env, u, "install", "(Landroid/content/Context;Ljava/lang/String;)Z"), game, (*env)->NewStringUTF(env, apk));
  if ((*env)->ExceptionCheck(env)) { (*env)->ExceptionClear(env); r = 0; }
  (*env)->PopLocalFrame(env, NULL);
  return r;
}
JNIEXPORT jboolean JNICALL Java_io_github_ucraneo83_quintet_Update_nativeGot(JNIEnv *env, jclass cls, jlong got) {
  (void)env; (void)cls;
  Update_AndroidGot((long)got);
  return Update_AndroidStopped() != 0;
}
JNIEXPORT void JNICALL Java_io_github_ucraneo83_quintet_Game_nativePicked(JNIEnv *env, jclass cls, jstring path, jstring name) {
  const char *p = (*env)->GetStringUTFChars(env, path, NULL), *n = (*env)->GetStringUTFChars(env, name, NULL);
  (void)cls;
  snprintf(s_path, sizeof s_path, "%s", p); snprintf(s_name, sizeof s_name, "%s", n);
  (*env)->ReleaseStringUTFChars(env, path, p); (*env)->ReleaseStringUTFChars(env, name, n);
  atomic_store(&s_picked, 1);
}
JNIEXPORT void JNICALL Java_io_github_ucraneo83_quintet_Game_nativeButtons(JNIEnv *env, jclass cls, jint pad) {
  (void)env; (void)cls;
  snesrecomp_android_input((uint32_t)pad);
}
#endif
