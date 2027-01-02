#!/bin/sh
# Installs or updates this game on a Steam Deck (SteamOS, Desktop Mode) and adds it to Steam's non-Steam games.
# Opened by "Install on Steam Deck" in the folder above. Part of Quintet Recomp, PolyForm Noncommercial 1.0.0.
#
# - The game goes to ~/Games/<game>. If it is there already, only the program's own files are replaced: saves, settings and your ROM stay.
# - Steam's list is only read, to see whether the game is in it. Adding is done by SteamOS' own steamos-add-to-steam.
# - Nothing outside ~/Games/<game> and the menu entry ~/.local/share/applications/<game>.desktop is written.
set -u
here=$(cd "$(dirname "$0")" && pwd) || exit 1
src=$(dirname "$here")
. "$here/game.conf"                       # TITLE, NAME, EXE, VERSION; OLDEXE: what the program was called before
games="${GAMES_DIR:-${HOME:?}/Games}"
dest="${games:?}/${NAME:?}"
entry="${HOME:?}/.local/share/applications/${NAME:?}.desktop"
list=".installed-files"                   # what the last installation brought; only these files are ever removed

say()  { if command -v kdialog >/dev/null 2>&1; then kdialog --title "$TITLE" --msgbox "$1"; elif command -v zenity >/dev/null 2>&1; then zenity --info --title="$TITLE" --text="$1"; else printf '%s\n' "$1"; fi; }
fail() { if command -v kdialog >/dev/null 2>&1; then kdialog --title "$TITLE" --error "$1"; elif command -v zenity >/dev/null 2>&1; then zenity --error --title="$TITLE" --text="$1"; else printf '%s\n' "$1" >&2; fi; exit 1; }
ask()  { if command -v kdialog >/dev/null 2>&1; then kdialog --title "$TITLE" --yesno "$1"; elif command -v zenity >/dev/null 2>&1; then zenity --question --title="$TITLE" --text="$1"; else return 1; fi; }

[ -f "$src/$EXE" ] || fail "The game's files are missing. Please unpack the whole download first, then open the installer in the unpacked folder."
[ "$src" != "$dest" ] || fail "This is the installed game itself. To update it, open the installer in the newly unpacked folder."
while pgrep -f "^$dest/$EXE" >/dev/null 2>&1; do ask "$TITLE is running. Please save and close it, then choose Yes." || exit 1; done

old=""
[ -f "$dest/$EXE" ] && old=$(cat "$dest/.installed-version" 2>/dev/null || echo "an older version")
mkdir -p "$dest" "$(dirname "$entry")" || fail "The folder $dest could not be made."

# the program's own files (what the player made lies beside the program, in saves and in msu1); a file counts only when it is whole
new="$dest/.installed-files.new"
( cd "$src" && { find . -mindepth 2 -type f ! -path './saves/*' ! -path './msu1/*'; find . -maxdepth 1 -type f ! -name '*.ini' ! -name '*.cfg' ! -name '*.log' ! -iname '*.sfc' ! -iname '*.smc' ! -iname '*.zip' ! -name '*.desktop' ! -name '*.srm' ! -name '*.json' ! -name '*.txt~'; } | LC_ALL=C sort ) > "$new" || fail "The files could not be listed."
while IFS= read -r f; do
  mkdir -p "$dest/$(dirname "$f")" && cp "$src/$f" "$dest/$f.new~" && mv -f "$dest/$f.new~" "$dest/$f" || fail "$f could not be copied. Is the disk full? Your saves were not touched."
