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
enum { kQmShape_Auto, kQmShape_4x3, kQmShape_16x9, kQmShape_Count };          /* two shapes and Auto, which takes the one that fits better (the maintainer, 2027-01-01) */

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

/* The colours of the menu, 0xRRGGBB. All of them count: a palette is complete or not there. */
typedef struct QmPalette {
  uint32_t bg, stripe;               /* background and its fine lines */
  uint32_t row;                      /* behind the selected row; also the empty part of the slider */
  uint32_t text, mid, dim;           /* labels; OFF and thin lines; hints */
  uint32_t title;                    /* title and help */
  uint32_t value, on;                /* arrows, values, headings; ON */
  uint32_t alarm, shadow;            /* "press again"; the shadow of the letters */
  uint32_t frame;                    /* the outer frame */
  uint32_t sel, sel_value, sel_off;  /* on the selected row: label and marks; values; OFF */
} QmPalette;

typedef struct QmGame {
  const char *ini;                   /* the menu's own settings, a file beside config.ini */
  int shapes;
  /* Is the picture wide / make it wide. NULL: the host's own Widescreen setting. */
  int (*wide_get)(void);
  void (*wide_set)(int on);
  int shape_rules;                   /* the shape stored here decides at every start, not the launcher */
  const QmItem *wide_items; int n_wide_items;
  const QmItem *items; int n_items;  /* GAME OPTIONS */
  /* ACCESSIBILITY. flash_set: the host's flash guard, 0 = off or its step limit; NULL: no such rows. */
  void (*flash_set)(int limit);
  const QmItem *access_items; int n_access_items;
  /* The game's own lines in the ini: ini_key returns 1 for a key it knows. */
  int (*ini_key)(const char *key, int value);
  void (*ini_write)(FILE *f);
  const char *(*translate)(const char *english);   /* NULL result: keep the English text */
  int start_screen;                  /* the program has our start screen (start_screen.h): a row to show or skip it */
  int (*save_slot)(int slot);        /* SAVE STATES: writes a slot with its picture, 1 if it worked */
  const QmPalette *palette;          /* NULL: the menu's own colours */
  int run_row;                       /* the button that runs in this game: 1 + its row in the lists (1 + 9: Y); 0: none (run_button.h) */
  int (*playing)(void);              /* is the hero in play, not the title or a file menu? For CONTINUE (keep_place.h); NULL: no such line */
} QmGame;

void Qm_Install(const QmGame *game);
void Qm_Frame(void);                 /* once per simulated frame */
void Qm_Leave(void);                 /* SnesDesktopHostGame.leaving: the program ends, the machine still stands */
void Qm_Save(void);                  /* after the game changed one of its own settings */

/* The right end of the MENU button in dots of the screen, 0 where there is none (no touch screen, hidden, a phone with a controller or held upright). */
int    Qm_MenuButtonRight(int w, int h);
int    Qm_HudInset(int columns);      /* where the button lies on the picture's corner: how many of its columns, for a status line that stands there */
int    Qm_PadRight(int w, int h);      /* only a phone with its buttons shown; MENU may be hidden */
int    Qm_Shape(void);               /* the shape in effect; 4x3 while the picture is not wide */
int    Qm_Fast(void);                /* fast forward: 0 off, 2, 3, 4 times, 99 as fast as it goes */
void   Qm_FastKey(int pressed);      /* its key or button */
int    Qm_Upright(int w, int h);      /* tell it the screen; 1: the picture is 4:3 there, held upright or Auto on a screen that is not wide */
int    Qm_ShapeNow(void);            /* the shape on the screen: Qm_Shape, or 4x3 while held upright */
double Qm_ShapeAspect(void);         /* its width / height; Auto: 16:9, and Qm_Upright says where it is 4:3 */

/* SnesDesktopHostGame.menu_* */
void Qm_Open(void);
int  Qm_IsOpen(void);
int  Qm_LowerAccepts(void);          /* the lower button (A, Cross) accepts, as a rule; 0: the right one (ui_buttons.h) */
void Qm_Event(const SDL_Event *ev, int pad_button);
const uint32_t *Qm_Panel(int *w, int *h);
/* The MENU button of a touch screen, top left (menu_button.h draws it; Android has its own). */
const uint32_t *Qm_Button(int w, int h, int *x, int *y, int *size);
int  Qm_ButtonPress(int x, int y, int w, int h);   /* 0 not on it, 1 dealt with, 2 open the menu */
int  Qm_TouchScreen(void);       /* this device has one */
int  Qm_ButtonState(void);       /* 2 shown, 1 hidden but shown for a moment, 0 hidden */
void Qm_ButtonPeek(void);
int  Qm_Room(int w, int h);          /* the width left for the menu in a window of this size; 0: all of it */
