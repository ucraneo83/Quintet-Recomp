# the stick code cut out of the source: builds of rc13 against the new ones, with a thumb that is not exact
import os,re,subprocess
H=os.path.expanduser('~/quintet/')
MAIN=r'''
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#include <stdbool.h>
typedef uint8_t uint8; typedef uint32_t uint32; typedef int16_t Sint16; typedef struct {uint8 axis_buttons; Sint16 last_axis_x,last_axis_y,last_right_x,last_right_y,right_axis_x,right_axis_y,left_trigger,right_trigger;} GamepadInfo;
struct {int gamepad_deadzone;} g_config; struct G {int stick_four_way;} gg={FOUR}; const struct G*g_game=&gg; enum {SDL_CONTROLLER_AXIS_LEFTX,SDL_CONTROLLER_AXIS_LEFTY,SDL_CONTROLLER_AXIS_RIGHTX,SDL_CONTROLLER_AXIS_RIGHTY,SDL_CONTROLLER_AXIS_TRIGGERLEFT,SDL_CONTROLLER_AXIS_TRIGGERRIGHT,kGamepadBtn_L2,kGamepadBtn_R2};
static void HandleGamepadInput(GamepadInfo*g,int b,bool p){}
@AT@
@FN@
static GamepadInfo g;
static double u(){return rand()/(RAND_MAX+1.0);} static double nrm(double s){return s*sqrt(-2*log(1-u()))*cos(2*M_PI*u());}
static int at(double deg,double r){double a=deg*M_PI/180; if(r<0){a+=M_PI;r=-r;} if(r>1)r=1; HandleGamepadAxisInput(&g,0,(Sint16)(cos(a)*r*32700)); HandleGamepadAxisInput(&g,1,(Sint16)(sin(a)*r*32700)); return g.axis_buttons;}
/* what the hero does with the buttons: Soul Blazer takes the sideways half of a diagonal */
static int hero(int b){ return RULE4 && (b&(128|64)) ? b&(128|64) : b; }
int main(){ g_config.gamepad_deadzone=(int)(DZ*327.67); srand(7); const int W[4]={128,32,64,16}; long frames=0,wrong=0,turn=0,rel=0,late=0,n=0; int bad=0;
 for(int t=0;t<20000;t++){ int d=t%4; double aim=90*d+nrm(12),drift=0; g=(GamepadInfo){0}; int last=0;
  for(int i=1;i<=3;i++){int h=hero(at(aim+nrm(3),i/3.0)); if(h) last=h;}                         /* push, 3 pictures */
  for(int i=0;i<40;i++){ drift+=nrm(1.2)-drift*0.05; int h=hero(at(aim+drift,0.95+nrm(0.02))); frames++; wrong+=h!=W[d]; if(last&&h!=last)turn++; if(h)last=h; }
  int before=last,ch=0; double sw=nrm(20); for(int i=1;i<=4;i++){int h=hero(at(aim+drift+sw*i/4,0.95*(1-i/4.0))); if(h&&h!=before)ch=1;}      /* let go */
  for(int i=0;i<3;i++){int h=hero(at(aim+drift+nrm(20),i==0?-0.22:i==1?0.1:-0.03)); if(h&&h!=before)ch=1; if(i==2&&h)late++;} rel+=ch; n++; }
 int light=0; for(int k=0;k<360;k++){g=(GamepadInfo){0}; light+=at(k,0.30)!=0;}
 int want[8]={128,128|32,32,32|64,64,64|16,16,16|128},w=0; for(int k=0;k<8;k++){g=(GamepadInfo){0}; int b=at(45*k,1); w+=FOUR?(k%2==0&&b!=want[k]):b!=want[k];}
 long fl=0; int pb=0; g=(GamepadInfo){0}; for(int i=0;i<4000;i++){int b=at((FOUR?45:30)+nrm(1.5),0.9); fl+=i&&b!=pb; pb=b;}
 printf("wrong way %.1f%% of the time | turns nobody asked for %.2f per push | another direction on letting go %.1f%% | still walking afterwards %ld | walks at a 30%% touch: %s | trembling on a border: %ld changes | main directions %s\n",100.0*wrong/frames,(double)turn/n,100.0*rel/n,late,light?"yes":"no",fl,w?"WRONG":"right"); return 0; }
'''
def cut(f):
    s=open(H+f).read(); fn=re.search(r'\nstatic void HandleGamepadAxisInput\([^;{]*\{.*?\n\}\n',s,re.S).group(0); at=re.search(r'\n[^\n;]*ApproximateAtan2\([^;{]*\{.*?\n\}\n',s,re.S); return at.group(0) if at else '',fn
for name,g,f,four,rule in [('Soul Blazer','soulblazerecomp',None,1,1),('Gaia','babel',None,0,0),('Terranigma','tnrecomp',None,0,0)]:
    for v,src,fw in (('rc13',f'old/src_rc13/{g}/host_main.c',0),('new ',f'{g}/snesrecomp/runner/src/desktop/host_main.c',four)):
        at,fn=cut(src)
        for dz in ((10,20,25,40) if v=='rc13' else (20,40)):
            open('/tmp/stick4.c','w').write(MAIN.replace('@AT@',at).replace('@FN@',fn)); subprocess.run(['gcc','-O1','-w',f'-DDZ={dz}',f'-DFOUR={fw}',f'-DRULE4={rule}','-o','/tmp/stick4','/tmp/stick4.c','-lm'],check=True)
            print(name,v,'dead zone',dz,'|',subprocess.run('/tmp/stick4',capture_output=True,text=True).stdout.strip())
