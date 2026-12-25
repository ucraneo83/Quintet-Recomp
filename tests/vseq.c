/* LD_PRELOAD with vpad: VSEQ="300:2,500:7" holds controller button 2 from 300 ms on for 150 ms, and so on; VKEY="900:27" presses that key (SDL keycode) */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <SDL2/SDL.h>
int SDL_PollEvent(SDL_Event*v){ static int(*r)(SDL_Event*); static Uint32 t0; static int key; if(!r){ r=dlsym(RTLD_NEXT,"SDL_PollEvent"); t0=SDL_GetTicks(); }
  const char*e=getenv("VSEQ"),*k=getenv("VKEY"); SDL_Joystick*j=SDL_NumJoysticks()>0?SDL_JoystickFromInstanceID(SDL_JoystickGetDeviceInstanceID(0)):NULL; Uint32 t=SDL_GetTicks()-t0;
  if(e&&j){ int on[16]={0}; while(*e){ int at,b,n=0; if(sscanf(e,"%d:%d%n",&at,&b,&n)!=2) break; if(t>=(Uint32)at&&t<(Uint32)at+150) on[b&15]=1; e+=n; if(*e==',') e++; } for(int b=0;b<15;b++) SDL_JoystickSetVirtualButton(j,b,on[b]); }
  if(k&&key<2){ int at,s; if(sscanf(k,"%d:%d",&at,&s)==2&&t>=(Uint32)(at+key*150)){ SDL_Event q; SDL_zero(q); q.type=key?SDL_KEYUP:SDL_KEYDOWN; q.key.keysym.sym=s; q.key.keysym.scancode=SDL_GetScancodeFromKey(s); q.key.state=!key; SDL_PushEvent(&q); key++; } }
  return r(v); }
