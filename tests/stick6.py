# Gaia's stick: how easy a diagonal is, and how often a straight walk goes wrong, for several settings (the real function, cut out of the source)
import os,re,subprocess
H=os.path.expanduser('~/quintet/'); import sys; G=sys.argv[1]
s=open(H+G+'/snesrecomp/runner/src/desktop/host_main.c').read(); fn=re.search(r'\nstatic void HandleGamepadAxisInput\([^;{]*\{.*?\n\}\n',s,re.S).group(0)
MAIN=r'''
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <stdbool.h>
typedef uint8_t uint8; typedef int16_t Sint16; typedef struct {uint8 axis_buttons; Sint16 last_axis_x,last_axis_y,left_trigger,right_trigger;} GamepadInfo;
struct {int gamepad_deadzone;} g_config; struct G {int stick_four_way;} gg={0}; const struct G*g_game=&gg;
enum {SDL_CONTROLLER_AXIS_LEFTX,SDL_CONTROLLER_AXIS_LEFTY,SDL_CONTROLLER_AXIS_TRIGGERLEFT,SDL_CONTROLLER_AXIS_TRIGGERRIGHT,kGamepadBtn_L2,kGamepadBtn_R2};
static void HandleGamepadInput(GamepadInfo*g,int b,bool p){}
@FN@
static GamepadInfo g; static double u(){return rand()/(RAND_MAX+1.0);} static double nrm(double s){return s*sqrt(-2*log(1-u()))*cos(2*M_PI*u());}
static int at(double deg,double r){double a=deg*M_PI/180; if(r>1)r=1; HandleGamepadAxisInput(&g,0,(Sint16)(cos(a)*r*32700)); HandleGamepadAxisInput(&g,1,(Sint16)(sin(a)*r*32700)); return g.axis_buttons;}
int main(){ g_config.gamepad_deadzone=(int)(DZ*327.67); srand(7); const int W[8]={128,160,32,96,64,80,16,144};
 /* walking right, then turning slowly: from which angle to which is it a diagonal */
 g=(GamepadInfo){0}; at(0,1); double a=0,b=0; for(double d=0;d<90;d+=.25){int k=at(d,1); if(k==160&&!a)a=d; if(k==160)b=d;}
 g=(GamepadInfo){0}; double lo=0,hi=0; for(double d=0;d<90;d+=.25){g=(GamepadInfo){0}; int k=at(d,1); if(k==160&&!lo)lo=d; if(k==160)hi=d;}
 double push=0; for(double r=0;r<1;r+=.005){g=(GamepadInfo){0}; if(at(0,r)){push=r;break;}}
 long n[2]={0},bad[2]={0},turn[2]={0},miss=0,tries=0,light=0,rel=0;
 for(int t=0;t<24000;t++){int d=t%8,dg=d&1; double aim=45*d+nrm(8),drift=0; g=(GamepadInfo){0}; int last=0;
  if(dg){ for(int i=0;i<10;i++) at(45*(d-1)+nrm(3),.95); }               /* he walks straight first, then turns into the diagonal */
  for(int i=0;i<40;i++){drift+=nrm(1.2)-drift*.05; int k=at(aim+drift,.95); n[dg]++; bad[dg]+=k!=W[d]; if(last&&k!=last)turn[dg]++; last=k;}
  if(dg){tries++; miss+=last!=W[d];}
  else {int c=0; double sw=nrm(20); for(int i=1;i<=4;i++){int k=at(aim+drift+sw*i/4,.95*(1-i/4.)); if(k&&k!=last)c=1;} rel+=c;} }
 long fl=0; int p=0; for(int i=0;i<4000;i++) light+=at(u()*360,fabs(nrm(.09)))!=0;
 printf("diagonal from rest %4.1f-%4.1f, out of a straight walk %4.1f-%4.1f | reacts at %2.0f%% | wrong: straight %4.1f%%, diagonal %4.1f%% | diagonal missed %4.1f%% | turns per push %.2f / %.2f | letting go %.1f%% | resting stick %ld\n",lo,hi,a,b,push*100,100.*bad[0]/n[0],100.*bad[1]/n[1],100.*miss/tries,turn[0]/12000.,turn[1]/12000.,100.*rel/12000,light); }
'''

for name,dz in (('new, default',30),('new, at 20',20),('new, at 40',40)):
    f=fn
    open('/tmp/stick5.c','w').write(MAIN.replace('@FN@',f)); subprocess.run(['gcc','-O1','-w',f'-DDZ={dz}','-o','/tmp/stick5','/tmp/stick5.c','-lm'],check=True); print('%-13s'%name,subprocess.run('/tmp/stick5',capture_output=True,text=True).stdout.strip())
