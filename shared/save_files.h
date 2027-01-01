/* save_files.h - the player's saves as files: all or some of them into one zip, and back from a zip or a single file.
 * The battery memory (saves/save.srm) is the console's own 8 KB, the same on every device; save states (saves/save0.sav ...)
 * keep their little picture. What is replaced stays beside it as <name>.before. Only while the game is not running.
 *
 * Names outside the program: <Game>.srm, <Game>_slot<N>.state (N from 1, as the menu shows it), its picture
 * <Game>_slot<N>.png, all of them in <Game>_saves_<YYYY-MM-DD_HHMM>.zip. The program's own names (save.srm, save0.sav) count
 * as well. Import looks at the content first: a battery memory proves its game by its check words. What the content or the
 * name leaves open is asked (SaveFile.ask), nothing is guessed, and what is refused is named with the reason.
 * Another game: add a line to kGames in save_files.c. (PolyForm Noncommercial 1.0.0) */
#ifndef SAVE_FILES_H
#define SAVE_FILES_H
#include <stddef.h>
#include <stdint.h>
#include <time.h>

enum { kSaveSlots = 12, kSaveMax = kSaveSlots + 1, kSaveBag = 40, kSaveBattery = -1, kSaveUnknown = 99 };
enum { kAsk_Use = 1,                 /* a battery memory of this game under a name of its own: is it meant? */
       kAsk_Slot = 2,                /* a state whose name gives no slot (slot is kSaveUnknown) */
       kAsk_Game = 4 };              /* a state that may be of another game: neither content nor name tells */
typedef struct SaveFile {
  int slot;                          /* kSaveBattery: save.srm; 0 to 11: a save state */
  time_t when;
  uint8_t *data, *pic;               /* only in a SaveBag */
  size_t size, pic_size;
  int ask;
  char name[80];                     /* as it was called */
} SaveFile;
typedef struct SaveBag {
  SaveFile f[kSaveBag]; int n;       /* two may be meant for one place */
  int refused; char refused_name[80], why[80];          /* how many, the first of them and its reason */
} SaveBag;

int SaveFiles_HasBattery(uint32_t rom_crc);          /* 0: the game keeps none (passwords) */
/* the saves there are now, the battery memory first */
int SaveFiles_List(uint32_t rom_crc, SaveFile *out);
void SaveFiles_ZipName(uint32_t rom_crc, char *out, size_t cap);
/* where a PC keeps downloads, else the program's folder "."; ends without a slash */
void SaveFiles_Folder(char *out, size_t cap);
int SaveFiles_Exists(const char *path);
/* those of list with want[i] set, into a new zip. NULL: done, else what went wrong. */
const char *SaveFiles_Export(uint32_t rom_crc, const char *version, const SaveFile *list, const unsigned char *want, int n, const char *path);
/* A zip, a battery memory or a save state; name: its own name, when path is a copy. NULL: bag holds what can be taken, else why not. */
const char *SaveFiles_Open(uint32_t rom_crc, const char *path, const char *name, SaveBag *bag);
int SaveFiles_There(int slot, time_t *when);          /* is there one already? */
int SaveFiles_Same(const SaveFile *f);                /* and is it the very same? */
int SaveFiles_FreeSlot(const SaveBag *bag);           /* a slot neither used now nor meant by the bag; -1: none */
int SaveFiles_Put(const SaveFile *f, int keep);       /* 1: stored; keep: the one there goes to .before */
void SaveFiles_Free(SaveBag *bag);
#endif
