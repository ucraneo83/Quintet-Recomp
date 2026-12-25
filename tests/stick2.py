# the stick code itself, cut out of the source: false presses with a resting stick and with a trembling one, old and new
import os,re,subprocess,sys
H=os.path.expanduser('~/quintet/')
MAIN='''
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <stdbool.h>
typedef uint8_t uint8; typedef uint32_t uint32; typedef int16_t Sint16; typedef struct {uint8 axis_buttons; Sint16 last_axis_x,last_axis_y,last_right_x,last_right_y,right_axis_x,right_axis_y,left_trigger,right_trigger;} GamepadInfo;
struct {int gamepad_deadzone;} g_config; enum {SDL_CONTROLLER_AXIS_LEFTX,SDL_CONTROLLER_AXIS_LEFTY,SDL_CONTROLLER_AXIS_RIGHTX,SDL_CONTROLLER_AXIS_RIGHTY,SDL_CONTROLLER_AXIS_TRIGGERLEFT,SDL_CONTROLLER_AXIS_TRIGGERRIGHT,kGamepadBtn_L2,kGamepadBtn_R2};
static void HandleGamepadInput(GamepadInfo*g,int b,bool p){}
%s
%s
static GamepadInfo g; static int presses;
static void at(double deg,double r){int b=g.axis_buttons; double a=deg*M_PI/180; HandleGamepadAxisInput(&g,0,(Sint16)(cos(a)*r)); HandleGamepadAxisInput(&g,1,(Sint16)(sin(a)*r)); int n=g.axis_buttons&~b; while(n){presses+=n&1;n>>=1;}}
static double rnd(double w){return (rand()/(double)RAND_MAX*2-1)*w;}
int main(){ g_config.gamepad_deadzone=DZ; srand(1);
 presses=0; for(int i=0;i<2000;i++) at(rnd(180),rnd(1)*1500+3000); printf("off-centre rest (9%%+-5%%): %%d presses; ",presses);
 g=(GamepadInfo){0}; presses=0; for(int i=0;i<2000;i++) at(rnd(2),DZ+rnd(900)); printf("held at the limit: %%d; ",presses);
 g=(GamepadInfo){0}; presses=0; for(int i=0;i<2000;i++) at(22.5+rnd(4),28000); printf("held between right and down-right: %%d; ",presses);
 g=(GamepadInfo){0}; at(0,30000); at(0,DZ*0.8); printf("push right, then rest at 0.8 of the dead zone: %%s; ",g.axis_buttons?"STILL WALKING":"stops"); g=(GamepadInfo){0}; at(0,30000); at(180,DZ*0.8); printf("let go with a swing-back to 0.8 of it on the other side: %%s; ",g.axis_buttons==64?"STEPS LEFT":g.axis_buttons?"other":"stops");
 const char*ok="all 8 directions right"; g=(GamepadInfo){0}; int want[8]={128,128|32,32,32|64,64,64|16,16,16|128}; for(int k=0;k<24;k++){at((k%%8)*45,30000); if(g.axis_buttons!=want[k%%8]) ok="DIRECTION WRONG";} at(0,100); if(g.axis_buttons) ok="NOT RELEASED"; printf("%%s\\n",ok); }
'''
for name,f,dz in [(f'{x} old',f'old/{x}/host_main.c',8192 if x=='soulblazerecomp' else 3277) for x in ('babel','soulblazerecomp','tnrecomp')]+[(f'{x} new',f'{x}/snesrecomp/runner/src/desktop/host_main.c',8192) for x in ('babel','soulblazerecomp','tnrecomp')]:
    s=open(H+f).read(); fn=re.search(r'\nstatic void HandleGamepadAxisInput\([^;{]*\{.*?\n\}\n',s,re.S).group(0); at=re.search(r'\n[^\n;]*ApproximateAtan2\([^;{]*\{.*?\n\}\n',s,re.S).group(0)
    open('/tmp/stick.c','w').write(MAIN%(at,fn)); subprocess.run(['gcc','-w',f'-DDZ={dz}','-o','/tmp/stick','/tmp/stick.c','-lm'],check=True); print(name,'|',subprocess.run('/tmp/stick',capture_output=True,text=True).stdout.strip())
