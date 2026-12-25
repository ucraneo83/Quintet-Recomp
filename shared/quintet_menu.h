/*
 * The settings menu shared by Soul Blazer, Illusion of Gaia and Terranigma.
 *
 * This file and quintet_menu.c are the same in all three ports; what differs is the QmGame each game
 * hands over. The desktop host shows the menu over the frozen game (SnesDesktopHostGame.menu_*).
 *
 * Grown out of Soul Blazer's sb_menu.c by NineKain. PolyForm Noncommercial 1.0.0.
 */
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include "desktop/sdl_compat.h"

/* Picture shapes. A game offers the first `shapes` of them. */
enum { kQmShape_Auto, kQmShape_4x3, kQmShape_16x9, kQmShape_16x10, kQmShape_21x9, kQmShape_Count };

typedef enum { kQm_Header, kQm_Info, kQm_Toggle, kQm_Choice, kQm_Action } QmKind;

/* A row of a page the game fills: WIDESCREEN (after the picture shape) and GAME OPTIONS. */
typedef struct QmItem {
  QmKind kind;
  const char *label, *help;
  int (*get)(void *ud);
  void (*set)(void *ud, int value);
  const char *const *choices;
  int count;
  void (*value_text)(void *ud, int value, char *out, size_t cap);   /* Info */
  void (*action)(void *ud);
  void *ud;
  int confirm;                       /* Action: press twice */
  int restart;                       /* the change counts from the next start on */
} QmItem;

typedef struct QmGame {
  const char *ini;                   /* the menu's own settings, a file beside config.ini */
  int shapes;
  /* Is the picture wide / make it wide. NULL: the host's own Widescreen setting. */
  int (*wide_get)(void);
  void (*wide_set)(int on);
  int shape_rules;                   /* the shape stored here decides at every start, not the launcher */
  const QmItem *wide_items; int n_wide_items;
  const QmItem *items; int n_items;  /* GAME OPTIONS */
  /* The game's own lines in the ini: ini_key returns 1 for a key it knows. */
  int (*ini_key)(const char *key, int value);
  void (*ini_write)(FILE *f);
  const char *(*translate)(const char *english);   /* NULL result: keep the English text */
} QmGame;

void Qm_Install(const QmGame *game);
void Qm_Frame(void);                 /* once per simulated frame */
void Qm_Save(void);                  /* after the game changed one of its own settings */

int    Qm_Shape(void);               /* the shape in effect; 4x3 while the picture is not wide */
double Qm_ShapeAspect(void);         /* its width / height, 0 for Auto */

/* SnesDesktopHostGame.menu_* */
void Qm_Open(void);
int  Qm_IsOpen(void);
void Qm_Event(const SDL_Event *ev, int pad_button);
const uint32_t *Qm_Panel(int *w, int *h);