done < "$new"
chmod +x "$dest/$EXE"
# single files an older version brought and this one no longer has
if [ -f "$dest/$list" ]; then
  while IFS= read -r f; do
    case "$f" in */../*) continue ;; ./?*) ;; *) continue ;; esac
    grep -qxF -- "$f" "$new" || rm -f -- "${dest:?}/${f:?}"
  done < "$dest/$list"
fi
mv -f "$new" "$dest/$list"
printf '%s\n' "$VERSION" > "$dest/.installed-version"

# Steam's list of non-Steam games, for every account on this Deck. Only read, never written.
lists() { for v in "$HOME"/.steam/steam/userdata/*/config/shortcuts.vdf "$HOME"/.local/share/Steam/userdata/*/config/shortcuts.vdf; do [ -f "$v" ] && printf '%s\n' "$v"; done; }
in_steam() { lists | while IFS= read -r v; do grep -aqF -e "$dest/$EXE" -e "$entry" -- "$v" && echo yes; done | grep -c yes >/dev/null; }
other=$(lists | while IFS= read -r v; do tr '\000' '\n' < "$v" | LC_ALL=C sed 's/^"//; s/".*$//' | LC_ALL=C grep -ax -e "/.*/$EXE" -e "/.*/${OLDEXE:-$EXE}"; done | grep -vxF -- "$dest/$EXE" | head -n 1)
other=${other%/*}                         # a folder unpacked by hand that Steam starts the game from
# how Steam calls that older entry: in its list the name stands just before the program (fields end with a zero byte)
steam_name() { lists | while IFS= read -r v; do tr '\000' '\n' < "$v" | LC_ALL=C awk -v want="$1/" '
  tolower($0) ~ /\001appname$/ { getline name; next }
  tolower($0) ~ /^\001exe$/ { getline exe; gsub(/"/, "", exe); if (index(exe, want) == 1) { print name; exit } }'; done | head -n 1; }

# saves, settings and ROM from the unpacked folder or from that older one, if the player has used it already and the installed game has no saves yet
for from in "$src" "$other"; do
  [ -n "$from" ] && [ -d "$from/saves" ] && [ -n "$(ls -A "$from/saves" 2>/dev/null)" ] && [ -z "$(ls -A "$dest/saves" 2>/dev/null)" ] || continue
  ask "There are saves in $from. Copy them, the settings and the ROM to the installed game?" || continue
  mkdir -p "$dest/saves" && cp -R "$from/saves/." "$dest/saves/" || fail "The saves could not be copied. They are still in $from."
  for f in "$from"/*.ini "$from"/*.cfg "$from"/*.sfc "$from"/*.smc "$from"/*.zip; do [ -f "$f" ] && [ ! -e "$dest/$(basename "$f")" ] && cp "$f" "$dest/"; done
done

# a ROM that lies beside the unpacked game goes along, if the installed one has none
if [ -z "$(ls "$dest" | grep -iE '\.(sfc|smc|zip)$')" ]; then
  for f in "$src"/*.sfc "$src"/*.smc "$src"/*.zip "$src"/*.SFC "$src"/*.SMC; do [ -f "$f" ] && cp "$f" "$dest/"; done
fi

# The game remembers where its ROM lay (rom.cfg). If that was the unpacked or the older folder, it is the copy in the installed game now,
# or the ROM would be missing as soon as that folder is thrown away. Looked at every time, so an earlier installation is put right as well.
# (Found by ActRaiser 1 of the same maintainer.)
rom=$(head -n 1 "$dest/rom.cfg" 2>/dev/null)
for from in "$src" "$other"; do
  [ -n "$from" ] && [ -n "$rom" ] || continue
  case "$rom" in "$from"/*) ;; *) continue ;; esac
  [ -f "$dest/${rom##*/}" ] || { [ -f "$rom" ] && cp "$rom" "$dest/"; }
  [ -f "$dest/${rom##*/}" ] && printf '%s\n' "$dest/${rom##*/}" > "$dest/rom.cfg" && break
done
rom=$(head -n 1 "$dest/rom.cfg" 2>/dev/null)
# the file it names is gone, from wherever, and one of that name lies beside the program
[ -n "$rom" ] && [ ! -f "$rom" ] && [ -f "$dest/${rom##*/}" ] && printf '%s\n' "$dest/${rom##*/}" > "$dest/rom.cfg"
# never chosen one, and there is exactly one beside the program: that one (the start screen looks whether it is the right game)
if [ -z "$rom" ]; then
  one=$(ls -d "$dest"/* | grep -iE '\.(sfc|smc|zip)$')
  [ -n "$one" ] && [ "$(printf '%s\n' "$one" | wc -l)" = 1 ] && printf '%s\n' "$one" > "$dest/rom.cfg"
fi

cat > "$entry" <<EOF
[Desktop Entry]
Type=Application
Name=$TITLE
Comment=Needs your own ROM
Exec="$dest/$EXE"
Path=$dest
Icon=$dest/install/icon.png
Categories=Game;
Terminal=false
EOF
chmod +x "$entry"

done_text="$TITLE $VERSION is installed."
[ -n "$old" ] && done_text="$TITLE: updated from $old to $VERSION. Your saves and settings are kept."
if [ -n "$other" ]; then
  name=$(steam_name "$other")
  if [ -n "$name" ] && [ "$name" != "$TITLE" ]; then done_text="$done_text

Steam has two entries now:
  $TITLE - the new one, play this
  $name - the OLD one. Please remove it: in Steam right-click it, Manage, Remove non-Steam game from your library.
It starts the older copy in $other."
  else done_text="$done_text

Steam also has an older entry${name:+ with the same name}. Please remove the one that starts $other (right-click, Properties shows the path)."; fi
fi
if in_steam; then say "$done_text
It is in your Steam library already, under Non-Steam."; exit 0; fi
asked="$dest/.added-to-steam"              # Steam may write its list late: never ask it twice without a question
if [ -f "$asked" ]; then ask "$done_text
Steam was asked to add the game before. Is it missing in your library under Non-Steam, and should it be added again?" || exit 0; fi
if ! command -v steamos-add-to-steam >/dev/null 2>&1; then say "$done_text
This is not SteamOS, so it was not added to Steam. In Steam: Games, Add a Non-Steam Game, $TITLE."; exit 0; fi
pgrep -x steam >/dev/null 2>&1 || ask "Steam is not running. Please start Steam, wait until it is open, then choose Yes." || { say "$done_text
It is not in Steam yet: open this installer again while Steam is running."; exit 0; }
steamos-add-to-steam "$entry" >/dev/null 2>&1; : > "$asked"
n=0; while [ $n -lt "${STEAM_WAIT:-20}" ]; do in_steam && break; sleep 1; n=$((n+1)); done
if in_steam; then say "$done_text
You find it in your Steam library under Non-Steam, also in Gaming Mode."
else say "$done_text
Steam did not answer yet. Look in your library under Non-Steam; if it is missing, restart Steam and run this again."; fi
