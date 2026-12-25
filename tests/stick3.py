# the stick code cut out of the source: build 9/7/6 (faulty) against the fix
import os,re,subprocess,sys
H=os.path.expanduser('~/quintet/')
MAIN=r'''
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <stdbool.h>
typedef uint8_t uint8; typedef uint32_t uint32; typedef int16_t Sint16; typedef struct {uint8 axis_buttons; Sint16 last_axis_x,last_axis_y,last_right_x,last_right_y,right_axis_x,right_axis_y,left_trigger,right_trigger;} GamepadInfo;
struct {int gamepad_deadzone;} g_config; enum {SDL_CONTROLLER_AXIS_LEFTX,SDL_CONTROLLER_AXIS_LEFTY,SDL_CONTROLLER_AXIS_RIGHTX,SDL_CONTROLLER_AXIS_RIGHTY,SDL_CONTROLLER_AXIS_TRIGGERLEFT,SDL_CONTROLLER_AXIS_TRIGGERRIGHT,kGamepadBtn_L2,kGamepadBtn_R2};
static void HandleGamepadInput(GamepadInfo*g,int b,bool p){}
@AT@
@FN@
static GamepadInfo g; static int presses;
static void at(double deg,double r){int b=g.axis_buttons; double a=deg*M_PI/180; HandleGamepadAxisInput(&g,0,(Sint16)(cos(a)*r)); HandleGamepadAxisInput(&g,1,(Sint16)(sin(a)*r)); int n=g.axis_buttons&~b; while(n){presses+=n&1;n>>=1;}}
static double rnd(double w){return (rand()/(double)RAND_MAX*2-1)*w;}
static const char*after(double deg,double part){ g=(GamepadInfo){0}; at(0,30000); at(deg,DZ*part); return !g.axis_buttons?"stops":g.axis_buttons==128?"walks on":"STEPS THE OTHER WAY"; }
int main(){ g_config.gamepad_deadzone=DZ; srand(1); int bad=0;
 g=(GamepadInfo){0}; presses=0; for(int i=0;i<2000;i++) at(0+rnd(3),DZ+rnd(DZ*0.1)); printf("held at the limit: %d presses; ",presses); bad+=presses>3;
 g=(GamepadInfo){0}; presses=0; for(int i=0;i<2000;i++) at(22.5+rnd(4),28000); printf("between two directions: %d; ",presses); bad+=presses>3;
 const char*r; r=after(0,0.7); printf("let go, rest at 0.7 of the dead zone: %s; ",r); bad+=r[0]!='s'||r[1]!='t';
 r=after(180,0.9); printf("swing back to 0.9 on the other side: %s; ",r); bad+=r[0]!='s'||r[1]!='t';
 r=after(90,0.9); printf("to 0.9 downwards: %s; ",r); bad+=r[0]!='s'||r[1]!='t';
 g=(GamepadInfo){0}; int want[8]={128,128|32,32,32|64,64,64|16,16,16|128}, w=0; for(int k=0;k<24;k++){at((k%8)*45,30000); w+=g.axis_buttons!=want[k%8];} at(0,100); w+=g.axis_buttons!=0; printf("%s -> %s\n",w?"DIRECTIONS WRONG":"8 directions right",bad||w?"FAIL":"pass"); return 0; }
'''
for name,f in [(f'{x} before',f'old/{x}/host_main.rc10.c') for x in ('babel','soulblazerecomp','tnrecomp')]+[(f'{x} fixed',f'{x}/snesrecomp/runner/src/desktop/host_main.c') for x in ('babel','soulblazerecomp','tnrecomp')]:
    s=open(H+f).read(); fn=re.search(r'\nstatic void HandleGamepadAxisInput\([^;{]*\{.*?\n\}\n',s,re.S).group(0); at=re.search(r'\n[^\n;]*ApproximateAtan2\([^;{]*\{.*?\n\}\n',s,re.S).group(0)
    for dz in (8192,3277):
        open('/tmp/stick.c','w').write(MAIN.replace('@AT@',at).replace('@FN@',fn)); subprocess.run(['gcc','-w',f'-DDZ={dz}','-o','/tmp/stick','/tmp/stick.c','-lm'],check=True); print(name,'dead zone',dz,'|',subprocess.run('/tmp/stick',capture_output=True,text=True).stdout.strip())
