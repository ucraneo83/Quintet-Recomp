/* LD_PRELOAD on top of vpad: writes every VGRAB-th presented window picture to $VGRAB_DIR/p_<n>.ppm */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <SDL2/SDL.h>
static unsigned n;
static int due(char *p,size_t c){ const char*e=getenv("VGRAB"),*d=getenv("VGRAB_DIR"); int k=e?atoi(e):0; n++; if(!k||!d||n%k) return 0; snprintf(p,c,"%s/p_%05u.ppm",d,n); return 1; }
static void save(const char*p,int w,int h,const unsigned char*b,int flip){ FILE*f=fopen(p,"wb"); if(!f) return; fprintf(f,"P6\n%d %d\n255\n",w,h); for(int y=0;y<h;y++){ const unsigned char*r=b+(size_t)(flip?h-1-y:y)*w*4; for(int x=0;x<w;x++) fwrite(r+x*4,1,3,f);} fclose(f); }
void SDL_GL_SwapWindow(SDL_Window*w){ static void(*r)(SDL_Window*); if(!r) r=dlsym(RTLD_NEXT,"SDL_GL_SwapWindow"); char p[600]; if(due(p,sizeof p)){ int a,b; SDL_GL_GetDrawableSize(w,&a,&b); void(*rp)(int,int,int,int,unsigned,unsigned,void*)=SDL_GL_GetProcAddress("glReadPixels"); unsigned char*m=malloc((size_t)a*b*4); if(rp&&m){ rp(0,0,a,b,0x1908,0x1401,m); save(p,a,b,m,1);} free(m);} r(w); }
void SDL_RenderPresent(SDL_Renderer*w){ static void(*r)(SDL_Renderer*); if(!r) r=dlsym(RTLD_NEXT,"SDL_RenderPresent"); char p[600]; if(due(p,sizeof p)){ int a,b; SDL_GetRendererOutputSize(w,&a,&b); unsigned char*m=malloc((size_t)a*b*4); if(m&&!SDL_RenderReadPixels(w,NULL,SDL_PIXELFORMAT_ABGR8888,m,a*4)) save(p,a,b,m,0); free(m);} r(w); }
