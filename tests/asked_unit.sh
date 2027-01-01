#!/bin/bash
# Closing through Steam (SIGTERM): the start screen's handler and the host's guard, in both orders, must not call each other for ever, and the alarm must end
# a program that hangs. Cuts the real code out of start_screen.c (or the file given) and the guard out of the patch.   bash tests/asked_unit.sh [start_screen.c]   (~12 s, no ticket)
cd "$(dirname "$0")/.."; F=${1:-shared/start_screen.c}; D=$(mktemp -d); trap 'rm -rf "${D:?}"' EXIT
python3 - "$F" "$D/cut.h" <<'P'
import sys,re
t=open(sys.argv[1],encoding='utf-8').read(); i=t.index('static void (*s_asked[2])(int);'); a=t[i:t.index('#else',i)]
g='\n'.join(l[1:] for l in open('patches/Terranigma-snesrecomp.patch',encoding='utf-8',errors='replace').read().split('\n') if l.startswith('+'))
v=[l for l in g.split('\n') if re.match(r'static .*s_guard_\w+.*;',l)]; e=re.search(r'enum \{[^}]*kExitSeconds[^}]*\};',g)
def fn(h): j=g.index(h); return g[j:g.index('\n}\n',j)+3]
open(sys.argv[2],'w').write((e.group(0) if e else '')+'\n'+'\n'.join(dict.fromkeys(v))+'\n'+fn('static void GuardSignal(int sig) {')+fn('static void ExitGuard_Signals(void) {')+a)
P
cat > "$D/t.c" <<'C'
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <SDL.h>
#include "cut.h"
static volatile int sdl; static void Sdl(int s) { (void)s; sdl++; }
int main(int n, char **v) { (void)n; signal(SIGTERM, Sdl); signal(SIGINT, Sdl);
  if (v[1][0] == 'b') ExitGuard_Signals();          /* guard before the start screen too */
  EndsWhenAsked(); EndsWhenAsked(); ExitGuard_Signals();
  raise(SIGTERM); raise(SIGTERM); printf("returned, SDL asked %d\n", sdl); fflush(stdout); if (v[1][1] == 'h') for (;;) pause(); return 0; }
C
gcc -O1 -w $(pkg-config --cflags sdl2 2>/dev/null || echo -I/usr/include/SDL2) -I"$D" -o "$D/t" "$D/t.c" || exit 2
bad=0; for m in a b ah bh; do ( timeout -s KILL 9 "$D/t" $m > "$D/$m" 2>&1; echo $? > "$D/$m.rc" ) & done; wait
for m in a b; do [ "$(cat $D/$m.rc)" = 0 ] && [ -s $D/$m ] && echo "ok: order $m: $(cat $D/$m)" || { echo "FAULT: order $m never comes back (code $(cat $D/$m.rc))"; bad=1; }; done
for m in ah bh; do [ "$(cat $D/$m.rc)" != 137 ] && echo "ok: order ${m%h}, hanging program ended by itself (code $(cat $D/$m.rc))" || { echo "FAULT: order ${m%h}, hanging program never ends"; bad=1; }; done; exit $bad
