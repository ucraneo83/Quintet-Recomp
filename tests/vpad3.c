/* LD_PRELOAD: gives SDL2 one simulated controller, for tests. VPAD_AXES=file of int16 pairs (x,y), one pair per picture. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <SDL2/SDL.h>
static SDL_Joystick *J; static int idx=-1;
static void hold(void){ static int k; if(J&&getenv("VPAD_L3")){ k++; SDL_JoystickSetVirtualButton(J,4,k>300&&k<500); SDL_JoystickSetVirtualButton(J,7,k>330&&k<500); SDL_JoystickSetVirtualButton(J,6,k>800&&k<830); }
 static int n; int x,y; const char*e=getenv("VPAD_HOLD"); if(!J||!e||++n<200||sscanf(e,"%d,%d",&x,&y)!=2) return; SDL_JoystickSetVirtualAxis(J,0,(Sint16)(x*327.67+(n&1)*60)); SDL_JoystickSetVirtualAxis(J,1,(Sint16)(y*327.67+(n&1)*60)); }
int SDL_PollEvent(SDL_Event*v){ static int(*r)(SDL_Event*); if(!r) r=dlsym(RTLD_NEXT,"SDL_PollEvent"); hold(); return r(v); }
static void attach(void){ if(idx>=0||!SDL_WasInit(SDL_INIT_GAMECONTROLLER)) return;
  SDL_VirtualJoystickDesc d; SDL_zero(d); d.version=SDL_VIRTUAL_JOYSTICK_DESC_VERSION; d.type=SDL_JOYSTICK_TYPE_GAMECONTROLLER; d.naxes=6; d.nbuttons=15; d.vendor_id=0x28de; d.product_id=0x11ff; d.name="Test Pad";
  idx=SDL_JoystickAttachVirtualEx(&d); if(idx>=0) J=SDL_JoystickOpen(idx); char g[40]="?"; if(J) SDL_JoystickGetGUIDString(SDL_JoystickGetGUID(J),g,40);
  fprintf(stderr,"[vpad] attached %d controller %d guid %s\n",idx,idx>=0?SDL_IsGameController(idx):-1,g); }
int SDL_Init(Uint32 f){ static int(*r)(Uint32); if(!r) r=dlsym(RTLD_NEXT,"SDL_Init"); int c=r(f); attach(); return c; }
int SDL_InitSubSystem(Uint32 f){ static int(*r)(Uint32); if(!r) r=dlsym(RTLD_NEXT,"SDL_InitSubSystem"); int c=r(f); attach(); return c; }
void SDL_Quit(void){ static void(*r)(void); if(!r) r=dlsym(RTLD_NEXT,"SDL_Quit"); J=0; idx=-1; r(); }
