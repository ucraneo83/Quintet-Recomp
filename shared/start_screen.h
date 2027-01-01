/* start_screen.h - our own start screen: the game's name, a drawn cartridge, is the ROM there, PLAY, CHOOSE ROM, EXIT GAME.
 * In place of recomp-ui's launcher. (PolyForm Noncommercial 1.0.0) */
#ifndef START_SCREEN_H
#define START_SCREEN_H
#include <stddef.h>
#include <stdint.h>
#include "quintet_menu.h"          /* QmPalette */
typedef struct StartGame {
  const char *title;                 /* TERRANIGMA */
  const char *version;               /* 1.3.0, small in the corner */
  const char *rom_name;              /* Terranigma (Europe, English) */
  uint32_t rom_crc;                  /* CRC-32 of the ROM without a copier's 512 bytes; the same as ROM_ZIP_CRC */
  uint32_t label, stripe;            /* the cartridge's colours, 0xRRGGBB */
  const QmPalette *palette;
  const char *(*translate)(const char *english);
  const char *repo, *package;        /* CHECK FOR UPDATE: "owner/name" on GitHub, public, and how its files begin ("SoulBlazer" for SoulBlazer-SteamDeck.tar.gz); NULL: no such line */
} StartGame;
enum { kStart_NoWindow = -1, kStart_Quit = 0, kStart_Play = 1 };
/* first: the ROM known so far, or NULL. rom: the one chosen, checked by its checksum. */
int StartScreen_Run(const StartGame *game, const char *first, char *rom, size_t cap);
int StartScreen_RomIsRight(const StartGame *game, const char *path);      /* as it is, behind 512 bytes, or in a zip */
int StartScreen_Skipped(const StartGame *game, const char *rom);          /* the player wants to go straight to the game, and the ROM is there */
#endif
