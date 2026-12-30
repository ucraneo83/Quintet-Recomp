/* LD_PRELOAD: gives SDL2 one simulated controller, for tests. VPAD_WEAK=n: so many devices with one button come first, like a phone's fingerprint reader. VPAD_AXES=file of int16 pairs (x,y), one pair per picture. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <SDL2/SDL.h>
static SDL_Joystick *J; static int idx=-1;
static void attach(void){ if(idx>=0||!SDL_WasInit(SDL_INIT_GAMECONTROLLER)) return;
  for(int k=getenv("VPAD_WEAK")?atoi(getenv("VPAD_WEAK")):0;k>0;k--){ SDL_VirtualJoystickDesc w; SDL_zero(w); w.version=SDL_VIRTUAL_JOYSTICK_DESC_VERSION; w.type=SDL_JOYSTICK_TYPE_GAMECONTROLLER; w.nbuttons=1; w.vendor_id=0x1111; w.product_id=0x2222; w.name="Fingerprint"; SDL_JoystickOpen(SDL_JoystickAttachVirtualEx(&w)); }
  SDL_VirtualJoystickDesc d; SDL_zero(d); d.version=SDL_VIRTUAL_JOYSTICK_DESC_VERSION; d.type=SDL_JOYSTICK_TYPE_GAMECONTROLLER; d.naxes=6; d.nbuttons=15; d.vendor_id=0x28de; d.product_id=0x11ff; d.name="Test Pad";
  idx=SDL_JoystickAttachVirtualEx(&d); if(idx>=0) J=SDL_JoystickOpen(idx); char g[40]="?"; if(J) SDL_JoystickGetGUIDString(SDL_JoystickGetGUID(J),g,40);
  fprintf(stderr,"[vpad] attached %d controller %d guid %s\n",idx,idx>=0?SDL_IsGameController(idx):-1,g); }
int SDL_Init(Uint32 f){ static int(*r)(Uint32); if(!r) r=dlsym(RTLD_NEXT,"SDL_Init"); int c=r(f); attach(); return c; }
int SDL_InitSubSystem(Uint32 f){ static int(*r)(Uint32); if(!r) r=dlsym(RTLD_NEXT,"SDL_InitSubSystem"); int c=r(f); attach(); return c; }
void SDL_Quit(void){ static void(*r)(void); if(!r) r=dlsym(RTLD_NEXT,"SDL_Quit"); J=0; idx=-1; r(); }
