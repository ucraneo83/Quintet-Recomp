#!/bin/bash
# The Steam Deck installer without a Deck: a pretend home folder (with a space in its name), pretend kdialog, steamos-add-to-steam and Steam.
#   bash deck_install.sh      (WSL; a few seconds; no game and no ROM needed)
here=$(cd "$(dirname "$0")" && pwd); T=$(mktemp -d); trap 'rm -rf "${T:?}"' EXIT
export HOME="$T/my home" LOG="$T/log" ANSWERS="$T/answers" STEAM_WAIT=1; B="$T/bin"; mkdir -p "$HOME" "$B"; bad=0
cat > "$B/kdialog" <<'X'
#!/bin/sh
echo "$3: $4" >> "$LOG"
[ "$3" = --yesno ] || exit 0
a=$(head -n1 "$ANSWERS" 2>/dev/null); sed -i 1d "$ANSWERS" 2>/dev/null; [ "$a" = y ]
X
cat > "$B/steamos-add-to-steam" <<'X'
#!/bin/sh
echo "steam: $1" >> "$LOG"; [ -f "$HOME/late" ] && exit 0
d="$HOME/.local/share/Steam/userdata/123/config"; mkdir -p "$d"; printf '\001exe\000%s\000' "$(sed -n 's/^Exec=//p' "$1")" >> "$d/shortcuts.vdf"
X
printf '#!/bin/sh\ncase "$*" in *steam*) [ ! -f "$HOME/nosteam" ];; *) [ -f "$HOME/running" ] || exit 1; [ ! -s "$ANSWERS" ] || rm -f "$HOME/running";; esac\n' > "$B/pgrep"; chmod +x "$B"/*; export PATH="$B:$PATH"
pack() { # folder version extra-file
  mkdir -p "$1/install" "$1/assets/img"; echo "program $2" > "$1/Game"; chmod +x "$1/Game"; echo r > "$1/README.txt"; echo "$2" > "$1/assets/img/$3"; echo i > "$1/install/icon.png"; echo "theme $2" > "$1/assets/theme.ini"
  cp "$here/../steamdeck/install.sh" "$1/install/"; cp "$here/../steamdeck/Install on Steam Deck.desktop" "$1/"; printf 'TITLE="Test Game"\nNAME=TestGame\nEXE=Game\nVERSION=%s\nOLDEXE=Spiel\n' "$2" > "$1/install/game.conf"; }
ok() { if eval "$2"; then echo "ok   $1"; else echo "BAD  $1"; bad=$((bad+1)); cat "$LOG" 2>/dev/null; fi; }
go() { : > "$LOG"; printf '%b' "$2" > "$ANSWERS"; ( cd / && e=$(sed -n 's/^Exec=//p' "$1/Install on Steam Deck.desktop" | sed 's/%%/%/g'); eval "${e% %k} \"\$1/Install on Steam Deck.desktop\"" ); }
D="$HOME/Games/TestGame"; count() { grep -ao "Games/TestGame/Game" "$HOME/.local/share/Steam/userdata/123/config/shortcuts.vdf" 2>/dev/null | grep -c .; }
pack "$T/down load/v1" 1.0 old.tga; pack "$T/down load/v2" 2.0 new.tga
go "$T/down load/v1" ""
ok "first installation: program, menu entry, Steam" '[ "$(cat "$D/Game")" = "program 1.0" ] && [ -x "$D/Game" ] && grep -q "You find it in your Steam library" "$LOG" && [ "$(count)" = 1 ] && grep -qF "Icon=$D/install/icon.png" "$HOME/.local/share/applications/TestGame.desktop"'
mkdir -p "$D/saves"; echo mine > "$D/saves/save.srm"; echo set > "$D/menu.ini"; echo rom > "$D/game.sfc"; echo own > "$D/my note.txt"; mkdir -p "$D/msu1"; echo pcm > "$D/msu1/a.pcm"
go "$T/down load/v2" ""
ok "update: new program, old file gone" '[ "$(cat "$D/Game" "$D/assets/theme.ini" | tr "\n" " ")" = "program 2.0 theme 2.0 " ] && [ ! -e "$D/assets/img/old.tga" ] && [ -e "$D/assets/img/new.tga" ]'
ok "update: saves, settings, ROM, music, own files kept" '[ "$(cat "$D/saves/save.srm" "$D/menu.ini" "$D/game.sfc" "$D/my note.txt" "$D/msu1/a.pcm" | tr "\n" " ")" = "mine set rom own pcm " ]'
ok "update: says from which version, no second Steam entry" 'grep -q "updated from 1.0 to 2.0" "$LOG" && ! grep -q "^steam:" "$LOG" && [ "$(count)" = 1 ]'
echo new > "$T/down load/v2/menu.ini"; mkdir -p "$T/down load/v2/saves"; echo other > "$T/down load/v2/saves/save.srm"; go "$T/down load/v2" "y\ny\n"
ok "saves of the unpacked folder never replace installed ones" '[ "$(cat "$D/saves/save.srm")" = mine ] && [ "$(cat "$D/menu.ini")" = set ]'
: > "$LOG"; sh "$D/install/install.sh"; ok "opened in the installed game: says so, changes nothing" 'grep -q "installed game itself" "$LOG" && [ "$(cat "$D/Game")" = "program 2.0" ]'
touch "$HOME/running"; go "$T/down load/v1" ""; ok "game running and not closed: nothing changed" '[ "$(cat "$D/Game")" = "program 2.0" ] && grep -q "is running" "$LOG"'
go "$T/down load/v1" "y\n"; ok "game closed after the question: goes on" '[ "$(cat "$D/Game")" = "program 1.0" ]'
export HOME="$T/h2"; D="$HOME/Games/TestGame"; O="$HOME/Desktop/old copy"; mkdir -p "$O/saves" "$HOME/.local/share/Steam/userdata/123/config"; echo far > "$O/saves/save.srm"; echo rom > "$O/game.sfc"; echo "$O/game.sfc" > "$O/rom.cfg"; echo p > "$O/Spiel"
printf '\001exe\000"%s/Spiel"\000' "$O" > "$HOME/.local/share/Steam/userdata/123/config/shortcuts.vdf"
go "$T/down load/v1" "y\n"
mv "$T/down load/v2/saves" "$T/kept"; ok "older copy that Steam knows: saves offered and copied, copy untouched" '[ "$(cat "$D/saves/save.srm")" = far ] && [ -e "$D/game.sfc" ] && [ "$(cat "$O/Spiel")" = p ] && grep -q "remove the one that starts $O" "$LOG" && [ "$(count)" = 1 ]'
ok "and the ROM's path names the copy" '[ "$(cat "$D/rom.cfg")" = "$D/game.sfc" ]'
rm "$D/game.sfc"; echo "$O/game.sfc" > "$D/rom.cfg"; go "$T/down load/v1" ""; ok "an installation that still names the older folder is put right" '[ "$(cat "$D/rom.cfg")" = "$D/game.sfc" ] && [ "$(cat "$D/game.sfc")" = rom ]'
echo "/gone/game.sfc" > "$D/rom.cfg"; go "$T/down load/v1" ""; ok "a folder that is gone, the ROM beside the program: found" '[ "$(cat "$D/rom.cfg")" = "$D/game.sfc" ]'
# Steam's own layout: four raw bytes, then AppName, then Exe; another game stands before it, the new entry after it
e() { printf '\000%s\000\002appid\000\377\012\003\204\001AppName\000%s\000\001Exe\000"%s"\000\001StartDir\000"/x/"\000\010' "$1" "$2" "$3"; }
{ printf '\000shortcuts\000'; e 0 "Other Game" "/opt/other/Spiel2"; e 1 "test game snes recomp" "$O/Spiel"; e 2 "Test Game" "$D/Game"; } > "$HOME/.local/share/Steam/userdata/123/config/shortcuts.vdf"
go "$T/down load/v1" ""; ok "two entries in Steam: the old one is named and to be removed" 'grep -q "test game snes recomp - the OLD one. Please remove it" "$LOG" && grep -q "Test Game - the new one" "$LOG" && ! grep -q "Other Game" "$LOG"'
{ printf '\000shortcuts\000'; e 0 "Test Game" "$O/Spiel"; e 1 "Test Game" "$D/Game"; } > "$HOME/.local/share/Steam/userdata/123/config/shortcuts.vdf"
go "$T/down load/v1" ""; ok "two entries of the same name: told apart by the folder" 'grep -q "older entry with the same name. Please remove the one that starts $O" "$LOG"'
mkdir -p "$HOME/card"; echo rom > "$HOME/card/x.sfc"; echo "$HOME/card/x.sfc" > "$D/rom.cfg"; go "$T/down load/v1" ""; ok "a ROM on the memory card stays there" '[ "$(cat "$D/rom.cfg")" = "$HOME/card/x.sfc" ] && [ ! -e "$D/x.sfc" ]'
export HOME="$T/h3"; D="$HOME/Games/TestGame"; mkdir -p "$HOME"; touch "$HOME/late"
echo zz > "$T/down load/v1/my rom.sfc"; go "$T/down load/v1" ""; ok "a ROM beside the unpacked game goes along" '[ "$(cat "$D/my rom.sfc")" = zz ] && [ "$(cat "$D/rom.cfg")" = "$D/my rom.sfc" ]'; ok "Steam does not show it: says so" 'grep -q "Steam did not answer yet" "$LOG"'
go "$T/down load/v2" "n\n"; ok "and is not asked a second time without a question" '! grep -q "^steam:" "$LOG" && grep -q "Is it missing" "$LOG"'
export HOME="$T/h4"; D="$HOME/Games/TestGame"; mkdir -p "$HOME"; touch "$HOME/nosteam"
go "$T/down load/v1" "n\n"; ok "Steam closed: installed, not added, says how" '[ -x "$D/Game" ] && ! grep -q "^steam:" "$LOG" && grep -q "while Steam is running" "$LOG"'
echo "faults: $bad"; [ $bad = 0 ]
