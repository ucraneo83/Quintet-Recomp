#!/bin/bash
# menu_unit.sh PORT_SOURCE [quintet_menu.c]: builds and runs menu_unit.c with the port's own files. Linux, a few seconds.
set -e; here=$(cd "$(dirname "$0")" && pwd); p=$(realpath "$1"); m=$(realpath "${2:-$p/src/quintet_menu.c}"); w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
r=$p/snesrecomp/runner/src; inc="-I$p/src -I$r -I$r/desktop -I$r/snes -I$p/snesrecomp/third_party $(sdl2-config --cflags)"; def="-DSDL_MAIN_HANDLED -DSNESRECOMP_SDL3=0 -DSNESRECOMP_INTERPRETER_ONLY=1"
o=(-O1 -w $def $inc "-DQUINTET_MENU=\"$m\"")
gcc "${o[@]}" -c "$here/menu_unit.c" -o "$w/t.o"; gcc "${o[@]}" -c "$r/desktop/mmx_config.c" -o "$w/c.o"; gcc "${o[@]}" -c "$r/util.c" -o "$w/u.o"; gcc "${o[@]}" -c "$r/keybinds.c" -o "$w/k.o"; gcc "${o[@]}" -c "$r/snes_overlay_draw.c" -o "$w/o.o"
# everything else of the host does nothing
gcc "$w"/[tcuko].o -o "$w/x" $(sdl2-config --libs) -lm 2>&1 | grep -oE "undefined reference to \`[A-Za-z_0-9]+" | sed 's/.*`//' | sort -u | awk '{print "long " $1 "(void){return 0;}"}' > "$w/s.c" || true
gcc -w -c "$w/s.c" -o "$w/s.o"; gcc "$w"/[tcukos].o -o "$w/x" $(sdl2-config --libs) -lm; cd "$w"; ./x 2>/dev/null
