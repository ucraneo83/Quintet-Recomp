/* keep_place.h - CONTINUE: where the player left off.   (PolyForm Noncommercial 1.0.0)
 * The exact state of the machine is kept when the program is left, once a minute and when the window loses the keyboard, in files of its own
 * (saves/continue_*), never in one of the player's slots. The next start can go on from it: CONTINUE on the start screen, or by itself where that
 * screen is skipped. It fits only the same ROM and the same version of the program. Nothing is kept while nobody plays (title, file menus), so
 * that looking at the title does not cost the place. */
#pragma once
#include <stddef.h>
#include <stdint.h>

void KeepPlace_Game(uint32_t rom_crc, const char *version);   /* from the start screen; without it nothing is kept or taken (tests, --no-launcher) */
int  KeepPlace_There(void);           /* is there a place that fits? */
void KeepPlace_Take(int yes);         /* this start goes on from it */
void KeepPlace_Switch(int on);        /* the option; off also throws the kept place away */
void KeepPlace_Frame(int playing);    /* before every picture of the game */
void KeepPlace_Leave(int playing);    /* the program ends, the machine still stands */
